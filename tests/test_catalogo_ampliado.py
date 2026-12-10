import unittest

from poker_anillo.catalogo_comodines import crear_catalogo
from poker_anillo.ilustraciones import COMODINES


class PruebasCatalogoAmpliado(unittest.TestCase):
    def test_hay_veintidos_comodines(self):
        self.assertEqual(len(crear_catalogo()), 22)

    def test_cada_comodin_tiene_su_dibujo_propio(self):
        sprites = [c.sprite for c in crear_catalogo()]
        self.assertEqual(len(sprites), len(set(sprites)))
        for sprite in sprites:
            self.assertIn(sprite, COMODINES)


if __name__ == "__main__":
    unittest.main()
