import unittest

from poker_anillo.comodin_anillos import ComodinAnillos
from poker_anillo.comodin_descartes import ComodinDescartes
from poker_anillo.comodin_factor import ComodinFactor
from poker_anillo.comodin_figuras import ComodinFiguras
from poker_anillo.comodin_guardian import ComodinGuardian
from poker_anillo.comodin_pocas_cartas import ComodinPocasCartas
from poker_anillo.comodin_ultima_mano import ComodinUltimaMano
from poker_anillo.evaluador_manos import EvaluadorManos

from .ayudas import mano


def pareja(**contexto):
    """Pareja de cincos (base 19, multiplicador 2) con los datos de ronda que se quieran."""
    r = EvaluadorManos.evaluar(mano("5E 5N 9H JB KE"))
    datos = dict(num_cartas=5, anillos=0, manos_restantes=4, descartes_restantes=0, contra_guardian=False)
    datos.update(contexto)
    r.anotar_contexto(**datos)
    return r


class PruebasComodinesNuevos(unittest.TestCase):
    def aplicado(self, comodin, **contexto):
        r = pareja(**contexto)
        comodin.aplicar(r)
        return r

    def test_anillos_ahorrados(self):
        c = ComodinAnillos("a", "d", 1, "tesoro", 5, 6)
        self.assertEqual(self.aplicado(c, anillos=4).multiplicador, 2)
        self.assertEqual(self.aplicado(c, anillos=11).multiplicador, 4)
        self.assertEqual(self.aplicado(c, anillos=500).multiplicador, 8)   # tiene un tope

    def test_ultima_mano(self):
        c = ComodinUltimaMano("a", "d", 1, "cuerno", 10)
        self.assertEqual(self.aplicado(c, manos_restantes=2).multiplicador, 2)
        self.assertEqual(self.aplicado(c, manos_restantes=1).multiplicador, 12)

    def test_guardian(self):
        c = ComodinGuardian("a", "d", 1, "frasco", 6)
        self.assertEqual(self.aplicado(c).multiplicador, 2)
        self.assertEqual(self.aplicado(c, contra_guardian=True).multiplicador, 8)

    def test_pocas_cartas(self):
        c = ComodinPocasCartas("a", "d", 1, "capa", 3, 5)
        self.assertEqual(self.aplicado(c, num_cartas=4).multiplicador, 2)
        self.assertEqual(self.aplicado(c, num_cartas=2).multiplicador, 7)

    def test_descartes_sin_usar(self):
        c = ComodinDescartes("a", "d", 1, "mapa", 15)
        self.assertEqual(self.aplicado(c, descartes_restantes=3).puntos_base, 19 + 45)

    def test_figuras_que_puntuan(self):
        r = EvaluadorManos.evaluar(mano("KE KN 9H"))
        antes = r.puntos_base
        ComodinFiguras("a", "d", 1, "corona", 20).aplicar(r)
        self.assertEqual(r.puntos_base, antes + 40)

    def test_factor(self):
        self.assertEqual(self.aplicado(ComodinFactor("a", "d", 1, "baston", 1.5)).multiplicador, 3)


if __name__ == "__main__":
    unittest.main()
