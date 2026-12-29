"""Protege los identificadores de los favoritos en cada despliegue de Pages."""
import json
import unittest
from canallita import AUTO, CATALOG, combine


class CatalogoCanallita(unittest.TestCase):
    def test_existing_favorites(self):
        original={'M':'Salmon Guru|Los 33|Bar Trafalgar|Lula Club|1862 Dry Bar|Fismuler|Hermanos Vinagre|Marabú|Ultramarinos Quintín|Angelita|Osaka Madrid|Taka Madrid|Atelier L\'Entrecôte|Mecha|Gruppomimo|Zuara Teburu',
                  'V':'Citrus Cocktail Bar|Lamonarracha|Casa Montaña|Oven Club|Café Madrid|La Salita|Central Bar|Akuarela Playa|Conclave',
                  'S':'Sybaris|Milla Lore 124|Ganbara|GU|Arraun|Amelia|Antonio Bar|Bataplan|Lotu'}
        rows=combine(json.loads(CATALOG.read_text()),json.loads(AUTO.read_text()))
        for city,names in original.items():
            venues={p['name'] for p in rows if p['city']==city and p['c']!=5}
            self.assertFalse(set(names.split('|'))-venues)
