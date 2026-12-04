"""Pincel para dibujar formas suaves: se pinta a mayor tamaño y se reduce con suavizado."""
import math

import pygame

SUPERMUESTREO = 3


class Pincel:
    """Superficie transparente en la que se dibuja con coordenadas normales.

    Todo lo que se pinta se multiplica por SUPERMUESTREO y, al terminar, `resultado()` lo
    reduce al tamaño pedido: así los bordes salen sin dientes de sierra.
    """

    def __init__(self, ancho, alto):
        self.ancho = ancho
        self.alto = alto
        self.k = SUPERMUESTREO
        self.superficie = pygame.Surface((ancho * self.k, alto * self.k), pygame.SRCALPHA)

    def _p(self, punto):
        return (punto[0] * self.k, punto[1] * self.k)

    def _pintar(self, color, dibujar):
        """Ejecuta `dibujar(superficie, color)`.

        Un color translúcido se mezcla con lo que ya hay debajo (pygame, por sí solo, lo sobrescribiría).
        Con alfa 0 se borra, que se usa para hacer agujeros.
        """
        if len(color) == 4 and 0 < color[3] < 255:
            capa = pygame.Surface(self.superficie.get_size(), pygame.SRCALPHA)
            dibujar(capa, color)
            self.superficie.blit(capa, (0, 0))
        else:
            dibujar(self.superficie, color)

    def poligono(self, puntos, relleno=None, borde=None, grosor=2):
        puntos = [self._p(p) for p in puntos]
        if relleno:
            self._pintar(relleno, lambda s, c: pygame.draw.polygon(s, c, puntos))
        if borde:
            def trazar(s, c):
                pygame.draw.polygon(s, c, puntos, max(1, round(grosor * self.k)))
                for p in puntos:  # redondea las esquinas del borde
                    pygame.draw.circle(s, c, p, grosor * self.k / 2)
            self._pintar(borde, trazar)

    def circulo(self, centro, radio, relleno=None, borde=None, grosor=2):
        c = self._p(centro)
        if relleno:
            self._pintar(relleno, lambda s, col: pygame.draw.circle(s, col, c, radio * self.k))
        if borde:
            self._pintar(borde, lambda s, col: pygame.draw.circle(s, col, c, radio * self.k, max(1, round(grosor * self.k))))

    def elipse(self, rect, relleno=None, borde=None, grosor=2):
        r = pygame.Rect(*(v * self.k for v in rect))
        if relleno:
            self._pintar(relleno, lambda s, c: pygame.draw.ellipse(s, c, r))
        if borde:
            self._pintar(borde, lambda s, c: pygame.draw.ellipse(s, c, r, max(1, round(grosor * self.k))))

    def rect(self, rect, relleno=None, borde=None, grosor=2, radio=0):
        r = pygame.Rect(*(round(v * self.k) for v in rect))
        radio = round(radio * self.k)
        if relleno:
            self._pintar(relleno, lambda s, c: pygame.draw.rect(s, c, r, border_radius=radio))
        if borde:
            self._pintar(borde, lambda s, c: pygame.draw.rect(s, c, r, max(1, round(grosor * self.k)), border_radius=radio))

    def linea(self, a, b, color, grosor=2):
        def trazar(s, c):
            pygame.draw.line(s, c, self._p(a), self._p(b), max(1, round(grosor * self.k)))
            for extremo in (a, b):  # puntas redondeadas
                pygame.draw.circle(s, c, self._p(extremo), grosor * self.k / 2)
        self._pintar(color, trazar)

    def lineas(self, puntos, color, grosor=2):
        """Línea quebrada que pasa por todos los puntos."""
        for a, b in zip(puntos, puntos[1:]):
            self.linea(a, b, color, grosor)

    def resultado(self, ancho=None, alto=None):
        tam = (round(ancho or self.ancho), round(alto or self.alto))
        return pygame.transform.smoothscale(self.superficie, tam)


def curva(p0, p1, p2, pasos=14):
    """Puntos de una curva de Bézier cuadrática (para hojas, ondas y formas suaves)."""
    puntos = []
    for i in range(pasos + 1):
        t = i / pasos
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        puntos.append((x, y))
    return puntos


def girar(puntos, centro, grados):
    """Gira una lista de puntos alrededor de un centro."""
    a = math.radians(grados)
    c, s = math.cos(a), math.sin(a)
    resultado = []
    for x, y in puntos:
        dx, dy = x - centro[0], y - centro[1]
        resultado.append((centro[0] + dx * c - dy * s, centro[1] + dx * s + dy * c))
    return resultado


def aclarar(color, t):
    """Mezcla un color con blanco (t de 0 a 1)."""
    return tuple(round(c + (255 - c) * t) for c in color[:3])


def oscurecer(color, t):
    """Mezcla un color con negro (t de 0 a 1)."""
    return tuple(round(c * (1 - t)) for c in color[:3])


def mezclar(a, b, t):
    """Color intermedio entre a y b (t de 0 a 1)."""
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))
