import unittest

import pygame

from poker_anillo.ayuda import MANOS, REGLAS
from poker_anillo.estado_juego import EstadoJuego

from .test_juego import BaseJuego, clic, paso


def evento_tecla(codigo):
    return pygame.event.Event(pygame.KEYDOWN, key=codigo)


class PruebasAyudaEnElJuego(BaseJuego):
    def test_se_abre_desde_el_menu(self):
        paso(self.juego, 90)
        menu = self.juego.pantallas[EstadoJuego.MENU]
        clic(self.juego, menu.boton_ayuda.rect.center)
        self.assertTrue(self.juego.ayuda.visible)
        self.assertEqual(self.juego.ayuda.pestana, REGLAS)

    def test_la_h_abre_y_escape_cierra_sin_salir_del_juego(self):
        self.juego.gestionar(evento_tecla(pygame.K_h))
        self.assertTrue(self.juego.ayuda.visible)
        paso(self.juego, 30)
        self.juego.gestionar(evento_tecla(pygame.K_ESCAPE))
        self.assertFalse(self.juego.ayuda.visible)
        self.assertTrue(self.juego.ejecutando)

    def test_el_boton_de_la_ronda_ensena_la_tabla_y_pausa_el_juego(self):
        self.empezar()
        clic(self.juego, self.ronda.boton_manos.rect.center)
        self.assertEqual(self.juego.ayuda.pestana, MANOS)
        antes = self.ronda.tiempo
        paso(self.juego, 30)
        self.assertEqual(self.ronda.tiempo, antes)


if __name__ == "__main__":
    unittest.main()
