"""Pruebas de las piezas de interfaz: fondo, botón, carta animada, efectos y estilo."""
import os
import random
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from poker_anillo import config, estilo
from poker_anillo.boton import Boton
from poker_anillo.carta import Carta
from poker_anillo.carta_visual import MAZO, CartaVisual
from poker_anillo.fondo import ETAPAS, Fondo
from poker_anillo.palo import Palo
from poker_anillo.particulas import Efectos


def setUpModule():
    pygame.init()
    pygame.display.set_mode((config.ANCHO, config.ALTO))



class PruebasFondoPorPrueba(unittest.TestCase):
    def test_cada_prueba_tiene_su_paisaje(self):
        from poker_anillo.partida import Partida
        p = Partida(random.Random(1))
        paisajes = set()
        for i in range(len(p.pruebas)):
            p.indice_prueba = i
            paisajes.add(p.paisaje())
        self.assertEqual(len(paisajes), 12)   # 4 etapas x 3 pruebas, todas distintas

    def test_el_fondo_cambia_de_paisaje_con_la_variante(self):
        fondo = Fondo(0, 0)
        fondo.cambiar_etapa(0, 2)
        self.assertEqual(fondo.actual, (0, 2))
        fondo.actualizar(2.0)
        fondo.dibujar(pygame.Surface((1280, 720)))


class PruebasFondo(unittest.TestCase):
    def setUp(self):
        self.lienzo = pygame.Surface((config.ANCHO, config.ALTO))

    def test_hay_un_paisaje_por_etapa(self):
        self.assertEqual(len(ETAPAS), len(config.ETAPAS))

    def test_se_dibuja_cada_paisaje_y_son_distintos(self):
        imagenes = []
        for etapa in range(len(ETAPAS)):
            fondo = Fondo(etapa)
            fondo.actualizar(0.1)
            fondo.dibujar(self.lienzo)
            imagenes.append(pygame.image.tobytes(self.lienzo, "RGB"))
        self.assertEqual(len(set(imagenes)), len(ETAPAS))

    def test_el_paisaje_se_mueve_con_el_tiempo(self):
        fondo = Fondo(0)
        fondo.dibujar(self.lienzo)
        antes = pygame.image.tobytes(self.lienzo, "RGB")
        fondo.actualizar(3.0)
        fondo.dibujar(self.lienzo)
        self.assertNotEqual(antes, pygame.image.tobytes(self.lienzo, "RGB"))

    def test_cambiar_de_etapa_hace_un_fundido(self):
        fondo = Fondo(0)
        fondo.cambiar_etapa(2)
        self.assertLess(fondo._mezcla, 1)
        fondo.actualizar(0.3)
        fondo.dibujar(self.lienzo)   # a medias del fundido
        fondo.actualizar(1.0)
        self.assertEqual(fondo._mezcla, 1.0)
        fondo.dibujar(self.lienzo)

    def test_cambiar_a_la_misma_etapa_no_hace_nada(self):
        fondo = Fondo(1)
        fondo.cambiar_etapa(1)
        self.assertEqual(fondo._mezcla, 1.0)

    def test_las_capas_se_repiten_sin_costuras(self):
        from poker_anillo.fondo import PASO, _relieve
        for i in range(3):
            ys = _relieve(0, i)
            # un ancho de pantalla más a la derecha, el relieve vale lo mismo
            self.assertAlmostEqual(ys[0], ys[config.ANCHO // PASO], places=6)
            self.assertAlmostEqual(ys[17], ys[17 + config.ANCHO // PASO], places=6)


class PruebasBoton(unittest.TestCase):
    def setUp(self):
        self.lienzo = pygame.Surface((400, 200))
        self.boton = Boton((50, 50, 120, 40), "HOLA", "verde")

    def test_contiene_el_punto(self):
        self.assertTrue(self.boton.contiene((60, 60)))
        self.assertFalse(self.boton.contiene((10, 10)))

    def test_deshabilitado_no_responde(self):
        self.boton.habilitado = False
        self.assertFalse(self.boton.contiene((60, 60)))

    def test_se_dibuja_con_y_sin_raton_y_apagado(self):
        for habilitado in (True, False):
            self.boton.habilitado = habilitado
            self.lienzo.fill((0, 0, 0))
            self.boton.dibujar(self.lienzo, (60, 60))
            self.assertNotEqual(self.lienzo.get_at((110, 70))[:3], (0, 0, 0))
            self.boton.dibujar(self.lienzo)

    def test_se_eleva_con_el_raton_encima(self):
        for _ in range(20):
            self.boton.dibujar(self.lienzo, (60, 60))
            pygame.time.wait(5)
        self.assertGreater(self.boton._elevacion.valor, 0.5)

    def test_pulsar_hunde_el_boton_un_instante(self):
        self.boton.pulsar()
        self.assertEqual(self.boton._pulsacion.valor, 1.0)

    def test_el_color_puede_ser_cualquiera_de_la_paleta(self):
        for color in ("oro", "verde", "rojo", "violeta"):
            Boton((0, 0, 100, 40), "X", color).dibujar(self.lienzo)


class PruebasCartaVisual(unittest.TestCase):
    def setUp(self):
        self.cv = CartaVisual(Carta(9, Palo.HOBBIT), 400, 570)
        self.lienzo = pygame.Surface((config.ANCHO, config.ALTO))

    def avanzar(self, segundos):
        for _ in range(round(segundos * 60)):
            self.cv.update(1 / 60)

    def test_empieza_en_su_sitio(self):
        self.assertTrue(self.cv.zona.collidepoint(400, 570))
        self.assertTrue(self.cv.contiene((400, 570)))
        self.assertFalse(self.cv.contiene((10, 10)))

    def test_al_seleccionarla_sube(self):
        y = self.cv.rect.centery
        self.cv.seleccionada = True
        self.avanzar(1)
        self.assertLess(self.cv.rect.centery, y - 25)
        self.cv.seleccionada = False
        self.avanzar(1)
        self.assertAlmostEqual(self.cv.rect.centery, y, delta=6)   # en reposo la carta respira unos píxeles

    def test_alternar_seleccion(self):
        self.cv.alternar_seleccion()
        self.assertTrue(self.cv.seleccionada)
        self.cv.alternar_seleccion()
        self.assertFalse(self.cv.seleccionada)

    def test_el_raton_encima_la_levanta_un_poco(self):
        y = self.cv.rect.centery
        self.cv.encima = True
        self.avanzar(1)
        self.assertLess(self.cv.rect.centery, y - 6)

    def test_colocar_la_desliza_a_otro_sitio(self):
        self.cv.colocar(700)
        self.avanzar(1.5)
        self.assertAlmostEqual(self.cv.rect.centerx, 700, delta=3)

    def test_entrada_sale_del_mazo_y_espera_su_turno(self):
        nueva = CartaVisual(Carta(9, Palo.ELFO), 400, 570, entrada=True, retraso=0.3)
        self.assertEqual(nueva.rect.center, MAZO)
        self.assertFalse(nueva.contiene((400, 570)))     # todavía no se puede tocar
        nueva.dibujar(self.lienzo)                      # y no se dibuja
        for _ in range(120):
            nueva.update(1 / 60)
        self.assertAlmostEqual(nueva.rect.centerx, 400, delta=3)
        self.assertTrue(nueva.contiene((400, 570)))

    def test_volar_y_morir(self):
        self.cv.volar_a((900, 300), 12.0, 0.5)
        self.cv.morir_en(0.5)
        self.avanzar(0.3)
        self.assertFalse(self.cv.muerta)
        self.avanzar(0.5)
        self.assertTrue(self.cv.muerta)
        self.assertGreater(self.cv.rect.centerx, 500)

    def test_latir_agranda_un_momento(self):
        ancho = self.cv.rect.width
        self.cv.latir()
        self.avanzar(0.02)
        self.assertGreater(self.cv.rect.width, ancho)
        self.avanzar(1)
        self.assertAlmostEqual(self.cv.rect.width, ancho, delta=2)

    def test_las_tareas_agendadas_se_ejecutan(self):
        hecho = []
        self.cv.agendar(0.2, lambda: hecho.append(1))
        self.avanzar(0.1)
        self.assertEqual(hecho, [])
        self.avanzar(0.2)
        self.assertEqual(hecho, [1])

    def test_funciona_con_un_grupo_de_sprites(self):
        grupo = pygame.sprite.Group(self.cv)
        grupo.update(1 / 60)
        grupo.draw(self.lienzo)
        self.cv.dibujar(self.lienzo)


class PruebasEfectos(unittest.TestCase):
    def setUp(self):
        self.efectos = Efectos(semilla=1)
        self.lienzo = pygame.Surface((config.ANCHO, config.ALTO))

    def test_las_chispas_nacen_y_se_apagan(self):
        self.efectos.chispas((300, 300), 10)
        self.assertEqual(len(self.efectos.particulas), 10)
        self.efectos.dibujar(self.lienzo)
        for _ in range(120):
            self.efectos.actualizar(1 / 60)
        self.assertEqual(self.efectos.particulas, [])

    def test_el_texto_flotante_sube_y_desaparece(self):
        self.efectos.texto("+38", (300, 300))
        self.efectos.actualizar(0.5)
        self.efectos.dibujar(self.lienzo)
        self.assertEqual(len(self.efectos.textos), 1)
        self.efectos.actualizar(2.0)
        self.assertEqual(self.efectos.textos, [])

    def test_confeti_y_ceniza_se_dibujan(self):
        self.efectos.confeti(20)
        self.efectos.ceniza(20)
        self.efectos.actualizar(0.5)
        self.efectos.dibujar(self.lienzo)
        self.assertEqual(len(self.efectos.particulas), 40)

    def test_limpiar(self):
        self.efectos.chispas((1, 1), 5)
        self.efectos.texto("x", (1, 1))
        self.efectos.limpiar()
        self.assertEqual((self.efectos.particulas, self.efectos.textos), ([], []))


class PruebasEstilo(unittest.TestCase):
    def test_envolver_parte_el_texto_sin_pasarse_de_ancho(self):
        lineas = estilo.envolver("+1 de multiplicador por cada Elfos que puntúe en la mano jugada", 20, 200)
        self.assertGreater(len(lineas), 1)
        for linea in lineas:
            self.assertLessEqual(estilo.ancho_texto(linea, 20), 200)
        self.assertEqual(" ".join(lineas), "+1 de multiplicador por cada Elfos que puntúe en la mano jugada")

    def test_una_palabra_mas_larga_que_el_ancho_no_se_pierde(self):
        self.assertEqual(estilo.envolver("Extraordinariamente", 20, 30), ["Extraordinariamente"])

    def test_el_texto_con_tildes_se_dibuja(self):
        s = pygame.Surface((400, 60), pygame.SRCALPHA)
        rect = estilo.texto(s, "¡Ñandú Lórien, Travesía!", (200, 30), 26, estilo.TINTA, ancla="centro")
        self.assertGreater(rect.width, 100)
        self.assertEqual(rect.center, (200, 30))

    def test_anclas(self):
        s = pygame.Surface((400, 60))
        izq = estilo.texto(s, "hola", (100, 30), 20, ancla="izq")
        der = estilo.texto(s, "hola", (100, 30), 20, ancla="der")
        self.assertEqual(izq.left, 100)
        self.assertEqual(der.right, 100)

    def test_el_papel_ocupa_el_rectangulo_pedido(self):
        s = pygame.Surface((300, 200))
        s.fill((0, 0, 255))
        estilo.dibujar_papel(s, (50, 40, 200, 100))
        self.assertNotEqual(s.get_at((150, 90))[:3], (0, 0, 255))   # dentro, papel
        self.assertEqual(s.get_at((10, 10))[:3], (0, 0, 255))       # fuera, intacto


if __name__ == "__main__":
    unittest.main()
