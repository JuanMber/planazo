import unittest
from editorial import merge


class Editorial(unittest.TestCase):
    def test_merge(self):
        row = dict(city='valencia',slug='taller',title='Taller',venue='Museo',
                   desc='Taller familiar',sourceName='IVAM',link='https://ivam.es/es/taller/',
                   verified='2026-12-29',cat='Museos y talleres',img='art',
                   sessions=['2026-12-29 12:00','2027-01-03 12:00'])
        groups = {'valencia':[dict(id='old',title='Obra',venue='Sala',day='2027-01-03',time='12:00')]}
        data = dict(events=[row],cancelled=[dict(row,id='old',day='2027-01-03')])
        for _ in range(2):
            merge(groups,data,'2027-01-01')
        self.assertEqual(len(groups['valencia']),1)
        self.assertEqual(groups['valencia'][0]['title'],'Taller')
        for change in [dict(link='https://ivam.es.example.com/x'),dict(lo=18),
                       dict(sessions=['2027-01-03 25:00'])]:
            with self.assertRaises(ValueError):
                merge(groups,dict(events=[row|change],cancelled=[]),'2027-01-01')
