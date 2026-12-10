import unittest

import pygame

from poker_anillo.pantalla_tienda import RECT_CANTO

from .test_juego import BaseJuego, clic, paso, tecla


class PruebasCantoEnPantalla(BaseJuego):
    def setUp(self):
        super().setUp()
        self.empezar()
        self.ganar_ronda()
        paso(self.juego, 90)
        self.p.dinero = 30

    def test_comprar_el_canto_con_un_clic(self):
        tipo = self.p.tienda.canto.tipo
        clic(self.juego, RECT_CANTO.center)
        self.assertEqual(self.p.nivel_de(tipo), 2)
        self.assertIsNone(self.p.tienda.canto)
        paso(self.juego, 30)   # se dibuja el hueco del canto ya aprendido

    def test_comprar_el_canto_con_la_tecla_4(self):
        tecla(self.juego, pygame.K_4)
        self.assertIsNone(self.p.tienda.canto)

    def test_sin_anillos_no_se_compra(self):
        self.p.dinero = 0
        self.assertFalse(self.tienda.comprar_canto())
        self.assertIsNotNone(self.p.tienda.canto)


if __name__ == "__main__":
    unittest.main()
