"""Validate the daily suggestions and merge with the curated Canallita list."""
import json
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

CATALOG = Path('site/canallita/planes.json')
AUTO = Path('canallita_auto.json')
CITIES = {'M':'Madrid','V':'Valencia','S':'San Sebastián'}
SOURCES = {
    'cocktails':('topcocktailbars.es','/locales/'),
    'newtable':('es.newtable.com','/ciudades/'),
    'vino':('vinoycompania.com','/eventos/'),
    'wine':('thewineplace.es','/categoria-producto/cata'),
    'turismo':('sansebastianturismoa.eus','/agenda/'),
    'tardeo':('lostinworld.es','/discotecas/madrid/'),
    'akuarela':('clubsinvalencia.com','/es/clubs/akuarela-playa'),
}
def valid(row):
    source=row['source']
    host,path=SOURCES[source]
    link=urlsplit(row['link'])
    if (link.scheme!='https' or link.netloc!=host or not link.path.startswith(path)
            or not re.fullmatch(r'https://[a-zA-Z0-9./%_-]+',row['link'])):
        raise ValueError('Enlace externo no permitido')
    if row['city'] not in CITIES or row['ages'] not in ('123','23','12'):
        raise ValueError('Ciudad o edad incorrecta')
    if type(row['pic']) is not int or not Path(f"site/canallita/img/{row['pic']}.webp").is_file():
        raise ValueError('Imagen incorrecta')
    keys={'source','city','name','zone','tag','desc','ages','pic','link','c'}
    if row['c']==5 and source!='newtable':
        keys.add('date')
        datetime.strptime(row['date'],'%Y-%m-%dT%H:%M')
    elif (row['c'],source) not in [(1,'newtable'),(3,'cocktails')]:
        raise ValueError('Tipo incorrecto')
    if set(row)!=keys or any(not re.fullmatch(r'[^<>\x00-\x1f]{1,250}',row[k]) for k in ('name','zone','tag','desc')):
        raise ValueError('Contenido incorrecto')
    return row

def combine(base,extra):
    if len(extra)>100:
        raise ValueError('Demasiadas entradas')
    rows=base.copy()
    for row in extra:
        valid(row)
        def same(p):
            if p['city']!=row['city'] or p.get('date')!=row.get('date'):
                return False
            return (p['link'].lower()==row['link'].lower() or p['name'].casefold()==row['name'].casefold()
                    or (row.get('date') and p['zone']==row['zone']))
        if not any(same(p) for p in rows):
            rows.append(row)
    return rows

if __name__=='__main__':
    import sys
    extra=json.loads(AUTO.read_text())
    rows=combine(json.loads(CATALOG.read_text()),extra)
    print('Canallita',len(rows),'fichas tras eliminar duplicados')
    if '--build' in sys.argv:
        CATALOG.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
