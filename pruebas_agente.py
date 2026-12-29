"""Pruebas sin red del proceso diario. Necesitan Beautiful Soup."""
import unittest
from datetime import date
from unittest.mock import patch
from agente import BeautifulSoup, parse


@patch('agente.TODAY',date(2026,12,29))
@patch('agente.LIMIT',date(2027,1,28))
class Agent(unittest.TestCase):
    def read(self,city,html):
        return parse(city,'https://example.org/taller/',BeautifulSoup('<body>'+html+'</body>','html.parser'))

    def test_ivam(self):
        html = '<h1>Taller familiar</h1> Fechas 2027 3 y 9 enero 13 febrero Horario: 17:30h Lugar: IVAM Centre Julio González entre 3 y 6 años'
        plan = self.read('valencia',html)
        self.assertEqual(plan['sessions'],['2027-01-03 17:30','2027-01-09 17:30'])
        self.assertEqual((plan['lo'],plan['hi']),(3,6))
        self.assertIsNone(self.read('valencia',html.replace('17:30h','mañana')))

    def test_mncn(self):
        html = '<h1>Ciencia</h1> Para familias Fecha <li>Domingo, 03 Enero 2027</li> Horario 12:00 Duración: 45 minutos'
        self.assertEqual(self.read('madrid',html)['sessions'],['2027-01-03 12:00'])
        self.assertEqual(self.read('madrid',html+' Actividad cancelada'),'cancel')
        self.assertIsNone(self.read('madrid',html.replace('12:00','12:00 y 17:00')))

    def test_enea(self):
        html = """<div class="info"><span class="fecha">16/01/2027 (10:30-13:30)</span> Excursiones</div>
        <h4>Salida</h4><div class="descripcion">Para familias de 3-6 años</div>
        <div class="adicional"><p>Lugar: Ulia</p> Inscripciones aquí. Fianza de 2 euros</div>"""
        plan = self.read('donostia',html)
        self.assertEqual(plan['sessions'],['2027-01-16 10:30'])
        self.assertTrue(plan['reservation'])
        self.assertIn('Fianza de 2 €',plan['desc'])
        self.assertIsNone(self.read('donostia',html.replace('familias','adultos')))
