"""Aspecto del juego: colores de pergamino y tinta, tipografías y paneles de papel."""
import os
import random
from functools import lru_cache

import pygame

from .dibujo import Pincel, aclarar, curva, mezclar, oscurecer

# ---- paleta: pergamino viejo, tinta, oro envejecido y cuero rojo (el Libro Rojo)
PERGAMINO = (224, 202, 154)
PERGAMINO_CLARO = (238, 222, 184)
PERGAMINO_OSCURO = (176, 146, 100)
TINTA = (36, 24, 16)
TINTA_SUAVE = (92, 70, 50)
ORO = (184, 138, 48)
ORO_CLARO = (232, 192, 100)
LACRE = (128, 30, 26)          # rojo de las capitulares y los sellos
LACRE_CLARO = (178, 62, 48)
VERDE = (66, 94, 56)
VERDE_CLARO = (112, 154, 96)
AZUL = (50, 74, 106)
AZUL_CLARO = (100, 136, 180)
VIOLETA = (74, 48, 84)
CUERO = (84, 34, 28)           # cuero rojo oscuro de las cubiertas
CUERO_CLARO = (122, 56, 42)
CUERO_OSCURO = (44, 20, 16)
BLANCO = (250, 242, 222)
SOMBRA = (18, 10, 6)

# ---- tipografías: se buscan en el sistema y, si no hay ninguna, se usa la que trae pygame
_TITULO = ("/System/Library/Fonts/Supplemental/Luminari.ttf",           # caligrafía de manuscrito fantástico
           "/System/Library/Fonts/Supplemental/Baskerville.ttc",
           "C:/Windows/Fonts/trajan.ttf", "C:/Windows/Fonts/georgia.ttf",
           "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf")
_ROTULO = ("/System/Library/Fonts/Supplemental/Copperplate.ttc",        # mayúsculas clásicas para rótulos pequeños
           "/System/Library/Fonts/Supplemental/Baskerville.ttc",
           "C:/Windows/Fonts/georgia.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf")
_CUERPO = ("/System/Library/Fonts/Palatino.ttc",
           "/System/Library/Fonts/Supplemental/Georgia.ttf",
           "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
           "C:/Windows/Fonts/georgia.ttf", "C:/Windows/Fonts/times.ttf",
           "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf")


def _ruta(candidatas):
    for ruta in candidatas:
        if os.path.exists(ruta):
            return ruta
    return None


@lru_cache(maxsize=None)
def fuente(tam, estilo="cuerpo", negrita=False):
    """Tipografía del tamaño pedido. `estilo` es "cuerpo" (texto), "titulo" (caligrafía) o "rotulo" (mayúsculas pequeñas)."""
    if not pygame.font.get_init():
        pygame.font.init()
    ruta = _ruta({"titulo": _TITULO, "rotulo": _ROTULO}.get(estilo, _CUERPO))
    f = pygame.font.Font(ruta, tam)
    f.set_bold(negrita)
    return f


@lru_cache(maxsize=512)
def _render(txt, tam, color, estilo, negrita):
    return fuente(tam, estilo, negrita).render(txt, True, color)


def texto(superficie, txt, pos, tam=22, color=TINTA, estilo="cuerpo", ancla="izq", sombra=None, negrita=False):
    """Escribe texto. `ancla` dice qué punto del texto está en `pos`: izq, centro o der.

    Con `sombra` (un color) se dibuja una sombra suave debajo para que se lea sobre cualquier fondo.
    Devuelve el rectángulo que ocupa.
    """
    img = _render(str(txt), tam, tuple(color[:3]), estilo, negrita)
    rect = img.get_rect()
    if ancla == "centro":
        rect.center = pos
    elif ancla == "der":
        rect.midright = pos
    else:
        rect.midleft = pos
    if sombra:
        s = _render(str(txt), tam, tuple(sombra[:3]), estilo, negrita)
        superficie.blit(s, rect.move(0, 2))
    superficie.blit(img, rect)
    return rect


def ancho_texto(txt, tam=22, estilo="cuerpo", negrita=False):
    return fuente(tam, estilo, negrita).size(str(txt))[0]


def envolver(txt, tam, ancho_max, estilo="cuerpo"):
    """Parte un texto en líneas que quepan en `ancho_max` píxeles."""
    f = fuente(tam, estilo)
    lineas, actual = [], ""
    for palabra in txt.split():
        prueba = f"{actual} {palabra}".strip()
        if f.size(prueba)[0] <= ancho_max or not actual:
            actual = prueba
        else:
            lineas.append(actual)
            actual = palabra
    if actual:
        lineas.append(actual)
    return lineas


# ---- papel
def _orla(pincel, x, y, ancho, alto, inset, color_oro=ORO, tinta=TINTA):
    """Filete dorado con adornos en las cuatro esquinas, como la orla de un manuscrito."""
    i = inset
    pincel.rect((x + i, y + i, ancho - 2 * i, alto - 2 * i), None, color_oro, 1.8, radio=4)
    pincel.rect((x + i + 4, y + i + 4, ancho - 2 * i - 8, alto - 2 * i - 8), None, (*tinta, 110), 1.0, radio=3)
    if ancho < 110 or alto < 110:
        return
    for sx, cx in ((1, x + i), (-1, x + ancho - i)):
        for sy, cy in ((1, y + i), (-1, y + alto - i)):
            # espiral de hoja que sale de la esquina siguiendo los dos lados
            pincel.lineas(curva((cx + sx * 4, cy + sy * 26), (cx + sx * 4, cy + sy * 4), (cx + sx * 26, cy + sy * 4)),
                          color_oro, 1.6)
            pincel.lineas(curva((cx + sx * 8, cy + sy * 20), (cx + sx * 8, cy + sy * 8), (cx + sx * 20, cy + sy * 8)),
                          (*color_oro, 150), 1.1)
            pincel.circulo((cx + sx * 4, cy + sy * 4), 3.4, color_oro, tinta, 1.0)


@lru_cache(maxsize=64)
def papel(ancho, alto, radio=14, tono=PERGAMINO, borde=TINTA, doble=True, sombra=True):
    """Trozo de pergamino viejo con manchas, bordes quemados, orla dorada y sombra.

    La superficie devuelta es `MARGEN_SOMBRA` píxeles más grande por cada lado, para que quepa la sombra.
    """
    m = MARGEN_SOMBRA
    azar = random.Random(ancho * 31 + alto)
    pincel = Pincel(ancho + 2 * m, alto + 2 * m)
    for i, alfa in enumerate((16, 14, 12, 10) if sombra else ()):
        pincel.rect((m - 2 + i, m + 3 + i, ancho + 4 - 2 * i, alto + 4 - 2 * i), (0, 0, 0, alfa), radio=radio + 4 - i)
    pincel.rect((m, m, ancho, alto), tono, radio=radio)
    base = pincel.resultado()

    # manchas de humedad, fibras y salpicaduras, recortadas a la forma del papel
    manchas = pygame.Surface(base.get_size(), pygame.SRCALPHA)
    for _ in range(max(14, ancho * alto // 1800)):
        x, y = azar.randrange(m, m + ancho), azar.randrange(m, m + alto)
        r = azar.randrange(5, 34)
        c = mezclar(tono, PERGAMINO_OSCURO, azar.random())
        pygame.draw.circle(manchas, (*c, azar.randrange(10, 30)), (x, y), r)
    for _ in range(max(6, ancho * alto // 9000)):   # puntitos de tinta y óxido
        x, y = azar.randrange(m, m + ancho), azar.randrange(m, m + alto)
        pygame.draw.circle(manchas, (*TINTA_SUAVE, azar.randrange(30, 70)), (x, y), azar.choice((1, 1, 2)))
    for i in range(10):   # bordes quemados: más oscuros hacia fuera
        a = 66 - i * 6
        pygame.draw.rect(manchas, (*oscurecer(PERGAMINO_OSCURO, 0.45), max(a, 0)),
                         (m + i, m + i, ancho - 2 * i, alto - 2 * i), 2, border_radius=max(0, radio - i))
    mascara = Pincel(ancho + 2 * m, alto + 2 * m)
    mascara.rect((m, m, ancho, alto), (255, 255, 255, 255), radio=radio)
    manchas.blit(mascara.resultado(), (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    base.blit(manchas, (0, 0))

    # borde de tinta y orla dorada
    marco = Pincel(ancho + 2 * m, alto + 2 * m)
    marco.rect((m + 1, m + 1, ancho - 2, alto - 2), None, borde, 2.6, radio=radio)
    if doble and ancho > 60 and alto > 60:
        _orla(marco, m, m, ancho, alto, 7)
    base.blit(marco.resultado(), (0, 0))
    return base


@lru_cache(maxsize=64)
def cuero(ancho, alto, radio=12, tono=CUERO, esquinas=True):
    """Cubierta de cuero con grano, filete dorado y tachuelas. Mide exactamente ancho × alto."""
    azar = random.Random(ancho * 17 + alto * 5)
    p = Pincel(ancho, alto)
    p.rect((0, 0, ancho, alto), tono, radio=radio)
    base = p.resultado()
    grano = pygame.Surface((ancho, alto), pygame.SRCALPHA)
    for _ in range(max(60, ancho * alto // 90)):   # grano del cuero
        x, y = azar.randrange(ancho), azar.randrange(alto)
        v = azar.choice((-1, 1))
        c = aclarar(tono, 0.22) if v > 0 else oscurecer(tono, 0.35)
        grano.set_at((x, y), (*c, azar.randrange(40, 110)))
    for i in range(9):   # roce en los bordes
        pygame.draw.rect(grano, (*oscurecer(tono, 0.6), 70 - i * 7), (i, i, ancho - 2 * i, alto - 2 * i), 2,
                         border_radius=max(0, radio - i))
    pygame.draw.rect(grano, (*aclarar(tono, 0.2), 40), (0, 0, ancho, alto // 3), border_radius=radio)
    mascara = Pincel(ancho, alto)
    mascara.rect((0, 0, ancho, alto), (255, 255, 255, 255), radio=radio)
    grano.blit(mascara.resultado(), (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    base.blit(grano, (0, 0))
    marco = Pincel(ancho, alto)
    marco.rect((1, 1, ancho - 2, alto - 2), None, CUERO_OSCURO, 2.4, radio=radio)
    if esquinas:
        _orla(marco, 0, 0, ancho, alto, 6, ORO_CLARO, CUERO_OSCURO)
    base.blit(marco.resultado(), (0, 0))
    return base


MARGEN_SOMBRA = 10


def dibujar_papel(superficie, rect, radio=14, tono=PERGAMINO, borde=TINTA, doble=True, alfa=255):
    """Dibuja un panel de pergamino que ocupa exactamente `rect` (la sombra queda fuera)."""
    rect = pygame.Rect(rect)
    img = papel(rect.w, rect.h, radio, tono, borde, doble)
    if alfa < 255:
        img = img.copy()
        img.set_alpha(alfa)
    superficie.blit(img, (rect.x - MARGEN_SOMBRA, rect.y - MARGEN_SOMBRA))


@lru_cache(maxsize=16)
def degradado(ancho, alto, arriba, abajo):
    """Superficie con un degradado vertical entre dos colores."""
    s = pygame.Surface((1, alto))
    for y in range(alto):
        s.set_at((0, y), mezclar(arriba, abajo, y / max(1, alto - 1)))
    return pygame.transform.scale(s, (ancho, alto))


@lru_cache(maxsize=8)
def _velo(tam, color):
    s = pygame.Surface(tam, pygame.SRCALPHA)
    s.fill((*color, 255))
    return s


def oscurecer_pantalla(superficie, alfa, color=(10, 6, 4)):
    """Oscurece toda la superficie. El velo se dibuja una vez y solo cambia su opacidad."""
    velo = _velo(superficie.get_size(), color)
    velo.set_alpha(alfa)
    superficie.blit(velo, (0, 0))
