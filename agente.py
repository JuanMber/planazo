"""Revisión diaria. El modelo prioriza lecturas, nunca genera hechos."""
import json
import re
import time
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser
from zoneinfo import ZoneInfo
from bs4 import BeautifulSoup
from editorial import merge

MUSEO = 'https://www.mncn.csic.es/es/visita-el-mncn/actividades/'
SOURCES = {
    'madrid': ('Museo Nacional de Ciencias Naturales', MUSEO+'buscar?tags=&'+
               ''.join(f'edad%5B{i}%5D={i}&' for i in range(5))+'tipo_de_actividad=All&body=&title='),
    'valencia': ('IVAM', 'https://ivam.es/es/actividades/'),
    'donostia': ('Fundación Cristina Enea','https://www.cristinaenea.eus/es/agenda'),
}
MONTHS = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
TODAY = datetime.now(ZoneInfo('Europe/Madrid')).date()
LIMIT = TODAY + timedelta(days=30)
BOT = 'Planazo/1.0 (+https://github.com/JuanMber/planazo)'
CANCEL = re.compile(r'\b(cancelad[ao]|suspendid[ao]|aplazad[ao]|agotad[ao]s?|sin plazas|bertan behera)\b',re.I)


def ranker(prompts=None):
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer
    tok = Tokenizer.from_file('modelo/tokenizer.json')
    tok.enable_truncation(max_length=96)
    tok.enable_padding(pad_id=tok.token_to_id('<pad>'))
    model = ort.InferenceSession('modelo/model.onnx',providers=['CPUExecutionProvider'])

    def encode(texts):
        batch = tok.encode_batch(texts)
        mask = np.array([t.attention_mask for t in batch],dtype=np.int64)
        inputs = dict(input_ids=np.array([t.ids for t in batch],dtype=np.int64),
                      attention_mask=mask,token_type_ids=np.zeros_like(mask))
        out = model.run(None,{i.name:inputs[i.name] for i in model.get_inputs()})[0]
        vectors = (out * mask[:,:,None]).sum(axis=1)
        return vectors / np.maximum(np.linalg.norm(vectors,axis=1,keepdims=True),1e-8)

    targets = encode(prompts or ['Taller infantil de arte y ciencia para familias con niños y niñas',
                      'Teatro, juegos y espectáculos infantiles', 'Excursiones en familia para niños',
                      'Conferencia para profesionales y formación de adultos'])
    def score(pairs):
        sims = encode(list(pairs.values())) @ targets.T
        return dict(zip(pairs,sims[:,:3].max(axis=1)-sims[:,3]))
    return score


def clean(node):
    return ' '.join(node.get_text(' ',strip=True).split())


def parse(city, link, soup):
    source = SOURCES[city][0]
    venue, img, category = source,'science','Museos y talleres'
    dates = []
    if city == 'donostia':
        title = clean(soup.select_one('.info + h4'))
        text = clean(soup.select_one('.descripcion'))+' '+clean(soup.select_one('.adicional'))
        stamp = clean(soup.select_one('.info .fecha'))
        start = datetime.strptime(stamp.replace('(','')[:16],'%d/%m/%Y %H:%M')
        dates = [start.date()]
        clock = start.strftime('%H:%M')
        venue = clean(soup.select_one('.adicional p')).split('Lugar:')[-1].strip()
        if not clean(soup.select_one('.adicional p')).startswith('Lugar:') or not venue or '@' in venue or len(venue)>90:
            return None
        if 'excursiones' in clean(soup.select_one('.info')).lower() or 'recorrido en busca' in text.lower():
            category,img='Aire libre y naturaleza','trees'
        else:
            img='craft'
    else:
        title = clean(soup.h1)
        text = clean(soup.body).split(title,1)[-1]
        if city == 'madrid':
            text = text.split('Venta de entradas')[0]
            hours = text.split('Fecha ')[-1].split('Horario ')[-1].split('Duración')[0].split('Tarifas')[0]
            clocks = re.findall(r'\b\d{1,2}:\d{2}\b',hours)
            if len(clocks)!=1 or 'Horario ' not in text or not hours.startswith(clocks[0]):
                return None
            clock = clocks[0].zfill(5)
            for item in soup.select('li'):
                m = re.fullmatch(r'\w+, (\d{1,2}) (\w+) (20\d\d)',clean(item).lower())
                if m:
                    dates.append(datetime(int(m[3]),MONTHS.index(m[2])+1,int(m[1])).date())
        else:
            venue,img='IVAM Centre Julio González','art'
            text = text.split('Relacionados')[0]
            m = re.search(r'Horario:\s*(\d{1,2})(?::(\d\d))?\s*h\s*Lugar:\s*IVAM Centre Julio González',text)
            if not m or 'Fechas' not in text:
                return None
            clock = m[1].zfill(2)+':'+(m[2] or '00')
            sections = re.split(r'\b(20\d\d)\b',text.split('Fechas',1)[1].split('Horario:')[0].lower())
            for year,part in zip(sections[1::2],sections[2::2]):
                for days,month in re.findall(r'\b(\d{1,2}(?:(?:, | y )\d{1,2})*) (?:de )?('+'|'.join(MONTHS)+r')\b',part):
                    for day in re.findall(r'\d+',days):
                        dates.append(datetime(int(year),MONTHS.index(month)+1,int(day)).date())
    if CANCEL.search(title) or re.search(r'actividad (?:cancelada|suspendida|aplazada)|todas las plazas agotadas',text,re.I):
        return 'cancel'
    sessions = sorted({f'{d} {clock}' for d in dates if TODAY<=d<LIMIT})
    if not sessions or not re.search(r'\b(familias?|familiar|infantil|niños|niñas|bebés)\b',title+' '+text,re.I):
        return None
    if re.search(r'exclusiv[ao] para escolares|solo para colegios',text,re.I):
        return None
    ages = re.search(r'(?:entre |de |\b)(\d{1,2})(?: a | y |\s*-\s*)(\d{1,2}) años',text,re.I)
    minimum = re.search(r'(?:a partir de|desde) (\d{1,2}) años',text,re.I)
    limits = {}
    if ages:
        limits=dict(lo=int(ages[1]),hi=int(ages[2]))
    elif minimum:
        limits=dict(lo=int(minimum[1]))
    desc = {'madrid':'Actividad familiar en el Museo Nacional de Ciencias Naturales.',
            'valencia':'Actividad familiar en el IVAM.',
            'donostia':'Actividad de la Fundación Cristina Enea.'}[city]
    duration = re.search(r'Duración:? (\d{1,3}) minutos',text,re.I)
    if duration:
        desc += ' Duración de '+duration[1]+' minutos.'
    rate = re.search(r'(\d+(?:,\d+)?) (?:euros|€) por familia',text,re.I)
    if rate:
        desc += ' Tarifa familiar de '+rate[1]+' €. Consulta las condiciones del grupo.'
    deposit = re.search(r'Fianza de (\d+) euros',text,re.I)
    if deposit:
        desc += ' Fianza de '+deposit[1]+' €.'
    lang = re.search(r'Idioma: (castellano / valenciano|castellano|euskera|valenciano)',text,re.I)
    if lang:
        desc += ' En '+lang[1].lower()+'.'
    return dict(city=city,sourceName=source,link=link,title=title,venue=venue,cat=category,img=img,
                slug=urlsplit(link).path.strip('/').split('/')[-1][:80],sessions=sessions,
                desc=desc,verified=str(TODAY),reservation=bool(re.search('reserva previa|inscripciones',text,re.I)),
                price=0 if re.search(r'actividad gratuita\b',text,re.I) else None,**limits)


def fetch(url):
    request = Request(url,headers={'User-Agent':BOT})
    with urlopen(request,timeout=18) as response:
        if response.url != url:
            raise ValueError('Redirección inesperada')
        return response.read(2000000).decode('utf-8')


def candidates(city, html):
    soup = BeautifulSoup(html,'html.parser')
    base = SOURCES[city][1]
    result = {}
    for a in soup.select('a[href]'):
        url = urljoin(base,a['href'])
        path = urlsplit(url).path
        if not url.startswith(base.split('?')[0].removesuffix('buscar')):
            continue
        if not re.fullmatch(r'.*/(?:actividades|agenda)/[a-z0-9-]+/?',path) or '?' in url or '#' in url:
            continue
        if path.endswith(('/buscar','/contacto')) or (city=='donostia' and not a.find_parent('h3')):
            continue
        if city=='donostia':
            block = a.find_parent(class_='li-agenda')
            stamp = datetime.strptime(clean(block.select_one('.fecha-categoria'))[:10],'%d/%m/%Y')
            if not TODAY<=stamp.date()<LIMIT:
                continue
            label = clean(block)
        else:
            label = clean(a)
        result[url] = path.rstrip('/').split('/')[-1].replace('-',' ')+' '+label[:450]
    return result


def review(city, score, previous):
    name,index = SOURCES[city]
    robots = RobotFileParser()
    robots.parse(fetch(urljoin(index,'/robots.txt')).splitlines())
    def read(url):
        if urlsplit(url).netloc!=urlsplit(index).netloc or not robots.can_fetch(BOT,url):
            raise ValueError('robots.txt')
        time.sleep(max(2,robots.crawl_delay(BOT) or 0))
        return fetch(url)
    links = candidates(city,read(index))
    if not links:
        raise ValueError('Sin enlaces reconocibles')
    scores = score(links)
    for url,label in links.items():
        if re.search('taller familiar|para niños|para familias|en familia|infantil',label,re.I):
            scores[url] += 0.6
    ordered = sorted(scores,key=scores.get,reverse=True)
    # Siempre volver a comprobar fichas publicadas, con un límite diario por web.
    existing = sorted((u for u in previous if previous[u]['city']==city),key=lambda u:previous[u]['verified'])
    new = [u for u in ordered if u not in existing]
    selected = (existing[:4]+new+existing[4:])[:6]
    print(name,len(links),'candidatas,',len(selected),'consultas')
    good = 0
    for url in selected:
        try:
            row = parse(city,url,BeautifulSoup(read(url),'html.parser'))
            if row=='cancel':
                previous.pop(url,None)
                print('Retirada',url)
            elif row:
                merge({city:[]},dict(events=[row],cancelled=[]),str(TODAY))
                previous[url] = row
                print('Verificada',url,len(row['sessions']))
            good += 1
        except (OSError,ValueError,TypeError,AttributeError,IndexError) as error:
            print('No verificable',url,type(error).__name__)
    if not good:
        raise ValueError('Sin fichas accesibles')


def main():
    score = ranker()
    path = Path('automatico.json')
    previous = {}
    for row in json.loads(path.read_text())['events']:
        row['sessions'] = [s for s in row['sessions'] if s[:10]>=str(TODAY)]
        if row['sessions'] and row['verified']>=str(TODAY-timedelta(days=5)):
            previous[row['link']] = row
    failures = []
    for city in SOURCES:
        try:
            review(city,score,previous)
        except (OSError,ValueError,TypeError,AttributeError,IndexError) as error:
            failures.append(city)
            print('::warning::Fuente sin verificar',city,type(error).__name__)
    if len(failures)==len(SOURCES):
        raise RuntimeError('No se pudo consultar ninguna fuente')
    output = dict(events=list(previous.values()),cancelled=[])
    merge({city:[] for city in SOURCES},output,str(TODAY))
    path.write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n')


if __name__ == '__main__':
    main()
