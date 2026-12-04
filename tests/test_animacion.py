import unittest

from poker_anillo import animacion
from poker_anillo.animacion import Contador, Seguidor


class PruebasFunciones(unittest.TestCase):
    def test_todas_empiezan_en_cero_y_acaban_en_uno(self):
        for f in (animacion.lineal, animacion.suave, animacion.salida, animacion.rebote, animacion.elastico):
            self.assertAlmostEqual(f(0), 0, places=6, msg=f.__name__)
            self.assertAlmostEqual(f(1), 1, places=6, msg=f.__name__)

    def test_fuera_de_rango_se_limita(self):
        self.assertEqual(animacion.suave(-3), 0)
        self.assertEqual(animacion.suave(7), 1)

    def test_el_rebote_se_pasa_del_destino_y_vuelve(self):
        self.assertGreater(max(animacion.rebote(i / 100) for i in range(101)), 1.0)

    def test_interpolar(self):
        self.assertEqual(animacion.interpolar(10, 20, 0.5), 15)


class PruebasSeguidor(unittest.TestCase):
    def test_se_acerca_al_objetivo_sin_pasarse(self):
        s = Seguidor(0, 10)
        s.objetivo = 100
        anterior = 0
        for _ in range(120):
            v = s.actualizar(1 / 60)
            self.assertGreaterEqual(v, anterior)
            self.assertLessEqual(v, 100)
            anterior = v
        self.assertAlmostEqual(s.valor, 100, delta=0.5)

    def test_es_estable_con_un_dt_enorme(self):
        s = Seguidor(0, 30)
        s.objetivo = 50
        s.actualizar(10)
        self.assertLessEqual(s.valor, 50)

    def test_saltar_a_coloca_sin_animar(self):
        s = Seguidor(0)
        s.saltar_a(9)
        self.assertEqual((s.valor, s.objetivo), (9, 9))


class PruebasContador(unittest.TestCase):
    def test_cuenta_hasta_la_meta(self):
        c = Contador(0, 0.5)
        c.ir_a(100)
        self.assertTrue(c.activo)
        valores = []
        for _ in range(40):
            c.actualizar(1 / 60)
            valores.append(c.entero)
        self.assertEqual(valores, sorted(valores))
        self.assertEqual(c.entero, 100)
        self.assertFalse(c.activo)

    def test_puede_bajar(self):
        c = Contador(50, 0.2)
        c.ir_a(10)
        for _ in range(30):
            c.actualizar(1 / 60)
        self.assertEqual(c.entero, 10)

    def test_saltar_a_no_cuenta(self):
        c = Contador(0)
        c.saltar_a(77)
        self.assertEqual(c.entero, 77)
        self.assertFalse(c.activo)


if __name__ == "__main__":
    unittest.main()
