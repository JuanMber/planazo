"""Daily discovery from official calendars, local guides and tourism."""
import json
import re
from datetime import datetime, timedelta
from html import unescape
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree
from time import sleep
from bs4 import BeautifulSoup
from agente import ranker, fetch, MONTHS, TODAY, BOT
from canallita import AUTO, CATALOG, CITIES, valid, combine

GUIDE='https://es.newtable.com/ciudades/'
TOUR='https://sansebastianturismoa.eus/'
WINE='https://thewineplace.es/categoria-producto/cata'
VINO='https://vinoycompania.com/eventos/?ical=1'
AKUA='https://clubsinvalencia.com/es/clubs/akuarela-playa'
CLUB='https://lostinworld.es/guia/discotecas-mayores-30-madrid'
TOP='https://topcocktailbars.es/locales-sitemap.xml'
robots={}
def read(url):
    root=urljoin(url,'/')
    if root not in robots:
        policy=RobotFileParser()
        policy.parse(fetch(root+'robots.txt').splitlines())
        robots[root]=policy
    policy=robots[root]
    if not policy.can_fetch(BOT,url):
        raise ValueError('robots.txt')
    sleep(max(2,policy.crawl_delay(BOT) or 0))
    return fetch(url)

def soup(html):
    return BeautifulSoup(html,'html.parser')

def event(source,city,title,venue,tag,when,url,desc,pic):
    return valid(dict(source=source,city=city,name=title.strip(),zone=venue,tag=tag,
        date=when.strftime('%Y-%m-%dT%H:%M'),link=url,desc=desc,c=5,pic=pic,ages='123'))

def madrid(raw):
    for block in re.sub(r'\r?\n[ \t]','',raw).split('BEGIN:VEVENT')[1:]:
        fields=dict(line.split(':',1) for line in block.split('END:VEVENT')[0].splitlines() if ':' in line)
        if 'Madrid' not in fields.get('LOCATION','') or fields.get('STATUS')=='CANCELLED':
            continue
        when=datetime.strptime(fields['DTSTART;TZID=Europe/Madrid'],'%Y%m%dT%H%M%S')
        name=fields['SUMMARY'].replace('\\,',',').strip()
        if 'cata' in name.lower():
            yield event('vino','M',name,'Vino & Compañía','Cata de vinos',when,fields['URL'],
                        'Cata en la plaza de Olavide, 5. Consulta el programa y las plazas de esta sesión.',16)

def valencia(raw):
    for a in soup(raw).select('article.product.product_cat-cata.instock'):
        text=' '.join(a.stripped_strings)
        day=re.search(r'Cata (\d\d/\d\d/20\d\d)',text)
        time=re.search(r'De (\d\d:\d\d) a (\d\d:\d\d)',text)
        if not day or not time or 'Almirante Cadarso 14' not in text or 'Valencia' not in text:
            continue
        price=re.search(r'(\d+),00\s*€',text)
        title=a.select_one('.nombre_cata').get_text(strip=True)
        yield event('wine','V',title,'The Wine Place','Cata'+(' · '+price[1]+' €' if price else ''),
            datetime.strptime(day[1]+time[1],'%d/%m/%Y%H:%M'),WINE,
            'Cata en Almirante Cadarso, 14. Termina a las '+time[2]+'. Elige la fecha en el calendario del organizador.',7)

def donostia(raw):
    links={}
    for x in json.loads(raw):
        if x['status']!='publish' or not x['link'].startswith(TOUR+'agenda/'):
            continue
        name=unescape(x['title']['rendered'])
        if re.search('infantil|niñ|familia|8-12|menores|cancelad|agotad',name,re.I):
            continue
        if name.lower().startswith('taller de cocina'):
            links[x['link']]=name
    for url,title in list(links.items())[:7]:
        text=' '.join(soup(read(url)).stripped_strings)
        match=re.search(r'(\d{1,2}) (\w+) (20\d\d) (\d\d:\d\d) [–-]',text)
        venue=re.search(r'Lugar: ([^()]{2,55}) \(San Sebastián\)',text)
        if not match or not venue or re.search('agotad[ao]s|cancelad[ao]|sin plazas',text,re.I):
            continue
        when=datetime.strptime(f'{match[1]}-{MONTHS.index(match[2].lower())+1}-{match[3]} {match[4]}','%d-%m-%Y %H:%M')
        price=re.search(r'Precio: (\d+) €',text)
        yield event('turismo','S',title.split(':')[-1].strip(),venue[1],'Taller de cocina'+(' · '+price[1]+' €' if price else ''),
                    when,url,'Taller presencial en '+venue[1]+'. Consulta el menú y la inscripción en San Sebastián Turismo.',28)

def openings(city,raw):
    for i,a in enumerate(soup(raw).select('a[href*="/restaurantes/"]')[:5]):
        parts=list(a.stripped_strings)
        if len(parts)<5 or parts[0]!='Abierto en:' or parts[2]!=CITIES[city]:
            continue
        month,year=parts[1].lower().split()
        age=(TODAY.year-int(year))*12+TODAY.month-MONTHS.index(month)-1
        if not 0<=age<=6:
            continue
        yield valid(dict(city=city,source='newtable',name=parts[3],zone=CITIES[city],c=1,ages='123',
            tag='Apertura · '+parts[1].lower(),pic=[14,25,5,6,26][i],link=urljoin(GUIDE,a['href']),
            desc='NewTable sitúa la apertura en '+parts[1].lower()+'. Consulta su ficha para ver el concepto, la dirección y las reservas.'))

def tardeo(raw):
    for a in soup(raw).select('a[href^="/discotecas/madrid/"]'):
        parts=list(a.stripped_strings)
        m=re.search(r'/(\d{1,2})-(\w+)-(20\d\d)-',a['href'])
        if not m or len(parts)<5 or 'tardeo' not in parts[4].lower():
            continue
        venue,clock=parts[3].split(' · ')
        when=datetime.strptime(f'{m[1]}-{MONTHS.index(m[2])+1}-{m[3]} {clock}','%d-%m-%Y %H:%M')
        if 14<=when.hour<22:
            yield event('tardeo','M',parts[4].capitalize(),venue,'Tardeo',when,urljoin(CLUB,a['href']),
                        'Sesión de tarde en '+venue+'. Confirma las condiciones de entrada de la fiesta.',10)

def playa(raw):
    for item in soup(raw).select('li'):
        text=' '.join(item.stripped_strings)
        m=re.match(r'sábado, (\d+) (\w{3}) · (\d\d:\d\d) S[ÁA]BADO (\d+) TARDEO',text,re.I)
        if not m or int(m[1])!=int(m[4]):
            continue
        for offset in range(46):
            day=TODAY+timedelta(days=offset)
            if day.weekday()==5 and day.day==int(m[1]) and MONTHS[day.month-1][:3]==m[2]:
                yield event('akuarela','V','Tardeo en Akuarela Playa','Akuarela Playa','Tardeo',datetime.fromisoformat(str(day)+'T'+m[3]),
                    AKUA,'Sesión de sábado junto a la playa. Consulta el cartel y comprueba la fecha antes de comprar.',11)

def cocktails(raw):
    links=[n.text for n in ElementTree.fromstring(raw).findall('{*}url/{*}loc')
           if n.text and re.fullmatch('https://topcocktailbars[.]es/locales/[a-z0-9-]+/',n.text)]
    if not links:
        raise ValueError('Listado vacío')
    base=json.loads(CATALOG.read_text())
    known={p['name'].lower() for p in base}
    prior=[p for p in json.loads(AUTO.read_text()) if p['source']=='cocktails' and p['link'] in links]
    # Revisar un grupo rotativo de fichas de la guía sin recorrerla entera.
    priority=[x for x in links if any(k in x for k in ['osaka-madrid','devils-cut','angelita'])]
    start=TODAY.toordinal()*3
    selected=list(dict.fromkeys(priority[:2]+[links[(start+i)%len(links)] for i in range(3)]))
    for url in selected:
        page=soup(read(url))
        title=page.title.text.split(' - TopCocktailsBars')[0].strip()
        locations=[n.get_text(strip=True) for n in page.select('p.elementor-heading-title')]
        prior=[p for p in prior if p['link']!=url]
        for city,name in CITIES.items():
            if name in locations and title.lower() not in known:
                prior.append(valid(dict(city=city,source='cocktails',name=title,zone=name,tag='Top Cocktail Bars',
                    c=3,ages='123',pic=19,link=url,desc='Barra recogida en la guía Top Cocktail Bars. Consulta la ficha de la guía para contactar con el local.')))
    return prior[-12:]

def main():
    automatic=json.loads(AUTO.read_text())
    score=ranker(['Cata de vinos y maridajes, degustación, taller gastronómico de cocina',
                  'Apertura de restaurante o coctelería de autor premiada',
                  'Tardeo, copas y sesiones de baile para adultos',
                  'Curso infantil, actividad escolar, empleo, publicidad y promociones'])
    tasks=[('vino','M',VINO,madrid),('wine','V',WINE,valencia),
           ('turismo','S',TOUR+'wp-json/wp/v2/evento?search=taller%20de%20cocina&per_page=30',donostia),
           ('tardeo','M',CLUB,tardeo),('akuarela','V',AKUA,playa),
           ('cocktails',None,TOP,cocktails)]
    for city,slug in zip(CITIES,['madrid','valencia','san-sebastian']):
        tasks.append(('newtable',city,GUIDE+slug+'/top',lambda raw,c=city:openings(c,raw)))
    ok=0
    for source,city,url,parse in tasks:
        try:
            rows=list(parse(read(url)))
            if not rows and source not in ('tardeo','akuarela','newtable'):
                raise ValueError('Faltan datos verificables')
            rows=[p for p in rows if 'date' not in p or str(TODAY)<=p['date']<str(TODAY+timedelta(days=46))]
            if rows:
                scores=score({i:p['name']+' '+p['tag'] for i,p in enumerate(rows)})
                rows=[rows[i] for i in sorted(scores,key=scores.get,reverse=True)
                      if not re.search('cancelad|agotad|aplazad|menores|infantil|familia|escolar',rows[i]['name'],re.I)]
            print(source,city,len(rows),'fichas')
            automatic=[p for p in automatic if p['source']!=source or (city and p['city']!=city)]+rows
            ok+=1
        except (ValueError,OSError,KeyError,AttributeError,IndexError,TypeError,ElementTree.ParseError) as err:
            print('::warning::Sin verificar',source,city,type(err).__name__,str(err)[:80])
    if not ok:
        raise RuntimeError('No se pudo revisar ninguna agenda')
    automatic=[p for p in automatic if 'date' not in p or p['date']>=str(TODAY)]
    base=json.loads(CATALOG.read_text())
    result=combine(base,automatic)
    print(len(result)-len(base),'planes complementarios')
    AUTO.write_text(json.dumps(result[len(base):],ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':
    main()
