from editorial import apply_agenda
"""Madrid family events from public feeds and reviewed listings."""
from ampliacion import playgrounds, programme
from ciudades import regional_agendas
from fuentes import supplement
import json,re,sys,urllib.request,datetime,pathlib
from zoneinfo import ZoneInfo
url='https://datos.madrid.es/egob/catalogo/206974-0-agenda-eventos-culturales-100.json'
raw=open(sys.argv[1],'rb') if len(sys.argv)>1 else urllib.request.urlopen(url,timeout=60)
events={}
for x in json.load(raw)['@graph']:
    if not re.search('Niños|Familias',x.get('audience','')):continue
    day=x['dtstart'][:10]
    if day!=x['dtend'][:10] or not x['link'].startswith(('http://www.madrid.es/','https://www.madrid.es/')):continue
    title=x['title'].strip()
    venue=x.get('event-location','')
    desc=' '.join(x['description'].split())
    s=(title+' '+desc).lower()
    if 'público adulto' in s: continue
    lo,hi=0,17
    ages=re.search(r'(?:entre|de) (\d{1,2}) (?:a|y) (\d{1,2}) años',s)
    minimum=re.search(r'(a partir de|desde|mayores de) (\d{1,2}) años',s)
    if ages: lo,hi=map(int,ages.groups())
    elif minimum: lo=int(minimum[2])+(minimum[1]=='mayores de')
    typ=(title+' '+x.get('@type','').split('/')[-1]).lower()
    cat,img='Cine y espectáculos','show'
    if re.search('senda|yincana|itinerario|cabalgata|pasacalles|cantos de aves',typ):
        cat,img='Aire libre y naturaleza','bird' if 'ave' in typ or 'ornito' in typ else 'park' if 'yincana' in typ else 'king'
    elif re.search('taller|exposici|artesano|manualidad',typ):
        cat,img='Museos y talleres','craft' if 'collage' in typ else 'art'
    elif re.search('danza|ballet',typ):img='dance'
    elif re.search('concierto|música',typ):img='music'
    elif 'rey' in typ:img='king'
    if x['id']=='50149587':title='Yincana en El Retiro'
    if x['id']=='50513166':title='Aves de Pradolongo'
    loc=x.get('location') or {}
    key=(title,day,x['time'],venue)
    events[key]=dict(id=x['id'],title=title,day=day,time=x['time'],venue=venue,desc=desc[:1200],cat=cat,img=img,lo=lo,hi=hi,age=bool(ages or minimum),price=0 if x['free'] else None,link=x['link'].replace('http:','https:'),lat=loc.get('latitude'),lon=loc.get('longitude'),outside=cat.startswith('Aire'),reservation='reserva previa' in s or 'inscripción' in s)
if not events:raise ValueError('No family events, keeping previous snapshot')
print(len(events),len({x['venue'] for x in events.values()}))
cities = regional_agendas()
checked = datetime.datetime.now(ZoneInfo('Europe/Madrid'))
unavailable = []
for city in ('valencia', 'donostia'):
    if city not in cities:
        unavailable.append(city)
    cities.setdefault(city, []).extend(programme(city, checked.date().isoformat()))
madrid = supplement(events)
for plan in madrid:
    slug = {'50486158':'los-muppets-0','50486156':'el-tour-de-los-muppets'}.get(plan['id'])
    if slug and not plan['time']:
        plan.update(time='18:00', venue='Cineteca Madrid · Sala Azcona',
                    link='https://www.mataderomadrid.org/programacion/'+slug,
                    desc=plan['desc'].replace('&amp;gt;', ''), reviewed='29 dic 2026',
                    sourceName='Ayuntamiento de Madrid y Matadero Madrid')
madrid.extend(programme('madrid',checked.date().isoformat()))
apply_agenda(madrid,cities,checked.date().isoformat())
data = dict(source=url, checked=checked.isoformat(), items=madrid,
            cities=cities, unavailable=unavailable, playgrounds=playgrounds())
pathlib.Path('site/data.json').write_text(json.dumps(data, ensure_ascii=False))
