"""Daily discovery. Only open data endpoints may be fetched. Never crawl venue URLs."""
import json
import os
import re
from datetime import datetime,timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request,build_opener,HTTPRedirectHandler

from agente import ranker
from canallita import AUTO,CATALOG,CITIES,TZ,combine,norm,validate

MADRID='https://datos.madrid.es/egob/catalogo/206974-0-agenda-eventos-culturales-100.json'
QUERY="""SELECT DISTINCT ?local ?nombre ?web ?ciudad WHERE {
 VALUES ?ciudad { wd:Q2807 wd:Q8818 wd:Q10313 }
 VALUES ?tipo { wd:Q11707 wd:Q187456 wd:Q622425 wd:Q206953 }
 ?local wdt:P131 ?ciudad; wdt:P31 ?tipo; wdt:P856 ?web; rdfs:label ?nombre .
 FILTER (LANG(?nombre)="es")
 FILTER NOT EXISTS { ?local wdt:P576 ?cierre }
} LIMIT 150"""
WIKIDATA='https://query.wikidata.org/sparql?'+urlencode(dict(query=QUERY,format='json'))
CITY_IDS={'Q2807':'M','Q8818':'V','Q10313':'S'}
FOOD=re.compile(r'\b(cata de (?:vinos?|cervezas?|quesos?|aceites?)|taller de cocina|maridaje|'
                r'degustación|ruta de (?:tapas|pintxos)|feria gastronómica|festival gastronómico)\b',re.I)
EXCLUDE=re.compile(r'cancelad|aplazad|suspendid|agotad|menores|niñ|infantil|familiar|familias|escolar|juvenil|peques|sin plazas|cup[o] completo',re.I)


class SafeRedirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if not newurl.startswith('https://datos.madrid.es/'):
            raise ValueError('Redirección fuera del catálogo autorizado')
        return super().redirect_request(req,fp,code,msg,headers,newurl)


def fetch(url):
    if url not in (MADRID,WIKIDATA):
        raise ValueError('Origen sin licencia registrada')
    req=Request(url,headers={'User-Agent':'Canallita/1.0 (https://github.com/JuanMber/planazo)',
        'Accept':'application/sparql-results+json' if url==WIKIDATA else 'application/json'})
    with build_opener(SafeRedirect()).open(req,timeout=60) as response:
        modified=response.headers.get('Last-Modified')
        return json.load(response),parsedate_to_datetime(modified).date().isoformat() if modified else ''


def venues(results,base):
    known={(r['city'],norm(r['name'])) for r in base}
    for item in results:
        city=CITY_IDS.get(item['ciudad']['value'].split('/')[-1])
        qid=item['local']['value'].split('/')[-1]
        name=' '.join(item['nombre']['value'].split())
        key=city,norm(name)
        if city and name and key not in known and re.fullmatch('Q[0-9]+',qid):
            known.add(key)
            yield city,name,qid


def report(results,base):
    pending=list(venues(results,base))
    lines=['## Locales pendientes de revisión','Wikidata · CC0. La presencia en esta lista no equivale a una recomendación. Verificar la web del establecimiento, ubicación y propuesta antes de incorporar.']
    if pending:
        score=ranker(['Restaurante, cocina de autor y gastronomía','Bar de pintxos y coctelería',
                      'Discoteca, tardeo y baile','Oficina, centro educativo y administración'])
        scores=score({i:name for i,(_,name,_) in enumerate(pending)})
        for city,label in CITIES.items():
            lines.append('### '+label)
            for i in sorted(scores,key=scores.get,reverse=True):
                c,name,qid=pending[i]
                if c==city:
                    title=re.sub(r'[^\w áéíóúÁÉÍÓÚñÑ.-]',' ',name)[:100]
                    lines.append(f'- [{title}](https://www.wikidata.org/wiki/{qid})')
    print(len(pending),'candidatos sin publicar')
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with Path(os.environ['GITHUB_STEP_SUMMARY']).open('a') as f:
            f.write('\n'.join(lines)+'\n')


def madrid(items,today,updated=''):
    for item in items:
        title=' '.join(item.get('title','').split())
        if not FOOD.search(title) or EXCLUDE.search(' '.join(str(item.get(k,'')) for k in ('title','audience','description','status'))):
            continue
        if not re.search(r'adult[oa]s?|población\s*general|mayores',item.get('audience') or '',re.I):
            continue
        try:
            when=datetime.strptime(item['dtstart'][:10]+'T'+item['time'],'%Y-%m-%dT%H:%M')
            if item['dtend'][:10]!=item['dtstart'][:10] or not today<=when.date()<=today+timedelta(days=45):
                continue
            row=dict(source='madrid-open',city='M',name=title,zone=item['event-location'].strip(),
                     tag='Gastronomía',date=when.isoformat(timespec='minutes'),c=5,ages='123',pic=6,
                     link=item['link'].replace('http://','https://',1),reviewed=str(today),updated=updated,
                     desc='Consulta en la agenda municipal las condiciones de inscripción y el aforo.')
            if not row['zone']:
                continue
            validate(row,True)
            yield row
        except (ValueError,TypeError,KeyError,AttributeError):
            continue


def main():
    base=json.loads(CATALOG.read_text())
    today=datetime.now(TZ).date()
    try:
        results,_=fetch(WIKIDATA)
        report(results['results']['bindings'],base)
    except (OSError,ValueError,KeyError,RuntimeError,TypeError) as err:
        print('::warning::Sin propuestas de Wikidata',type(err).__name__)
    raw,updated=fetch(MADRID)
    if not raw.get('@graph'):
        raise ValueError('Agenda municipal vacía')
    rows=combine(base,list(madrid(raw['@graph'],today,updated)))[len(base):]
    print(len(rows),'eventos municipales adicionales')
    AUTO.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    main()
