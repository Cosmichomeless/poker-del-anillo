import random
import unittest

from poker_anillo.baraja import Baraja
from poker_anillo.carta import Carta
from poker_anillo.palo import Palo


class PruebasCarta(unittest.TestCase):
    def test_puntos_de_cada_tipo_de_carta(self):
        self.assertEqual(Carta(2, Palo.ENANO).puntos(), 2)
        self.assertEqual(Carta(10, Palo.ENANO).puntos(), 10)
        self.assertEqual(Carta(11, Palo.ENANO).puntos(), 10)  # J
        self.assertEqual(Carta(13, Palo.ENANO).puntos(), 10)  # K
        self.assertEqual(Carta(14, Palo.ENANO).puntos(), 11)  # As

    def test_etiqueta_y_nombre(self):
        self.assertEqual(Carta(7, Palo.HOBBIT).etiqueta, "7")
        self.assertEqual(Carta(12, Palo.ELFO).etiqueta, "Q")
        self.assertEqual(Carta(14, Palo.ORCO).nombre(), "A de Orcos")

    def test_rango_fuera_de_limites(self):
        with self.assertRaises(ValueError):
            Carta(1, Palo.ENANO)
        with self.assertRaises(ValueError):
            Carta(15, Palo.ENANO)

    def test_dos_cartas_iguales_son_iguales(self):
        self.assertEqual(Carta(5, Palo.ENANO), Carta(5, Palo.ENANO))
        self.assertNotEqual(Carta(5, Palo.ENANO), Carta(5, Palo.HOBBIT))


class PruebasBaraja(unittest.TestCase):
    def setUp(self):
        self.baraja = Baraja(random.Random(1))

    def test_tiene_52_cartas_distintas(self):
        self.assertEqual(len(self.baraja.cartas), 52)
        self.assertEqual(len(set(self.baraja.cartas)), 52)

    def test_robar_quita_cartas_del_mazo(self):
        robadas = self.baraja.robar(8)
        self.assertEqual(len(robadas), 8)
        self.assertEqual(len(self.baraja.cartas), 44)

    def test_con_la_misma_semilla_sale_el_mismo_orden(self):
        otra = Baraja(random.Random(1))
        self.assertEqual(self.baraja.cartas, otra.cartas)

    def test_barajar_cambia_el_orden(self):
        antes = list(self.baraja.cartas)
        self.baraja.barajar()
        self.assertNotEqual(antes, self.baraja.cartas)
        self.assertCountEqual(antes, self.baraja.cartas)

    def test_al_acabarse_el_mazo_reutiliza_los_descartes(self):
        todas = self.baraja.robar(52)
        self.assertEqual(self.baraja.cartas, [])
        self.baraja.descartar(todas[:10])
        nuevas = self.baraja.robar(4)
        self.assertEqual(len(nuevas), 4)
        self.assertEqual(len(self.baraja.cartas), 6)
        self.assertEqual(self.baraja.descartes, [])

    def test_robar_mas_de_las_que_hay_devuelve_las_que_queden(self):
        self.baraja.robar(50)
        self.assertEqual(len(self.baraja.robar(5)), 2)
        self.assertEqual(self.baraja.robar(1), [])

    def test_reiniciar_devuelve_todo(self):
        self.baraja.descartar(self.baraja.robar(20))
        self.baraja.reiniciar()
        self.assertEqual(len(self.baraja.cartas), 52)
        self.assertEqual(self.baraja.descartes, [])


if __name__ == "__main__":
    unittest.main()
