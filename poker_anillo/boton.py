"""Botón de cuero con filete de oro: se eleva al pasar el ratón, brilla y se hunde al pulsarlo."""
from functools import lru_cache

import pygame

from . import estilo
from .animacion import Seguidor
from .dibujo import Pincel, aclarar, oscurecer

# tono del cuero de cada botón
COLORES = {
    "oro": (150, 108, 38),
    "verde": (46, 76, 50),
    "rojo": (112, 30, 26),
    "violeta": (64, 42, 80),
}
APAGADO = (84, 76, 66)


@lru_cache(maxsize=128)
def _cuerpo(ancho, alto, tono, estado):
    """Imagen del botón sin texto. `estado` es "normal", "encima" o "apagado"."""
    if estado == "apagado":
        base = APAGADO
    elif estado == "encima":
        base = aclarar(tono, 0.16)
    else:
        base = tono
    m = 6
    cuero = estilo.cuero(ancho, alto, 10, base, False)
    s = pygame.Surface((ancho + 2 * m, alto + 2 * m), pygame.SRCALPHA)
    s.blit(cuero, (m, m))
    p = Pincel(ancho + 2 * m, alto + 2 * m)
    oro = estilo.ORO_CLARO if estado != "apagado" else (140, 128, 108)
    p.rect((m + 3.5, m + 3.5, ancho - 7, alto - 7), None, oro, 1.7, radio=7)
    p.rect((m + 7, m + 7, ancho - 14, alto - 14), None, (*oscurecer(base, 0.55), 160), 1.0, radio=5)
    for x in (m + 9, m + ancho - 9):   # tachuelas en los extremos
        p.circulo((x, m + alto / 2), 2.2, oro, estilo.CUERO_OSCURO, 0.8)
    s.blit(p.resultado(), (0, 0))
    return s


@lru_cache(maxsize=64)
def _sombra(ancho, alto):
    m = 10
    p = Pincel(ancho + 2 * m, alto + 2 * m)
    for i, a in enumerate((26, 20, 14)):
        p.rect((m - i, m + 4 - i, ancho + 2 * i, alto + 2 * i), (0, 0, 0, a), radio=12 + i)
    return p.resultado()


@lru_cache(maxsize=64)
def _destello(ancho, alto):
    """Banda de luz inclinada que cruza el botón."""
    s = pygame.Surface((46, alto), pygame.SRCALPHA)
    for x in range(46):
        a = round(70 * max(0.0, 1 - abs(x - 23) / 23))
        pygame.draw.line(s, (255, 236, 190, a), (x, 0), (x - 14, alto))
    return s


class Boton:
    def __init__(self, rect, texto, color="oro", tam=22):
        self.rect = pygame.Rect(rect)
        self.texto = texto
        self.color = color
        self.tam = tam
        self.habilitado = True
        self._elevacion = Seguidor(0.0, 18.0)   # 0 en reposo, 1 con el ratón encima
        self._pulsacion = Seguidor(0.0, 26.0)   # se hunde un instante al pulsarlo
        self._ultimo = pygame.time.get_ticks()
        self._brillo = 0.0                       # tiempo que lleva el ratón encima (para el destello)

    def contiene(self, pos):
        return self.habilitado and self.rect.collidepoint(pos)

    def pulsar(self):
        """Hunde el botón un instante (la pantalla lo llama al hacer clic)."""
        self._pulsacion.valor = 1.0
        self._pulsacion.objetivo = 0.0

    def dibujar(self, lienzo, raton=None):
        ahora = pygame.time.get_ticks()
        dt = min((ahora - self._ultimo) / 1000, 0.05)
        self._ultimo = ahora
        encima = raton is not None and self.contiene(raton)
        self._elevacion.objetivo = 1.0 if encima else 0.0
        elevacion = self._elevacion.actualizar(dt)
        hundido = self._pulsacion.actualizar(dt)
        self._brillo = self._brillo + dt if encima else 0.0

        estado = "apagado" if not self.habilitado else ("encima" if elevacion > 0.5 else "normal")
        r = self.rect
        desplazamiento = -4 * elevacion + 3 * hundido
        lienzo.blit(_sombra(r.w, r.h), (r.x - 10, r.y - 10 + 2 * (1 - hundido)))
        cuerpo = _cuerpo(r.w, r.h, COLORES.get(self.color, self.color), estado)
        lienzo.blit(cuerpo, (r.x - 6, r.y - 6 + desplazamiento))
        if encima:   # el destello cruza el botón de izquierda a derecha cada poco
            fase = (self._brillo * 0.9) % 1.6
            if fase < 1:
                clip = lienzo.get_clip()
                lienzo.set_clip(r.inflate(-8, -6).move(0, desplazamiento))
                lienzo.blit(_destello(r.w, r.h), (r.x - 46 + (r.w + 60) * fase, r.y + desplazamiento))
                lienzo.set_clip(clip)
        if not self.habilitado:
            color_texto = (176, 166, 148)
        elif self.color == "oro":
            color_texto = estilo.CUERO_OSCURO
        else:
            color_texto = estilo.BLANCO
        estilo.texto(lienzo, self.texto, (r.centerx, r.centery + desplazamiento), self.tam, color_texto,
                     "rotulo", "centro", sombra=estilo.SOMBRA if self.habilitado and self.color != "oro" else None)
