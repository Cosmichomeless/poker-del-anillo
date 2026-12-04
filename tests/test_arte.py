import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from poker_anillo.arte import ALTO_CARTA, ALTO_COMODIN, ANCHO_CARTA, ANCHO_COMODIN, Arte
from poker_anillo.carta import Carta
from poker_anillo.catalogo_comodines import crear_catalogo
from poker_anillo.ilustraciones import COMODINES
from poker_anillo.palo import Palo


def setUpModule():
    pygame.init()
    pygame.display.set_mode((100, 100))



class PruebasArte(unittest.TestCase):
    def test_los_cuatro_palos_tienen_emblema_distinto(self):
        imagenes = [pygame.image.tobytes(Arte.sprite_palo(p, 40), "RGBA") for p in Palo]
        self.assertEqual(len(set(imagenes)), 4)

    def test_el_emblema_se_dibuja_al_tamano_pedido(self):
        self.assertEqual(Arte.sprite_palo(Palo.ELFO, 64).get_size(), (64, 64))
        self.assertEqual(Arte.sprite_palo(Palo.ORCO, 20).get_size(), (20, 20))

    def test_todas_las_cartas_tienen_el_tamano_de_carta(self):
        for palo in Palo:
            for rango in range(2, 15):
                self.assertEqual(Arte.sprite_carta(Carta(rango, palo)).get_size(), (ANCHO_CARTA, ALTO_CARTA))

    def test_las_esquinas_de_la_carta_son_redondas(self):
        self.assertEqual(Arte.sprite_carta(Carta(5, Palo.ELFO)).get_at((0, 0)).a, 0)

    def test_la_carta_es_opaca_en_el_centro(self):
        self.assertGreaterEqual(Arte.sprite_carta(Carta(5, Palo.ELFO)).get_at((ANCHO_CARTA // 2, 10)).a, 250)

    def test_cartas_distintas_se_ven_distintas(self):
        a = pygame.image.tobytes(Arte.sprite_carta(Carta(5, Palo.ELFO)), "RGBA")
        self.assertNotEqual(a, pygame.image.tobytes(Arte.sprite_carta(Carta(6, Palo.ELFO)), "RGBA"))
        self.assertNotEqual(a, pygame.image.tobytes(Arte.sprite_carta(Carta(5, Palo.ENANO)), "RGBA"))

    def test_los_sprites_se_guardan_en_cache(self):
        self.assertIs(Arte.sprite_carta(Carta(9, Palo.HOBBIT)), Arte.sprite_carta(Carta(9, Palo.HOBBIT)))
        self.assertIs(Arte.sprite_reverso(), Arte.sprite_reverso())

    def test_el_reverso_tiene_el_tamano_de_carta(self):
        self.assertEqual(Arte.sprite_reverso().get_size(), (ANCHO_CARTA, ALTO_CARTA))

    def test_cada_comodin_del_catalogo_tiene_su_dibujo(self):
        for comodin in crear_catalogo():
            self.assertIn(comodin.sprite, COMODINES, comodin.nombre)
            self.assertEqual(Arte.sprite_comodin(comodin.sprite).get_size(), (ANCHO_COMODIN, ALTO_COMODIN))

    def test_el_comodin_se_puede_dibujar_mas_grande(self):
        grande = Arte.sprite_comodin("anillo", ANCHO_COMODIN * 2)
        self.assertEqual(grande.get_size(), (ANCHO_COMODIN * 2, ALTO_COMODIN * 2))

    def test_los_comodines_son_todos_distintos(self):
        imagenes = {pygame.image.tobytes(Arte.sprite_comodin(n), "RGBA") for n in COMODINES}
        self.assertEqual(len(imagenes), len(COMODINES))

    def test_el_anillo_tiene_el_agujero_transparente(self):
        anillo = Arte.sprite_anillo(120)
        self.assertEqual(anillo.get_at((60, 62)).a, 0)
        self.assertGreater(anillo.get_at((60, 20)).a, 200)



class PruebasComodinConDescripcion(unittest.TestCase):
    def test_el_comodin_grande_lleva_nombre_y_descripcion(self):
        from poker_anillo.arte import alto_comodin
        c = crear_catalogo()[0]
        grande = Arte.sprite_comodin(c.sprite, 200, c.nombre, c.descripcion)
        self.assertEqual(grande.get_size(), (200, alto_comodin(200)))
        pequeno = Arte.sprite_comodin(c.sprite, 200)   # sin textos no se escribe nada
        self.assertNotEqual(pygame.image.tobytes(grande, "RGBA"), pygame.image.tobytes(pequeno, "RGBA"))

    def test_todos_los_comodines_caben_en_la_carta_grande(self):
        for c in crear_catalogo():
            sprite = Arte.sprite_comodin(c.sprite, 200, c.nombre, c.descripcion)
            self.assertEqual(sprite.get_width(), 200)

    def test_cuero_y_papel_tienen_el_tamano_pedido(self):
        from poker_anillo import estilo
        self.assertEqual(estilo.cuero(120, 80).get_size(), (120, 80))
        m = estilo.MARGEN_SOMBRA
        self.assertEqual(estilo.papel(120, 80).get_size(), (120 + 2 * m, 80 + 2 * m))

if __name__ == "__main__":
    unittest.main()