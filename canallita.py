"""Publication gate. Only the editorial file may introduce a venue."""
import json
import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

CATALOG = Path('site/canallita/planes.json')
AUTO = Path('canallita_auto.json')
CITIES = {'M':'Madrid', 'V':'Valencia', 'S':'San Sebastián'}
TZ = ZoneInfo('Europe/Madrid')
COMMON = {'city','name','zone','tag','desc','ages','pic','link','c','reviewed'}
BLOCKED = {'lostinworld.es','clubsinvalencia.com','newtable.com','topcocktailbars.es',
           'sansebastianturismoa.eus','arteliquido.net','saborea-madrid.com','michelin.com'}


def norm(s):
    return ''.join(ch for ch in unicodedata.normalize('NFD',s.casefold()) if ch.isalnum())


def validate(row, automated=False):
    keys = COMMON | ({'date'} if row['c']==5 else set())
    if automated:
        keys |= {'source','updated'}
        if (row['source']!='madrid-open' or row['c']!=5 or row['city']!='M'
            or not row['link'].startswith('https://www.madrid.es/')):
            raise ValueError('Fuente automática no autorizada')
        if row['updated']:
            datetime.strptime(row['updated'],'%Y-%m-%d')
    if set(row)!=keys or row['city'] not in CITIES or row['c'] not in range(1,6):
        raise ValueError('Ficha incorrecta')
    if not re.fullmatch('1?2?3?',row['ages']) or not row['ages']:
        raise ValueError('Tramo incorrecto')
    if any(not re.fullmatch(r'[^<>\x00-\x1f]{1,400}',row[k]) for k in ('name','zone','tag','desc')):
        raise ValueError('Contenido incorrecto')
    if '"' in row['name'] or type(row['pic']) is not int or not Path(f"site/canallita/img/{row['pic']}.webp").is_file():
        raise ValueError('Nombre o imagen incorrectos')
    url=urlsplit(row['link'])
    if (url.scheme!='https' or not re.fullmatch(r'[a-z0-9.-]+',url.netloc)
        or re.search(r"""[\s"'<>\\]""",row['link'])
        or any(url.netloc==host or url.netloc.endswith('.'+host) for host in BLOCKED)):
        raise ValueError('Se requiere una fuente directa')
    datetime.strptime(row['reviewed'],'%Y-%m-%d')
    if row['c']==5:
        datetime.strptime(row['date'],'%Y-%m-%dT%H:%M')


def combine(base,extra):
    if len(extra)>100:
        raise ValueError('Volumen inesperado')
    rows=[]
    seen=set()
    for automated,group in ((False,base),(True,extra)):
        for row in group:
            validate(row,automated)
            key=(row['city'],norm(row['name']),row.get('date'))
            if key in seen:
                if not automated:
                    raise ValueError('Duplicado editorial')
                continue
            seen.add(key)
            rows.append(row)
    return rows


if __name__=='__main__':
    rows=combine(json.loads(CATALOG.read_text()),json.loads(AUTO.read_text()))
    print('Canallita',len(rows),'fichas tras eliminar duplicados')
    if '--build' in sys.argv:
        CATALOG.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
