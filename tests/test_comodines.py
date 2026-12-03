import unittest

from poker_anillo.catalogo_comodines import crear_catalogo
from poker_anillo.comodin import Comodin
from poker_anillo.comodin_multiplicador import ComodinMultiplicador
from poker_anillo.comodin_palo import ComodinPalo
from poker_anillo.comodin_puntos import ComodinPuntos
from poker_anillo.comodin_tipo_mano import ComodinTipoMano
from poker_anillo.evaluador_manos import EvaluadorManos
from poker_anillo.palo import Palo
from poker_anillo.tipo_mano import TipoMano

from .ayudas import mano


def evaluar(texto):
    return EvaluadorManos.evaluar(mano(texto))


class PruebasComodines(unittest.TestCase):
    def test_comodin_base_es_abstracto(self):
        with self.assertRaises(TypeError):
            Comodin("x", "x", 1, "x")

    def test_puntos_extra(self):
        r = evaluar("5E 5N 9H JB KE")  # pareja: base 19, multiplicador 2
        ComodinPuntos("Lembas", "", 3, "lembas", 30).aplicar(r)
        self.assertEqual(r.puntos_base, 49)
        self.assertEqual(r.total(), 98)

    def test_multiplicador_extra(self):
        r = evaluar("5E 5N 9H JB KE")
        ComodinMultiplicador("Dardo", "", 4, "dardo", 4).aplicar(r)
        self.assertEqual(r.multiplicador, 6)
        self.assertEqual(r.total(), 19 * 6)

    def test_palo_cuenta_solo_las_cartas_que_puntuan(self):
        # la pareja es de 5E y 5N; la K de elfos no puntúa
        r = evaluar("5E 5N 9H JB KE")
        ComodinPalo("Hoja de Lórien", "", 4, "hoja_lorien", Palo.ELFO, 1).aplicar(r)
        self.assertEqual(r.multiplicador, 3)

    def test_palo_en_un_color_cuenta_las_cinco(self):
        r = evaluar("2E 5E 9E JE KE")
        ComodinPalo("Hoja de Lórien", "", 4, "hoja_lorien", Palo.ELFO, 1).aplicar(r)
        self.assertEqual(r.multiplicador, 4 + 5)

    def test_palo_distinto_no_hace_nada(self):
        r = evaluar("2E 5E 9E JE KE")
        ComodinPalo("Hacha de Gimli", "", 4, "hacha", Palo.ENANO, 1).aplicar(r)
        self.assertEqual(r.multiplicador, 4)

    def test_tipo_de_mano_coincide(self):
        r = evaluar("5E 5N 9H JB KE")
        ComodinTipoMano("Frodo y Sam", "", 4, "frodo_sam", TipoMano.PAREJA, 3).aplicar(r)
        self.assertEqual(r.multiplicador, 5)

    def test_tipo_de_mano_no_coincide(self):
        r = evaluar("5E 5N 5H JB KE")  # trío
        ComodinTipoMano("Frodo y Sam", "", 4, "frodo_sam", TipoMano.PAREJA, 3).aplicar(r)
        self.assertEqual(r.multiplicador, 3)

    def test_varios_comodines_se_acumulan(self):
        r = evaluar("5E 5N 9H JB KE")
        ComodinPuntos("Lembas", "", 3, "lembas", 30).aplicar(r)
        ComodinMultiplicador("Dardo", "", 4, "dardo", 2).aplicar(r)
        self.assertEqual(r.total(), 49 * 4)


class PruebasCatalogo(unittest.TestCase):
    def test_los_nombres_no_se_repiten(self):
        nombres = [c.nombre for c in crear_catalogo()]
        self.assertEqual(len(nombres), len(set(nombres)))

    def test_todos_tienen_precio_y_descripcion(self):
        for c in crear_catalogo():
            self.assertGreater(c.precio, 0, c.nombre)
            self.assertTrue(c.descripcion, c.nombre)
            self.assertTrue(c.sprite, c.nombre)

    def test_ningun_comodin_baja_la_puntuacion(self):
        for c in crear_catalogo():
            r = evaluar("5E 5N 9H JB KE")
            antes = r.total()
            c.aplicar(r)
            self.assertGreaterEqual(r.total(), antes, c.nombre)

    def test_cada_llamada_da_ejemplares_nuevos(self):
        self.assertIsNot(crear_catalogo()[0], crear_catalogo()[0])


if __name__ == "__main__":
    unittest.main()
