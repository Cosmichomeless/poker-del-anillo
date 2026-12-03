import random
import unittest

from poker_anillo import config
from poker_anillo.tienda import Tienda


class PruebasTienda(unittest.TestCase):
    def setUp(self):
        self.tienda = Tienda(random.Random(4))

    def test_empieza_con_las_ofertas_de_las_reglas(self):
        self.assertEqual(len(self.tienda.ofertas), config.OFERTAS_TIENDA)

    def test_las_ofertas_son_distintas(self):
        nombres = [c.nombre for c in self.tienda.ofertas]
        self.assertEqual(len(nombres), len(set(nombres)))

    def test_comprar_saca_la_oferta_del_escaparate(self):
        elegido = self.tienda.ofertas[1]
        comprado = self.tienda.comprar(1)
        self.assertIs(comprado, elegido)
        self.assertEqual(len(self.tienda.ofertas), config.OFERTAS_TIENDA - 1)
        self.assertNotIn(elegido, self.tienda.ofertas)

    def test_comprar_una_oferta_que_no_existe(self):
        with self.assertRaises(IndexError):
            self.tienda.comprar(7)
        with self.assertRaises(IndexError):
            self.tienda.comprar(-1)

    def test_reroll_cambia_el_escaparate(self):
        antes = [c.nombre for c in self.tienda.ofertas]
        self.tienda.reroll()
        self.assertEqual(len(self.tienda.ofertas), config.OFERTAS_TIENDA)
        self.assertNotEqual(antes, [c.nombre for c in self.tienda.ofertas])

    def test_reroll_rellena_tras_comprar(self):
        self.tienda.comprar(0)
        self.tienda.reroll()
        self.assertEqual(len(self.tienda.ofertas), config.OFERTAS_TIENDA)

    def test_misma_semilla_mismas_ofertas(self):
        otra = Tienda(random.Random(4))
        self.assertEqual([c.nombre for c in self.tienda.ofertas], [c.nombre for c in otra.ofertas])


if __name__ == "__main__":
    unittest.main()
