from datetime import date
import unittest
from unittest.mock import patch
import agente_canallita as a
from canallita import combine, validate


class CanallitaTests(unittest.TestCase):
    def setUp(self):
        self.entry={'title':'Cata de vinos de Madrid','event-location':'Mercado',
                    'audience':'PoblaciónGeneral','dtstart':'2027-01-19','dtend':'2027-01-19',
                    'time':'20:00','link':'http://www.madrid.es/plan'}
        self.today=date(2027,1,1)

    def test_calendar(self):
        event,=a.madrid([self.entry],self.today)
        self.assertEqual(len(combine([],[event,event])),1)
        for changes in [{'title':'Cata de vinos infantil'},{'status':'Cancelado'},{'audience':'Niños'},
                        {'time':'25:00'},{'link':'https://www.madrid.es.example.com/x'},
                        {'title':'Cata de vinos <img>'},{'dtstart':'2028-01-19'}]:
            self.assertEqual(list(a.madrid([self.entry|changes],self.today)),[])

    def test_publication_gate(self):
        event,=a.madrid([self.entry],self.today)
        for changes in [{'source':'newtable'},{'source':'tardeo'},{'c':1},{'city':'V'}]:
            with self.assertRaises(ValueError):
                validate(event|changes,True)
        with self.assertRaises(ValueError):
            a.fetch('https://example.com/agenda')

    def test_suggestions_do_not_fetch_websites(self):
        row={'ciudad':{'value':'Q2807'},'nombre':{'value':'Bar de ejemplo'},
             'web':{'value':'https://example.com/'},'local':{'value':'Q999'}}
        with patch.object(a,'fetch',side_effect=AssertionError):
            self.assertEqual(list(a.venues([row,row],[])),[('M','Bar de ejemplo','Q999')])
