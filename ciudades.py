"""Public performances in Valencia and Donostia. All times local."""
import json
import re
from datetime import datetime
from html import unescape
from urllib.request import urlopen
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

KULTUR = 'https://opendata.euskadi.eus/contenidos/ds_eventos/agenda_cultura_euskadi/es_kultura/adjuntos/kulturklik.json'
ESCALANTE = 'https://escalantecentreteatral.dival.es/'
CATALOG = ESCALANTE + 'wp-json/wp/v2/espectaculo?per_page=50&_fields=slug,title,link,status'
REVIEWED = '29 dic 2026'


def performance(city, key, title, venue, day, time, link, source, age):
    return dict(city=city, id=f'{city}-{key}-{day}-{time}', title=title, venue=venue,
                day=day, time=time, link=link, sourceName=source, lo=age, hi=17,
                age=bool(age), cat='Cine y espectáculos', img='show', price=None,
                desc='', outside=False)


def valencia(catalog):
    # The REST catalogue supplies the listing, but public sessions and ages
    # are checked manually to avoid including school-only performances.
    shows = {
        'un-nadal-de-circ-amb-escalante': (7, ['12-29 18:00', '01-02 18:00', '01-03 12:00', '01-03 18:00']),
        'punta': (4, ['01-30 17:30', '01-31 11:30']),
        'abans-de-caure': (5, ['02-13 17:30', '02-14 11:30']),
        'monstre-rosa': (3, ['03-06 17:30', '03-07 11:30']),
    }
    for entry in catalog:
        key = entry['slug']
        if key not in shows or entry['status'] != 'publish':
            continue
        link = entry['link']
        if not link.startswith(ESCALANTE+'espectaculo/'):
            continue
        age, sessions = shows[key]
        circus = key.startswith('un-nadal')
        venue = 'Jardines de Viveros' if circus else 'Centro Cultural Nau 3 Ribes'
        for session in sessions:
            day, time = session.split()
            day = ('2026-' if day.startswith('12') else '2027-') + day
            plan = performance('valencia', key, unescape(entry['title']['rendered']),
                               venue, day, time, link, 'Escalante Centre Teatral', age)
            plan.update(reviewed=REVIEWED, ticket=5, lat=39.48 if circus else 39.458,
                        lon=-0.368 if circus else -0.378, desc='Entrada de 5 € por persona.')
            if circus:
                plan['desc'] += ' Circo con música en directo, sin texto, en la carpa de Viveros. Duración de 70 minutos.'
            yield plan


def donostia(events):
    # Additional family shows verified in Donostia Kultura's children's programme.
    reviewed = {'musu-bete-urte': ('Musu bete urte', 3),
                'atearen-bestaldean': ('Atearen bestaldean', 2),
                'ene-kantak-amagoia-dragoia-donostiasan-sebastian-': ('Amagoia Dragoia · Ene Kantak', 2),
                'scrooge-eta-mamuak': ('Scrooge eta mamuak', 6),
                'bidutzi': ('Bidutzi', 3),
                'magiaz-blai': ('Magiaz blai', 4),
                'kidam-eta-trapuzko-superheroia': ('Kidam eta trapuzko superheroia', 0),
                'amama-irrifarreen-ondarea': ('Amama · Irrifarreen ondarea', 0),
                'debestof': ('Debestof', 3),
                'metabasis': ('Metábasis', 0),
                '104-haurra': ('104. Haurra', 5),
                'gota': ('Gota', 4),
                'lamiaren-ispilua': ('Lamiaren ispilua', 2),
                'noa-uy-uy-uy': ('Noa, uy, uy, uy', 2)}
    for entry in events:
        if entry.get('eventTownName') != 'Donostia / San Sebastián':
            continue
        title = entry['documentName']
        link = entry.get('friendlyUrl','')
        match = re.fullmatch(r'https://www.kulturklik.euskadi.eus/evento/\d{4}/\d{2}/\d{2}/([^/]+)/[^?]+', link)
        if not match or entry.get('eventStartDate') != entry.get('eventEndDate'):
            continue
        key = match[1]
        if key not in reviewed and not re.search(r'\b(infantil|familiar|para niños|en familia)\b', title+' '+entry['eventType'], re.I):
            continue
        if re.search('cancelad|suspendid|aplazad', entry.get('eventStatus','')+' '+title, re.I):
            continue
        try:
            day = datetime.strptime(entry['eventStartDate'],'%d/%m/%Y').date().isoformat()
        except ValueError:
            continue
        source = entry.get('eventSourceUrl','')
        if urlsplit(source).hostname in ('www.donostiakultura.eus','www.victoriaeugenia.eus') and source.startswith('https://'):
            link = source
        title, age = reviewed.get(key, (title, 0))
        times = re.findall(r'\b(?:[01]?\d|2[0-3]):[0-5]\d\b',entry['eventTimeTable'])
        if '+' not in entry['eventTimeTable']:
            times = times[:1]
        for time in dict.fromkeys(times or ['']):
            plan = performance('donostia', key, title, entry['placename'], day, time.zfill(5) if time else '',
                               link, 'Kulturklik · Open Data Euskadi', age)
            if key == 'noa-uy-uy-uy':
                plan['hi'] = 6
            if entry['eventPrice'].lower() in ('gratis','gratuito','libre'):
                plan['price'] = 0
            if entry['eventLanguages']:
                plan['desc'] = 'Idioma de la actividad · '+entry['eventLanguages']
            try:
                lat, lon = float(entry['latwgs84']), float(entry['lonwgs84'])
                if 43.2 < lat < 43.4 and -2.2 < lon < -1.8 and (lat, lon) != (43.320725, -1.984449):
                    plan.update(lat=lat,lon=lon)
            except (TypeError, ValueError):
                pass
            if re.search('taller|exposición',title,re.I):
                plan.update(cat='Museos y talleres',img='craft')
            yield plan


def regional_agendas(snapshot=None):
    today = datetime.now(ZoneInfo('Europe/Madrid')).date().isoformat()
    result = {}
    for city, url, parse in [('valencia',CATALOG,valencia), ('donostia',KULTUR,donostia)]:
        try:
            if snapshot:
                entries = snapshot[city]
            else:
                with urlopen(url,timeout=45) as response:
                    entries = json.load(response)
            plans = {p['id']:p for p in parse(entries) if p['day'] >= today}
            result[city] = list(plans.values())
            print(city,len(plans))
        except (OSError,ValueError,TypeError,KeyError) as error:
            print(city,'sin verificar',error)
    return result
