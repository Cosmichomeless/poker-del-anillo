import unittest

from poker_anillo import config
from poker_anillo.ronda import Ronda


class PruebasRonda(unittest.TestCase):
    def test_empieza_con_las_manos_y_descartes_de_las_reglas(self):
        r = Ronda(100)
        self.assertEqual(r.puntos, 0)
        self.assertEqual(r.manos_restantes, config.MANOS_POR_RONDA)
        self.assertEqual(r.descartes_restantes, config.DESCARTES_POR_RONDA)

    def test_registrar_mano_suma_puntos_y_gasta_una_mano(self):
        r = Ronda(100, manos=4)
        r.registrar_mano(30)
        self.assertEqual(r.puntos, 30)
        self.assertEqual(r.manos_restantes, 3)

    def test_se_supera_al_llegar_al_objetivo(self):
        r = Ronda(100)
        r.registrar_mano(99)
        self.assertFalse(r.superada())
        r.registrar_mano(1)
        self.assertTrue(r.superada())

    def test_sin_manos(self):
        r = Ronda(100, manos=2)
        r.registrar_mano(10)
        self.assertFalse(r.sin_manos())
        r.registrar_mano(10)
        self.assertTrue(r.sin_manos())

    def test_no_se_puede_jugar_sin_manos(self):
        r = Ronda(100, manos=1)
        r.registrar_mano(10)
        with self.assertRaises(ValueError):
            r.registrar_mano(10)

    def test_gastar_descartes_hasta_que_no_queden(self):
        r = Ronda(100, descartes=2)
        self.assertTrue(r.gastar_descarte())
        self.assertTrue(r.gastar_descarte())
        self.assertFalse(r.gastar_descarte())
        self.assertEqual(r.descartes_restantes, 0)

    def test_los_objetivos_son_crecientes(self):
        self.assertEqual(list(config.OBJETIVOS), sorted(config.OBJETIVOS))
        self.assertEqual(config.RONDAS_PARA_GANAR, len(config.OBJETIVOS))


if __name__ == "__main__":
    unittest.main()
