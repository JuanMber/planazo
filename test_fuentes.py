import unittest
from ciudades import ivc, donostia
from ampliacion import programme


class Sources(unittest.TestCase):
    def test_ivc(self):
        row = dict(titulo_evento='Teatre familiar', tipo_evento='Teatre', municipio='València',
                   fecha_inicio='02/01/2027', fecha_fin='02/01/2027', hora=', S - 17.30 h',
                   lugar_evento='Teatre Principal', web='https://ivc.gva.es/val/obra',
                   latitud='39.47', longitud='-0.37', precio='Gratuït')

        def parse(**changes):
            return list(ivc({'data': [{k:v} for k,v in (row | changes).items()]}))

        plan, = parse()
        self.assertEqual((plan['time'],plan['price'],plan['lat']),('17:30',0,39.47))
        for change in [dict(municipio='Alacant'),dict(hora='17 h y 19 h'),
                       dict(titulo_evento='Teatre familiar cancel·lat'),dict(titulo_evento='Drama'),
                       dict(fecha_fin='04/01/2027'), dict(web='https://example.org/')]:
            self.assertFalse(parse(**change))

    def test_kulturklik(self):
        entry = dict(eventTownName='Donostia / San Sebastián', documentName='Obra',
                     friendlyUrl='https://www.kulturklik.euskadi.eus/evento/2027/01/02/obra/es/',
                     physicalUrl='https://www.kulturklik.euskadi.eus/contenidos/evento/123/es_def/',
                     eventStartDate='02/01/2027',eventEndDate='02/01/2027',eventType='Teatro',
                     placename='Teatro',eventTimeTable='18:00',eventPrice='',eventLanguages='',
                     latwgs84='',lonwgs84='')
        def parse(text):
            return list(donostia([entry],{'123': text}))
        self.assertFalse(parse('Una compañía familiar'))
        self.assertFalse(parse('Para toda la familia. Bertan behera'))
        self.assertEqual(parse('Público infantil. Edad: + 6 años')[0]['lo'],6)

    def test_expiry(self):
        for city in ('madrid','valencia','donostia'):
            self.assertFalse(programme(city,'2027-10-01'))
