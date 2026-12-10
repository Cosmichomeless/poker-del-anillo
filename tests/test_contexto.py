import random
import unittest

from poker_anillo.partida import Partida

from .ayudas import mano


class PruebasContextoDeLaMano(unittest.TestCase):
    def setUp(self):
        self.p = Partida(random.Random(2))
        self.p.iniciar_ronda()
        self.p.mano = mano("5E 5N 9H JB KE 2E 3N 4H")
        self.p.dinero = 17

    def test_el_resultado_sabe_como_esta_la_ronda(self):
        self.p.seleccionadas = {0, 1, 2}
        r = self.p.evaluar_seleccion()
        self.assertEqual(r.num_cartas, 3)
        self.assertEqual(r.anillos, 17)
        self.assertEqual(r.manos_restantes, self.p.ronda.manos_restantes)
        self.assertEqual(r.descartes_restantes, self.p.ronda.descartes_restantes)

    def test_en_la_senda_no_hay_guardian(self):
        self.p.seleccionadas = {0}
        self.assertFalse(self.p.evaluar_seleccion().contra_guardian)

    def test_contra_un_guardian(self):
        self.p.indice_prueba = 2
        self.p.iniciar_ronda()
        self.p.seleccionadas = {0}
        self.assertTrue(self.p.evaluar_seleccion().contra_guardian)


if __name__ == "__main__":
    unittest.main()
