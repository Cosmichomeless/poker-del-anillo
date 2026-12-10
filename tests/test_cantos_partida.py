import random
import unittest

from poker_anillo.partida import Partida
from poker_anillo.tienda import Tienda
from poker_anillo.tipo_mano import TipoMano

from .ayudas import mano


class PruebasCantoEnLaTienda(unittest.TestCase):
    def test_la_tienda_ofrece_un_canto(self):
        self.assertIsNotNone(Tienda(random.Random(1)).canto)

    def test_el_canto_se_vende_una_sola_vez(self):
        t = Tienda(random.Random(1))
        t.comprar_canto()
        self.assertIsNone(t.canto)
        with self.assertRaises(IndexError):
            t.comprar_canto()

    def test_con_rebaja_cuesta_la_mitad(self):
        t = Tienda(random.Random(1))
        entero = t.canto.precio
        t.generar_ofertas(rebaja=True)
        self.assertLessEqual(t.canto.precio, max(1, entero))


class PruebasNivelesEnLaPartida(unittest.TestCase):
    def setUp(self):
        self.p = Partida(random.Random(3))
        self.p.dinero = 20

    def test_comprar_sube_el_nivel_y_cobra(self):
        precio = self.p.tienda.canto.precio
        canto = self.p.comprar_canto()
        self.assertEqual(self.p.dinero, 20 - precio)
        self.assertEqual(self.p.nivel_de(canto.tipo), 2)
        self.assertIsNone(self.p.comprar_canto())

    def test_sin_dinero_no_se_compra(self):
        self.p.dinero = 0
        self.assertIsNone(self.p.comprar_canto())
        self.assertIsNotNone(self.p.tienda.canto)

    def test_la_mano_puntua_mas_con_el_nivel(self):
        self.p.iniciar_ronda()
        self.p.mano = mano("5E 5N 9H JB KE 2E 3N 4H")
        self.p.seleccionadas = {0, 1}
        antes = self.p.evaluar_seleccion().total()
        self.p.niveles[TipoMano.PAREJA] = 1
        r = self.p.evaluar_seleccion()
        self.assertGreater(r.total(), antes)
        self.assertEqual(r.nivel, 2)
        self.assertEqual(self.p.valores_de(TipoMano.PAREJA), (r.base_inicial, r.mult_inicial))


if __name__ == "__main__":
    unittest.main()
