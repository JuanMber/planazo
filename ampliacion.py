"""Public play areas and dated local programmes checked against the organisers."""
import json
from urllib.request import urlopen

MAPS = {
    'valencia': 'https://geoportal.valencia.es/server/rest/services/OPENDATA/MedioAmbiente/MapServer/166',
    'donostia': 'https://www.donostia.eus/geozerbitzuak/rest/services/ext/HERRITARRENTZAKO_ZERBITZUAK/MapServer/15',
}


def playgrounds():
    result = {}
    for city, service in MAPS.items():
        try:
            url = service + '/query?where=1=1&outFields=*&outSR=4326&f=geojson'
            with urlopen(url, timeout=25) as response:
                features = json.load(response)['features']
            places = {}
            for feature in features:
                data = feature['properties']
                if city == 'valencia':
                    if data.get('tipo') != 'Juegos Infantiles':
                        continue
                    name, location = data['jardin'], data['barrio']
                else:
                    if data.get('MotaHJ') != 'Publikoa' or not data.get('KopuruaHJ'):
                        continue
                    name, location = data['IzenHJ'], data['IzenKalea']
                if not name or not feature.get('geometry'):
                    continue
                lon, lat = feature['geometry']['coordinates'][:2]
                if not (37 < lat < 44 and -3 < lon < 0):
                    continue
                places[round(lat, 5), round(lon, 5)] = dict(
                    title=name.strip(), venue=location or '', lat=round(lat, 6), lon=round(lon, 6))
            result[city] = list(places.values())
            print(city, 'zonas de juego', len(places))
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(city, 'mapa sin verificar', error)
    return result


VAL = 'https://www.valencia.es/cas/agenda-de-la-ciudad/-/content/'
MUSEUMS = VAL + 'navidad-en-los-museos-municipales-26-27'
TOURISM = VAL + 'actividades-navidenas-gratuitas-de-turismo-26-27'
DEHESA = VAL + 'la-navidad-llega-a-la-devesa-26-27'
GABONAK = ('https://www.donostia.eus/es/gobierno-administracion/estructura-municipal/'
           'areas-organismos-municipales/servicio-promocion-social-educacion/area-juventud/'
           'programas/gabonak-zuretzat-haurrak')
CHRISTMAS = 'https://www.donostia.eus/documents/d/asset-library-194671/np-navidad-2026?download=true'
OKENDO = 'https://www.donostia.eus/es/agenda/belenes-y-figuras-de-navidad'
OUT = 'Aire libre y naturaleza'
ART = 'Museos y talleres'
SHOW = 'Cine y espectáculos'


def programme(city, today):
    plans = []
    def add(key, title, venue, link, days, times, desc, cat=ART, img='art',
            age=0, maximum=17, price=0, booking=False, outdoor=False, source=None, rates=None):
        for day in days:
            date = day if isinstance(day, str) else f'2026-12-{day}' if day >= 29 else f'2027-01-{day:02}'
            if date < today:
                continue
            for time in times.split(','):
                pricing = {}
                if rates:
                    adult, limit, child, older = rates
                    pricing = dict(adultRate=adult, childLimit=limit, childRate=child, olderRate=older)
                plans.append(dict(**pricing, city=city, id=f'{city}-{key}-{date}-{time}', day=date,
                    title=title, venue=venue, time=time, link=link, desc=desc, cat=cat,
                    lo=age, hi=maximum, age=bool(age), img=img, price=price,
                    outside=outdoor or cat==OUT, reservation=booking, reviewed='29 dic 2026',
                    sourceName=source or ('Ayuntamiento de València' if city=='valencia' else 'Ayuntamiento de San Sebastián')))

    regular = [29,30,2,3,4]
    if city == 'madrid':
        add('dino-arte','Experimentárea Dino Arte','Museo Nacional de Ciencias Naturales',
            'https://www.mncn.csic.es/es/visita-el-mncn/actividades/experimentarea-dino-arte',
            [2,3,7,8,9,10],'13:00','Excavación y dibujo de dinosaurios en familia. Dura 50 minutos. La entrada de 30 € incluye el museo para un máximo de cinco personas.',
            ART,'science',8,price=30,source='MNCN · CSIC')
    elif city == 'valencia':
        add('bichito','Bichito sonoro','IVAM Centre Julio González',
            'https://ivam.es/es/actividades/bichito-sonoro-taller-familiar/',
            [29,30,3,*['2027-'+d for d in ('01-31','02-28','03-28','04-25','05-30','06-27','07-25','09-05')]],
            '12:00','Recorred la colección del IVAM jugando con el sonido y explorando la relación entre arte y naturaleza.',
            ART,'art',4,price=None,booking=True,source='IVAM')
        add('aldea','La aldea del sol','CaixaForum València',
            'https://caixaforum.org/es/valencia/p/la-aldea-del-sol-valencia',
            regular,'11:00,17:00','Construid una aldea con telas y palos para celebrar el solsticio romano. Taller abierto de una hora, en franjas de 11 a 14 y de 17 a 20 h.',
            ART,'craft',4,source='CaixaForum València')
        add('peter-pan','Peter Pan · El musical','Teatro Ateneo',
            'https://ateneovalencia.es/event/peter-pan-02-01-12h-el-musical-en-el-teatro-ateneo-748/register',
            [2,3],'12:00,18:00','Musical para todos los públicos. Menores de 12 años, 10 €. Desde los 12 años, 19 €. Elige el pase en la cartelera del Ateneo.',
            SHOW,'music',price=None,source='Teatro Ateneo',rates=(19,12,10,19))
        for key,title,days,minutes in [('fantasia-film','Un mundo de fantasía',[29,2],98),
                                       ('arco','Arco',[30,3],78)]:
            add(key,title,'La Filmoteca · Edificio Rialto',
                'https://ivc.gva.es/es/audiovisuales/ciclo-2091/menuda-filmo-nadal',
                days,'18:00',f'Ciclo Menuda Filmo. Duración de {minutes} minutos. Entrada gratuita para menores de 14 años. Estimación con dos adultos a tarifa general y tarifa joven de 14 a 17 años.',
                SHOW,'show',price=None,source='Institut Valencià de Cultura',rates=(2.5,14,0,1.5))
        for days, start, end in [(regular,'11:30','20:30'),([31],'10:00','14:00'),([1],'16:00','21:00')]:
            add('central','La Central de la Navidad','Parc Central',VAL+'la-central-del-nadal-2026-2027',
                days,start,'Cartas a los Reyes y espectáculos familiares. Hasta las '+end+'.',OUT,'king')
            add('expo','Expojove','Feria València',VAL+'expojove-2026-2027',
                days,'11:00' if days==regular else start,'Juegos y espectáculos en los pabellones 1 a 4. Acceso por Foro Centro. Hasta las '+('20:00' if days==regular else end)+'.',SHOW,'kids',price=None)
        add('fantasia','Un Nadal de Fantasia',"L’ETNO",'https://letno.dival.es/va/actividad/tallers/un-nadal-de-fantasia',
            [30,2,3],'11:30','Taller para inventar cuentos. Recogida de entradas en el vestíbulo del museo.',ART,'craft',5,12,None,True,source='L’ETNO')
        add('benlliure','Entre pinceles y pasiones','Casa Museo Benlliure',MUSEUMS,[2],'11:00,12:15',
            'Visita teatralizada en castellano de una hora. Reservas en el 96 391 91 03.',booking=True)
        add('enigma','El caso del cuadro desaparecido','Casa Museo Benlliure',MUSEUMS,[30],'17:00',
            'Juego de pistas en equipos de 90 minutos. Reservas en el 96 391 91 03.',booking=True)
        add('mar','Redescubrir la Casa dels Bous','Museu de la Mar',MUSEUMS,[2],'17:00,18:00',
            'Visita de una hora. A las 17 h en valenciano y a las 18 h en castellano. Reservas en el 96 208 31 82.',img='sea',booking=True)
        add('blasco','La voluntad de vivir','Casa Museo Blasco Ibáñez',MUSEUMS,[3],'11:00,12:30',
            'Visita teatralizada en castellano de una hora. Reservas en el 96 208 25 86.',img='show',booking=True)
        add('historia','Explora el museo','Museu d’Història de València',MUSEUMS,[3,10],'11:00',
            'Recorrido familiar de 50 minutos en castellano. Reservas en el 96 370 11 05.',booking=True)
        add('dias','La magia de contar los días','Museu d’Història de València',MUSEUMS,[3],'12:00',
            'Taller de creación en valenciano de 45 minutos. Reservas en el 96 370 11 05.',img='craft',age=3,booking=True)
        for day,title,age in [(30,'Ornito-Ruta',8),(31,'Taller de rastros',5),(2,'Mini depredadores',5),
                              (3,'Amanece en la Devesa',8),(4,'Laboratorio vegetal',8),(5,'Los ecosistemas de la Devesa',5)]:
            add('devesa',title,'Casa Forestal del Saler',DEHESA,[day],'08:00' if day==3 else '10:30,12:30',
                'Actividad de naturaleza al aire libre. Consulta el formulario de inscripción municipal.',OUT,'bird' if day in (30,3) else 'trees',age,booking=True)
        for day,place in [(2,'Russafa · Plaza del Baró de Cortes'),(3,'Nou Moles · Plaza Roma')]:
            add('barrio','Magia y cuentos en '+place.split(' ·')[0],place,TOURISM,[day],'11:00',
                'Talleres, magia y cuentacuentos hasta las 14 h. Acceso libre.',SHOW,'kids',outdoor=True)
        for day,place,time,lang in [(2,'Aiora','11:00','castellano con intérprete de LSE'),(2,'Benimàmet','17:00','castellano'),
                                    (3,'Quatre Carreres','11:00','inglés'),(3,'Benimaclet','17:00','valenciano')]:
            add('ruta-'+place,'Ruta teatralizada por '+place,place,TOURISM,[day],time,
                'Ruta familiar en '+lang+'. El punto de encuentro se confirma al inscribirse. Máximo cuatro personas por correo.',OUT,'park',booking=True)
    else:
        enea = 'https://www.cristinaenea.eus/es/noticias/11831-gabonak-zuretzat-actividades-infantiles-durante-estas-navidades'
        for key,title,day,time,age,desc in [
            ('ikusi','Ikusi Makusi',29,'10:30',6,'Yincana de biodiversidad y dibujo científico en un cuaderno de campo.'),
            ('cocina','Cocina agroecológica en familia',30,'11:00',5,'Preparad recetas festivas con productos de temporada.'),
            ('arte-berri','Arte berri on!',4,'11:00',5,'Cread un calendario con hojas, frutos y pigmentos naturales.')]:
            add(key,title,'Cristina Enea',enea,[day],time,desc,ART,'craft',age,
                price=None,booking=True,source='Fundación Cristina Enea')
        for day,ref in [(2,11834),(3,11835)]:
            link = f'https://www.cristinaenea.eus/es/agenda/{ref}-gabonak-zuretzat-adornos-comestibles-taller-infantil-abierto'
            add('ulia','Adornos comestibles para aves','Centro de Interpretación de Ulia',link,
                [day],'11:00','Preparad un banquete para las aves. Taller abierto hasta las 14 h, sin inscripción.',
                ART,'bird',price=None,source='Fundación Cristina Enea')
        add('arcco','Fotomatón de Navidad','Centro Comercial ARCCO',GABONAK,[2],'17:00',
            'Hasta las 19:30. Entrada libre hasta completar aforo.',img='king')
        add('amarra','Amarru · Magia con Tor','Haurtxoko Intxaurrondo',GABONAK,[2],'17:00',
            'De infantil de 5 años a 5.º de primaria. Inscripción hasta el 30 de diciembre a las 16 h. Después consulta posibles vacantes.',SHOW,'show',5,11,None,True)
        add('codigo','Programación con puzles','Haurtxoko Amara',GABONAK,[29,30,2,5],'09:30',
            'De 3.º a 6.º de primaria. Hay que llevar portátil, ratón y cargador. Confirma la inscripción con Kode Eskola.',ART,'science',8,12,None,True)
        add('teqball','Descubre el teqball','Zona deportiva Herrera',GABONAK,[30],'11:00',
            'Demostración para todas las edades hasta las 13 h.', 'Deporte','bike',outdoor=True)
        add('belenes','Belenes y figuras de Navidad','Okendo K.E.',OKENDO,[29,30,2,4,5],'10:00',
            'El sábado solo abre la sala nueva. Consulta los turnos de tarde y el horario reducido del 5 de enero.',img='king')
        for age,maximum,time in [(5,8,'10:15'),(9,12,'11:45')]:
            add('taller-belen','Taller de belenes','Okendo K.E.',OKENDO,[4],time,
                'Inscripción telefónica en el 646 092 945.',ART,'craft',age,maximum,None,True)
        dates = [29,30,31,1,2,3,4,5,6]
        add('noria','Noria de La Concha','Alderdi Eder',CHRISTMAS,[29,30,31,*range(1,22)],'',
            'Vistas de la bahía desde la noria de 32 metros. Comprueba horarios y restricciones de acceso.',OUT,'coast',price=None)
        add('mercado','Mercado de Navidad','Plaza Ramón María Labayen',CHRISTMAS,dates,'',
            'Paseo por las casetas del mercado. Las compras y atracciones se pagan aparte.',OUT,'king')
        add('trineo','Descenso en trineo','Paseo de Francia',CHRISTMAS,dates,'',
            'Zona infantil del mercado navideño. Consulta horarios, tarifas y requisitos antes de acudir.',OUT,'play',price=None)
        add('arbol','El árbol de bolas','Plaza Cervantes',CHRISTMAS,dates,'',
            'Atracción infantil con cabinas en forma de adornos navideños. Comprueba horario y límites de altura.',OUT,'kids',price=None)
    return plans
