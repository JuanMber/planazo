import unittest
from unittest.mock import patch
from datetime import date
import agente_canallita as a
from canallita import combine,valid

class Tests(unittest.TestCase):
    def test_calendar(self):
        raw="""BEGIN:VEVENT
DTSTART;TZID=Europe/Madrid:20270112T190000
SUMMARY:Cata de vino
LOCATION:Madrid
URL:https://vinoycompania.com/eventos/cata/
END:VEVENT"""
        plan,=a.madrid(raw)
        self.assertEqual(plan['date'],'2027-01-12T19:00')
        self.assertEqual(len(combine([plan],[plan])),1)
        self.assertFalse(list(a.madrid(raw.replace('SUMMARY','STATUS:CANCELLED\nSUMMARY'))))
        for bad in [dict(link='https://vinoycompania.com.ejemplo.org/eventos/cata/'),dict(name='<img>')]:
            with self.assertRaises(ValueError):
                valid(plan|bad)

    @patch('agente_canallita.TODAY',date(2026,12,29))
    def test_saturday(self):
        html='<li>sábado, 9 ene · 17:00 SABADO 9 TARDEO</li>'
        p,=a.playa(html)
        self.assertEqual(p['date'],'2027-01-09T17:00')
        self.assertFalse(list(a.playa(html.replace('SABADO 9','SABADO 2'))))

    def test_opening(self):
        self.assertFalse(list(a.openings('M','<a href="/restaurantes/x">Próximamente</a>')))
