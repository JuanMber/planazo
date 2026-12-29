"""Validate the agent's data before merging it into the public agenda."""
import json
import re
import unicodedata
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

DOMAINS = {
    'madrid': 'mataderomadrid.org mncn.csic.es gruposmedia.com museodelprado.es museoreinasofia.es madrid.es cinetecamadrid.com caixaforum.org',
    'valencia': 'ivam.es caixaforum.org valencia.es visitvalencia.com dival.es cac.es ivc.gva.es ateneovalencia.es',
    'donostia': 'cristinaenea.eus kutxafundazioa.eus donostiakultura.eus santelmomuseoa.eus tabakalera.eus donostia.eus victoriaeugenia.eus kursaal.eus',
}
CATEGORIES = {'Cine y espectáculos','Museos y talleres','Aire libre y naturaleza','Deporte'}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def key(plan):
    def norm(text):
        return ''.join(c for c in unicodedata.normalize('NFD',text.lower()) if c.isalnum())
    return norm(plan['title']), norm(plan['venue']), plan['day'], plan['time']


def validate_source(row):
    city = row['city']
    url = urlsplit(row['link'])
    check(url.scheme == 'https' and url.path.strip('/') and
          any(url.netloc == d or url.netloc.endswith('.'+d) for d in DOMAINS[city].split()), 'Fuente no admitida')
    date.fromisoformat(row['verified'])


def merge(groups, data, today):
    for cancel in data['cancelled']:
        validate_source(cancel)
        city = cancel['city']
        groups[city][:] = [p for p in groups[city] if p['id'] != cancel['id'] or p['day'] != cancel['day']]
    known = {city:{key(p) for p in plans} for city,plans in groups.items()}
    seen = set()
    for row in data['events']:
        validate_source(row)
        city = row['city']
        check(re.fullmatch('[a-z0-9-]{1,80}',row['slug']), 'Identificador inválido')
        check(row['cat'] in CATEGORIES and re.fullmatch('[a-z]+',row['img']) and
              Path('site/img',row['img']+'.webp').is_file(), 'Categoría o imagen inválida')
        check(all(isinstance(row[k],str) and 0 < len(row[k].strip()) <= 500 and '<' not in row[k]
                  for k in ('title','venue','desc','sourceName')), 'Texto inválido')
        lo,hi = row.get('lo',0),row.get('hi',17)
        check(type(lo) is int and type(hi) is int and 0 <= lo <= hi <= 17, 'Edad inválida')
        check(row.get('price') in (0,None) and type(row.get('reservation',False)) is bool, 'Tarifa o reserva inválida')
        check(row['sessions'], 'Sin sesiones')
        for session in row['sessions']:
            day,time = session.split()
            check(date.fromisoformat(day).isoformat()==day and re.fullmatch('(?:[01][0-9]|2[0-3]):[0-5][0-9]',time), 'Fecha u hora inválida')
            uid = f"editorial-{city}-{row['slug']}-{day}-{time}"
            check(uid not in seen, 'Sesión duplicada '+uid)
            seen.add(uid)
            if day < today:
                continue
            plan = {k:row[k] for k in ('title','venue','desc','sourceName','cat','img','link','city')}
            plan.update(id=uid,day=day,time=time,lo=lo,hi=hi,age='lo' in row or 'hi' in row,
                        price=row.get('price'),reservation=row.get('reservation',False),
                        outside=row['cat'].startswith('Aire'),verified=row['verified'])
            if key(plan) not in known[city]:
                groups[city].append(plan)
                known[city].add(key(plan))


def apply_agenda(madrid,cities,today):
    groups = {'madrid':madrid,**cities}
    auto = json.loads(Path('automatico.json').read_text())
    check(not auto['cancelled'], 'El agente solo puede retirar sus propias sesiones')
    check(len(auto['events']) <= 108, 'Demasiadas propuestas')
    for row in auto['events']:
        check(len(row['sessions'])<=60, 'Demasiadas sesiones')
        # Los calendarios manuales pueden usar un título abreviado o una noticia común.
        listings = groups[row['city']]
        row['sessions'] = [s for s in row['sessions'] if not any(
            s == p['day']+' '+(p.get('time') or '') and
            (p.get('link')==row['link'] or
             ('gabonak-zuretzat' in row['link'] and
              p.get('sourceName')=='Fundación Cristina Enea'))
            for p in listings)]
    auto['events'] = [r for r in auto['events'] if r['sessions']]
    merge(groups,auto,today)
    merge(groups,json.loads(Path('editorial.json').read_text()),today)


if __name__ == '__main__':
    apply_agenda([],{'donostia':[],'valencia':[]},'2000-01-01')
