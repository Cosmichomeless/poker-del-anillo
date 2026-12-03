import unittest

from poker_anillo.evaluador_manos import EvaluadorManos
from poker_anillo.tipo_mano import TipoMano

from .ayudas import mano


def evaluar(texto):
    return EvaluadorManos.evaluar(mano(texto))


class PruebasTiposDeMano(unittest.TestCase):
    def test_carta_alta(self):
        r = evaluar("2E 5N 9H JB KE")
        self.assertEqual(r.tipo, TipoMano.CARTA_ALTA)
        self.assertEqual([c.rango for c in r.cartas_puntuan], [13])  # solo puntúa la más alta

    def test_pareja(self):
        r = evaluar("5E 5N 9H JB KE")
        self.assertEqual(r.tipo, TipoMano.PAREJA)
        self.assertEqual(len(r.cartas_puntuan), 2)

    def test_doble_pareja(self):
        r = evaluar("5E 5N 9H 9B KE")
        self.assertEqual(r.tipo, TipoMano.DOBLE_PAREJA)
        self.assertEqual(len(r.cartas_puntuan), 4)

    def test_trio(self):
        r = evaluar("7E 7N 7H JB KE")
        self.assertEqual(r.tipo, TipoMano.TRIO)
        self.assertEqual(len(r.cartas_puntuan), 3)

    def test_escalera(self):
        self.assertEqual(evaluar("5E 6N 7H 8B 9E").tipo, TipoMano.ESCALERA)

    def test_escalera_desordenada(self):
        self.assertEqual(evaluar("9E 5N 7H 6B 8E").tipo, TipoMano.ESCALERA)

    def test_escalera_con_as_alto(self):
        self.assertEqual(evaluar("10E JN QH KB AE").tipo, TipoMano.ESCALERA)

    def test_escalera_con_as_bajo(self):
        self.assertEqual(evaluar("AE 2N 3H 4B 5E").tipo, TipoMano.ESCALERA)

    def test_no_hay_escalera_que_de_la_vuelta(self):
        self.assertEqual(evaluar("QE KN AH 2B 3E").tipo, TipoMano.CARTA_ALTA)

    def test_color(self):
        self.assertEqual(evaluar("2E 5E 9E JE KE").tipo, TipoMano.COLOR)

    def test_full(self):
        r = evaluar("4E 4N 4H 9B 9E")
        self.assertEqual(r.tipo, TipoMano.FULL)
        self.assertEqual(len(r.cartas_puntuan), 5)

    def test_poker(self):
        r = evaluar("8E 8N 8H 8B KE")
        self.assertEqual(r.tipo, TipoMano.POKER)
        self.assertEqual(len(r.cartas_puntuan), 4)

    def test_escalera_de_color(self):
        self.assertEqual(evaluar("5H 6H 7H 8H 9H").tipo, TipoMano.ESCALERA_COLOR)


class PruebasConPocasCartas(unittest.TestCase):
    def test_una_carta_es_carta_alta(self):
        self.assertEqual(evaluar("QE").tipo, TipoMano.CARTA_ALTA)

    def test_dos_cartas_iguales_son_pareja(self):
        self.assertEqual(evaluar("3E 3N").tipo, TipoMano.PAREJA)

    def test_poker_con_cuatro_cartas(self):
        self.assertEqual(evaluar("6E 6N 6H 6B").tipo, TipoMano.POKER)

    def test_cuatro_seguidas_no_son_escalera(self):
        self.assertEqual(evaluar("5E 6N 7H 8B").tipo, TipoMano.CARTA_ALTA)

    def test_cuatro_del_mismo_palo_no_son_color(self):
        self.assertEqual(evaluar("2E 5E 9E JE").tipo, TipoMano.CARTA_ALTA)

    def test_numero_de_cartas_incorrecto(self):
        with self.assertRaises(ValueError):
            EvaluadorManos.evaluar([])
        with self.assertRaises(ValueError):
            evaluar("2E 3E 4E 5E 6E 7E")


class PruebasPuntuacion(unittest.TestCase):
    def test_pareja_de_cincos(self):
        r = evaluar("5E 5N 9H JB KE")
        # base de la pareja (9) + 5 + 5, por multiplicador 2
        self.assertEqual(r.puntos_base, 19)
        self.assertEqual(r.multiplicador, 2)
        self.assertEqual(r.total(), 38)

    def test_carta_alta_solo_suma_la_mas_alta(self):
        r = evaluar("2E 5N 9H JB AE")
        self.assertEqual(r.puntos_base, 4 + 11)  # base + As
        self.assertEqual(r.total(), 15)

    def test_las_manos_mejores_dan_mas_puntos(self):
        orden = list(TipoMano)
        bases = [t.puntos_base for t in orden]
        multis = [t.multiplicador for t in orden]
        self.assertEqual(bases, sorted(bases))
        self.assertEqual(multis, sorted(multis))


if __name__ == "__main__":
    unittest.main()
