"""Efectos pasajeros: chispas, confeti, ceniza y textos que suben y se desvanecen."""
import math
import random
from functools import lru_cache

import pygame

from . import estilo
from .animacion import salida


@lru_cache(maxsize=64)
def _punto(radio, color):
    """Puntito con un halo suave, que se reutiliza para todas las partículas del mismo tipo."""
    s = pygame.Surface((radio * 6, radio * 6), pygame.SRCALPHA)
    c = (radio * 3, radio * 3)
    pygame.draw.circle(s, (*color, 50), c, radio * 3)
    pygame.draw.circle(s, (*color, 255), c, radio)
    return s


@lru_cache(maxsize=32)
def _tira(ancho, alto, color):
    """Trocito rectangular de confeti."""
    s = pygame.Surface((ancho, alto), pygame.SRCALPHA)
    s.fill((*color, 255))
    return s


class Efectos:
    """Todas las partículas y textos flotantes de una pantalla."""

    def __init__(self, semilla=None):
        self._azar = random.Random(semilla)
        self.particulas = []   # [x, y, vx, vy, vida, vida_total, radio, color, gravedad, tipo, angulo, giro]
        self.textos = []       # [x, y, texto, color, tam, vida, vida_total, subida]
        self.ondas = []        # [x, y, vida, vida_total, color, radio_final, grosor]

    # ------------------------------------------------------------ crear
    def chispas(self, pos, cantidad=14, colores=(estilo.ORO_CLARO, estilo.BLANCO), velocidad=260, vida=0.8,
                radio=3, gravedad=320):
        for _ in range(cantidad):
            a = self._azar.uniform(0, math.tau)
            v = self._azar.uniform(0.3, 1.0) * velocidad
            self.particulas.append([pos[0], pos[1], math.cos(a) * v, math.sin(a) * v - velocidad * 0.3,
                                    self._azar.uniform(0.5, 1.0) * vida, vida, radio,
                                    self._azar.choice(colores), gravedad, "punto", 0, 0])

    def confeti(self, cantidad=60, ancho=1280):
        colores = (estilo.ORO_CLARO, estilo.LACRE_CLARO, estilo.AZUL_CLARO, estilo.VERDE_CLARO, estilo.BLANCO)
        for _ in range(cantidad):
            vida = self._azar.uniform(3.0, 5.0)
            self.particulas.append([self._azar.uniform(0, ancho), self._azar.uniform(-120, -10),
                                    self._azar.uniform(-40, 40), self._azar.uniform(60, 180), vida, vida,
                                    self._azar.choice((5, 6, 7)), self._azar.choice(colores), 20, "tira",
                                    self._azar.uniform(0, 360), self._azar.uniform(-240, 240)])

    def ceniza(self, cantidad=40, ancho=1280):
        for _ in range(cantidad):
            vida = self._azar.uniform(3.5, 6.0)
            self.particulas.append([self._azar.uniform(0, ancho), self._azar.uniform(-80, 0),
                                    self._azar.uniform(-25, 10), self._azar.uniform(30, 90), vida, vida,
                                    self._azar.choice((2, 3)), (150, 140, 132), 0, "punto", 0, 0])

    def texto(self, txt, pos, color=estilo.ORO_CLARO, tam=34, vida=1.2, subida=70):
        self.textos.append([pos[0], pos[1], str(txt), color, tam, vida, vida, subida])

    def onda(self, pos, color=estilo.ORO_CLARO, radio=130, vida=0.55, grosor=5):
        """Anillo que se expande y se desvanece, como una onda de choque."""
        self.ondas.append([pos[0], pos[1], vida, vida, color, radio, grosor])

    def limpiar(self):
        self.particulas.clear()
        self.textos.clear()
        self.ondas.clear()

    # ------------------------------------------------------------ vida
    def actualizar(self, dt):
        for p in self.particulas:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[3] += p[8] * dt
            p[4] -= dt
            p[10] += p[11] * dt
        self.particulas = [p for p in self.particulas if p[4] > 0 and p[1] < 800]
        for t in self.textos:
            t[5] -= dt
        self.textos = [t for t in self.textos if t[5] > 0]
        for o in self.ondas:
            o[2] -= dt
        self.ondas = [o for o in self.ondas if o[2] > 0]

    def dibujar(self, lienzo):
        for x, y, vida, total, color, radio_final, grosor in self.ondas:
            t = 1 - vida / total
            radio = round(radio_final * salida(t))
            alfa = round(220 * (1 - t) ** 1.5)
            lado = radio * 2 + grosor * 2 + 4
            capa = pygame.Surface((lado, lado), pygame.SRCALPHA)
            pygame.draw.circle(capa, (*color, alfa), (lado // 2, lado // 2), max(1, radio), max(1, round(grosor * (1 - t) + 1)))
            lienzo.blit(capa, capa.get_rect(center=(x, y)))
        for x, y, _, _, vida, total, radio, color, _, tipo, angulo, _ in self.particulas:
            alfa = round(255 * min(1.0, vida / (total * 0.45)))
            if tipo == "tira":
                img = pygame.transform.rotate(_tira(radio * 2, radio, color), angulo)
            else:
                img = _punto(radio, color).copy() if alfa < 255 else _punto(radio, color)
            if alfa < 255:
                img.set_alpha(alfa)
            lienzo.blit(img, img.get_rect(center=(x, y)))
        for x, y, txt, color, tam, vida, total, subida in self.textos:
            t = 1 - vida / total
            alfa = round(255 * min(1.0, vida / (total * 0.35)))
            escala = 1 + 0.5 * max(0.0, 1 - t / 0.15)          # un pequeño "pop" al aparecer
            fuente = estilo.fuente(round(tam * escala), "cuerpo", True)
            for tono, dy in ((estilo.SOMBRA, 2), (color, 0)):
                img = fuente.render(txt, True, tono)
                img.set_alpha(alfa)
                lienzo.blit(img, img.get_rect(center=(x, y - subida * salida(t) + dy)))
