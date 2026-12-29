"""Calendario de El Retiro y funciones contrastadas con Grupo Smedia."""
from datetime import datetime
import re
from urllib.request import urlopen
from zoneinfo import ZoneInfo

CALENDAR = 'https://teatrotiteresretiro.es/programacion/?ical=1'
PUPPETS = 'Teatro de Títeres de El Retiro'
SHOWS = [
    dict(slug='magia', title='1, 2, 3... ¡Magia!', venue='Pequeño Teatro Gran Vía',
         lat=40.422, lon=-3.7088, lo=3, img='show',
         link='https://gruposmedia.com/pequeno-teatro-gran-via/1-2-3-magia/',
         guide='Sapos y Princesas',
         review='https://saposyprincesas.elmundo.es/actividades-ninos/madrid/espectaculos/circo-y-magia/1-2-3-magia',
         desc='Magia participativa con Javi Rufo en Gran Vía, 66. Duración de 80 minutos.',
         dates=['2026-12-30'] + [f'2027-01-{n:02}' for n in (2,3,4,5,7,8,9,10,16,17,23,24,30,31)]),
    dict(slug='hilo', title='El hilo invisible', venue='Teatro Alcázar',
         lat=40.4176, lon=-3.6994, lo=4, img='music',
         link='https://gruposmedia.com/teatro-alcazar/el-hilo-invisible/',
         guide='Mamá tiene un Plan',
         review='https://mamatieneunplan.com/el-musical-el-hilo-invisible-en-madrid/',
         desc='Musical sobre los vínculos familiares en la calle Alcalá, 20. Duración de 90 minutos.',
         dates=[f'2027-01-{n:02}' for n in (3,4,10,17,24)])
]


def normalize(text):
    return re.sub(r'[^a-z0-9áéíóúñ]', '', text.casefold())


def venue_key(name):
    for alias in ('casa de vacas', 'eugenio trías', 'títeres de el retiro'):
        if alias in name.casefold():
            return alias
    return normalize(name)


def calendar_items(raw):
    # The published calendar provides individual Madrid-local performances.
    unfolded = re.sub(r'\r?\n[ \t]', '', raw)
    if 'END:VCALENDAR' not in unfolded:
        raise ValueError('Calendario incompleto')
    for block in re.findall(r'BEGIN:VEVENT(.*?)END:VEVENT', unfolded, re.S):
        fields = {}
        for line in block.splitlines():
            key, _, value = line.partition(':')
            fields[key] = value.replace(r'\,', ',').strip()
        if fields.get('STATUS') == 'CANCELLED' or 'Infantil' not in fields.get('CATEGORIES','').split(','):
            continue
        link = fields.get('URL', '')
        if not re.fullmatch(r'https://teatrotiteresretiro\.es/evento/[\w%/-]+', link):
            continue
        try:
            start = datetime.strptime(fields['DTSTART;TZID=Europe/Madrid'], '%Y%m%dT%H%M%S')
            title = fields['SUMMARY']
            venue = fields['LOCATION'].split(',')[0]
        except (KeyError, ValueError):
            continue
        plan = dict(id='retiro-'+start.strftime('%Y%m%d%H%M')+'-'+normalize(title),
                    title=title, day=start.date().isoformat(), time=start.strftime('%H:%M'),
                    venue=venue, link=link, sourceName=PUPPETS, outside=venue==PUPPETS)
        if venue == PUPPETS:
            plan.update(lat=40.418745, lon=-3.686639)
        if title=='CircOland' and plan['day']=='2027-01-02':
            plan.update(lo=4, age=True, price=0, reservation=True,
                        desc='Circo y títeres. Descarga gratuita de entradas desde el 31 de diciembre a las 10:00.')
        yield plan


def supplement(events):
    try:
        with urlopen(CALENDAR, timeout=20) as response:
            performances = list(calendar_items(response.read().decode('utf-8-sig')))
    except (OSError, ValueError) as error:
        print('Calendario de títeres sin verificar:', error)
        performances = []

    today = datetime.now(ZoneInfo('Europe/Madrid')).date().isoformat()
    for show in SHOWS:
        for day in show['dates']:
            if day >= today:
                plan = {k:v for k,v in show.items() if k not in ('dates','slug')}
                plan.update(id=show['slug']+'-'+day, day=day, time='12:30', minTicket=15,
                            age=True, sourceName='Grupo Smedia', reviewed='29 dic 2026')
                performances.append(plan)

    items = list(events.values())
    for plan in performances:
        matches = [p for p in items if p['day']==plan['day']
                   and normalize(p['title'])==normalize(plan['title'])
                   and venue_key(p['venue'])==venue_key(plan['venue'])
                   and p['time'] in ('',plan['time'])]
        if matches:
            existing = matches[0]
            plan['id'] = existing['id']
            existing.update(plan)
            for duplicate in matches[1:]:
                items.remove(duplicate)
        else:
            defaults = dict(cat='Cine y espectáculos', img='show', desc='', lo=0, hi=17,
                            age=False, price=None, outside=False, reservation=False)
            items.append(defaults | plan)
    return items
