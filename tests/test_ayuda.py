import unittest

import pygame

from poker_anillo.ayuda import EJEMPLOS, MANOS, REGLAS, Ayuda, ejemplo
from poker_anillo.evaluador_manos import EvaluadorManos
from poker_anillo.tipo_mano import TipoMano

from .test_juego import BaseJuego


class PruebasEjemplos(unittest.TestCase):
    def test_hay_un_ejemplo_de_cada_mano(self):
        self.assertEqual({tipo for tipo, _ in EJEMPLOS}, set(TipoMano))

    def test_cada_ejemplo_es_de_su_tipo(self):
        for tipo, _ in EJEMPLOS:
            cartas = [carta for carta, _ in ejemplo(tipo)]
            self.assertEqual(EvaluadorManos.evaluar(cartas).tipo, tipo)


class PruebasVentanaDeAyuda(BaseJuego):
    def setUp(self):
        super().setUp()
        self.ayuda = Ayuda(self.juego)

    def pulsar(self, tecla):
        self.ayuda.gestionar_evento(pygame.event.Event(pygame.KEYDOWN, key=tecla))

    def test_se_abre_y_se_cierra(self):
        self.assertFalse(self.ayuda.visible)
        self.ayuda.abrir()
        self.assertTrue(self.ayuda.visible)
        self.pulsar(pygame.K_ESCAPE)
        self.assertFalse(self.ayuda.visible)

    def test_cambia_de_pestana(self):
        self.ayuda.abrir()
        self.assertEqual(self.ayuda.pestana, REGLAS)
        self.pulsar(pygame.K_RIGHT)
        self.assertEqual(self.ayuda.pestana, MANOS)

    def test_en_el_menu_la_tabla_no_arrastra_los_niveles_del_viaje_anterior(self):
        self.juego.partida.niveles[TipoMano.PAREJA] = 2
        self.assertEqual(self.ayuda.valores(TipoMano.PAREJA)[0], 1)
        self.empezar()
        self.juego.partida.niveles[TipoMano.PAREJA] = 2
        self.assertEqual(self.ayuda.valores(TipoMano.PAREJA)[0], 3)

    def test_dibuja_las_dos_pestanas(self):
        lienzo = pygame.Surface((1280, 720))
        for pestana in (REGLAS, MANOS):
            self.ayuda.abrir(pestana)
            self.ayuda.actualizar(1.0)
            self.ayuda.dibujar(lienzo)


if __name__ == "__main__":
    unittest.main()
