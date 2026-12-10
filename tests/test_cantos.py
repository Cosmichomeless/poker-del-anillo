import unittest

from poker_anillo.catalogo_cantos import canto_de, crear_cantos
from poker_anillo.evaluador_manos import EvaluadorManos
from poker_anillo.tipo_mano import TipoMano

from .ayudas import mano


class PruebasCantos(unittest.TestCase):
    def test_hay_un_canto_por_cada_tipo_de_mano(self):
        self.assertEqual({c.tipo for c in crear_cantos()}, set(TipoMano))

    def test_la_descripcion_dice_la_mano(self):
        self.assertIn("Pareja", canto_de(TipoMano.PAREJA).descripcion)

    def test_subir_nivel_suma_puntos_y_multiplicador(self):
        r = EvaluadorManos.evaluar(mano("5E 5N 9H JB KE"))   # base 19, multiplicador 2
        r.subir_nivel(2, 12, 1)
        self.assertEqual(r.nivel, 3)
        self.assertEqual(r.puntos_base, 19 + 24)
        self.assertEqual(r.multiplicador, 4)
        self.assertEqual(r.base_inicial, TipoMano.PAREJA.puntos_base + 24)
        self.assertEqual(r.mult_inicial, 4)


if __name__ == "__main__":
    unittest.main()
