"""Sprites del juego: cartas, comodines y emblemas, dibujados en código con aspecto de manuscrito."""
from functools import lru_cache
from math import cos, sin, tau

import pygame

from . import estilo
from .dibujo import Pincel, aclarar, curva, oscurecer
from .ilustraciones import COLORES_PALO, COMODINES, EMBLEMAS, LADO, anillo

ANCHO_CARTA = 104
ALTO_CARTA = 146
ANCHO_COMODIN = 84
ALTO_COMODIN = 118
ANCHO_DETALLE = 170    # a partir de este ancho el comodín lleva su nombre y su descripción escritos

# cada comodín tiene un cuero de color según lo que hace: puntos, multiplicador, palo o tipo de mano
CUEROS = {
    "lembas": (44, 70, 48), "mithril": (44, 70, 48),
    "dardo": estilo.CUERO, "anillo": estilo.CUERO, "ojo": estilo.CUERO,
    "hoja_lorien": (44, 56, 92), "hacha": (44, 56, 92), "pipa": (44, 56, 92),
    "frodo_sam": (86, 62, 30), "cazadores": (86, 62, 30), "escaleras": (86, 62, 30), "jinetes": (86, 62, 30),
    "lira": (66, 42, 82),
    "jarra": (86, 62, 30), "concilio": (86, 62, 30), "palantir": (86, 62, 30),
    "mapa": (44, 70, 48), "corona": (44, 70, 48),
    "tesoro": estilo.CUERO, "cuerno": estilo.CUERO, "frasco": estilo.CUERO, "capa": estilo.CUERO, "baston": estilo.CUERO,
}


def alto_comodin(ancho):
    return round(ancho * ALTO_COMODIN / ANCHO_COMODIN)


class Arte:
    """Fábrica de sprites. Cada uno se dibuja una vez y se guarda en caché."""

    @staticmethod
    def color_palo(palo):
        return COLORES_PALO[palo.name]

    @staticmethod
    @lru_cache(maxsize=None)
    def _ilustracion(dibujar, tam):
        """Ejecuta una función de ilustraciones.py y devuelve la imagen al tamaño `tam`."""
        pincel = Pincel(LADO, LADO)
        dibujar(pincel)
        return pincel.resultado(tam, tam)

    @staticmethod
    def sprite_palo(palo, tam=48):
        return Arte._ilustracion(EMBLEMAS[palo.name], tam)

    @staticmethod
    def sprite_anillo(tam=96):
        return Arte._ilustracion(anillo, tam)

    @staticmethod
    def _recortar(superficie, margen=estilo.MARGEN_SOMBRA):
        w, h = superficie.get_width() - 2 * margen, superficie.get_height() - 2 * margen
        return superficie.subsurface((margen, margen, w, h)).copy()

    # ------------------------------------------------------------ cartas
    @staticmethod
    @lru_cache(maxsize=None)
    def sprite_carta(carta):
        """Carta de pergamino con medallón dorado, su rango en las esquinas y el emblema del palo en el centro."""
        s = Arte._recortar(estilo.papel(ANCHO_CARTA, ALTO_CARTA, 10, estilo.PERGAMINO_CLARO, estilo.TINTA, True, False))
        color = Arte.color_palo(carta.palo)
        es_as = carta.rango == 14
        cx, cy = ANCHO_CARTA // 2, ALTO_CARTA // 2

        medallon = Pincel(ANCHO_CARTA, ALTO_CARTA)
        radio = 40 if es_as else 34
        medallon.circulo((cx, cy), radio, (*aclarar(estilo.PERGAMINO, 0.2), 200))
        medallon.circulo((cx, cy), radio, None, estilo.ORO, 1.8)
        medallon.circulo((cx, cy), radio - 4, None, (*estilo.TINTA, 110), 0.9)
        for k in range(16):   # cuentas alrededor del medallón
            a = tau * k / 16
            medallon.circulo((cx + (radio + 4) * cos(a), cy + (radio + 4) * sin(a)), 1.2, estilo.ORO)
        if carta.rango >= 11 and not es_as:   # las figuras llevan además un marco
            medallon.rect((22, 30, ANCHO_CARTA - 44, ALTO_CARTA - 60), None, (*color, 110), 1.4, radio=8)
        s.blit(medallon.resultado(), (0, 0))
        emblema = Arte.sprite_palo(carta.palo, 66 if es_as else 52)
        s.blit(emblema, emblema.get_rect(center=(cx, cy)))

        # esquina superior izquierda (rango y emblema pequeño) y su copia girada abajo a la derecha
        esquina = pygame.Surface((30, 58), pygame.SRCALPHA)
        etiqueta = carta.etiqueta
        if etiqueta.isdigit():
            estilo.texto(esquina, etiqueta, (15, 15), 24 if len(etiqueta) == 1 else 21, color, "cuerpo", "centro", negrita=True)
        else:
            estilo.texto(esquina, etiqueta, (15, 15), 30, color, "titulo", "centro")
        pequeno = Arte.sprite_palo(carta.palo, 20)
        esquina.blit(pequeno, pequeno.get_rect(center=(15, 42)))
        s.blit(esquina, (6, 5))
        s.blit(pygame.transform.rotate(esquina, 180), (ANCHO_CARTA - 36, ALTO_CARTA - 63))
        return s

    @staticmethod
    @lru_cache(maxsize=None)
    def sprite_reverso():
        """Dorso de las cartas: cuero rojo del Libro Rojo con filetes de oro y el Anillo en el centro."""
        s = estilo.cuero(ANCHO_CARTA, ALTO_CARTA, 10, estilo.CUERO, False).copy()
        p = Pincel(ANCHO_CARTA, ALTO_CARTA)
        p.rect((7, 7, ANCHO_CARTA - 14, ALTO_CARTA - 14), None, estilo.ORO_CLARO, 1.8, radio=6)
        p.rect((12, 12, ANCHO_CARTA - 24, ALTO_CARTA - 24), None, (*estilo.ORO, 170), 1, radio=4)
        for k in range(0, 2 * ALTO_CARTA, 18):   # celosía de rombos grabada en el cuero
            p.linea((12, 12 + k), (12 + k, 12), (*oscurecer(estilo.CUERO, 0.4), 150), 1)
            p.linea((ANCHO_CARTA - 12, 12 + k), (ANCHO_CARTA - 12 - k, 12), (*oscurecer(estilo.CUERO, 0.4), 150), 1)
        s.blit(p.resultado(), (0, 0))
        disco = pygame.Surface((66, 66), pygame.SRCALPHA)
        pygame.draw.circle(disco, (*estilo.CUERO_OSCURO, 235), (33, 33), 32)
        pygame.draw.circle(disco, estilo.ORO, (33, 33), 32, 2)
        s.blit(disco, disco.get_rect(center=(ANCHO_CARTA // 2, ALTO_CARTA // 2)))
        sello = Arte.sprite_anillo(52)
        s.blit(sello, sello.get_rect(center=(ANCHO_CARTA // 2, ALTO_CARTA // 2)))
        return s

    # ------------------------------------------------------------ anillo de oro (la moneda del juego)
    FASES_MONEDA = 12   # fotogramas de un giro completo

    @staticmethod
    @lru_cache(maxsize=None)
    def sprite_moneda(tam=36, fase=0):
        """Anillo de oro que gira sobre su eje: `fase` (0 a 11) es el ángulo. Es la moneda del juego."""
        from math import cos, pi
        ancho_rel = abs(cos(2 * pi * fase / Arte.FASES_MONEDA))
        k = tam / 36
        c, r = tam / 2, tam / 2 - 1.5 * k
        grosor = r * 0.42
        cara = Pincel(tam, tam)
        cara.circulo((c, c), r, estilo.ORO_CLARO, estilo.CUERO_OSCURO, 2.0 * k)
        cara.circulo((c, c), r - grosor, (0, 0, 0, 0), None, 0)                      # el hueco del anillo
        cara.circulo((c, c), r - grosor, None, estilo.CUERO_OSCURO, 2.0 * k)
        cara.circulo((c, c), r - grosor * 0.5, None, estilo.ORO, 1.3 * k)            # surco del aro
        cara.lineas(curva((c - r * 0.78, c - r * 0.2), (c - r * 0.6, c - r * 0.8), (c + r * 0.2, c - r * 0.85)),
                    (255, 250, 220, 220), 2.0 * k)                                    # brillo
        cara = cara.resultado()
        w = round(tam * ancho_rel)
        ancho_canto = max(4, round(tam * 0.14))
        if w < ancho_canto:   # de canto: un listón de oro con estrías
            canto = Pincel(ancho_canto, tam)
            canto.rect((0.5, 1.5 * k, ancho_canto - 1, tam - 3 * k), estilo.ORO, estilo.CUERO_OSCURO, 1.4 * k, radio=2)
            for n in range(1, 6):
                canto.linea((1, n * tam / 6), (ancho_canto - 1, n * tam / 6), estilo.CUERO_OSCURO, 0.8)
            return canto.resultado()
        return pygame.transform.smoothscale(cara, (w, tam))

    # ------------------------------------------------------------ comodines
    @staticmethod
    @lru_cache(maxsize=None)
    def sprite_comodin(sprite, ancho=ANCHO_COMODIN, titulo=None, descripcion=None):
        """Placa de cuero con filete de oro, un medallón con la ilustración y, si es grande, su nombre y descripción."""
        alto = alto_comodin(ancho)
        e = ancho / ANCHO_COMODIN
        detalle = ancho >= ANCHO_DETALLE and titulo is not None
        s = estilo.cuero(ancho, alto, round(9 * e), CUEROS.get(sprite, estilo.CUERO)).copy()
        cx = ancho / 2
        cy = alto * 0.45
        r = ancho * (0.25 if detalle else 0.36)
        p = Pincel(ancho, alto)
        p.circulo((cx, cy), r + 3 * e, estilo.CUERO_OSCURO)
        p.circulo((cx, cy), r, estilo.PERGAMINO)
        p.circulo((cx, cy), r - 3 * e, None, (*estilo.TINTA, 90), 1 * e)
        p.circulo((cx, cy), r + 1.5 * e, None, estilo.ORO_CLARO, 2.2 * e)
        for k in range(28):   # cuentas de oro en el aro
            a = tau * k / 28
            p.circulo((cx + (r + 1.5 * e) * cos(a), cy + (r + 1.5 * e) * sin(a)), 0.8 * e, estilo.ORO_CLARO)
        s.blit(p.resultado(), (0, 0))
        icono = Arte._ilustracion(COMODINES[sprite], round(r * 1.9))
        s.blit(icono, icono.get_rect(center=(round(cx), round(cy))))

        if not detalle:   # versión pequeña: una peana de oro con tres puntos
            pie = Pincel(ancho, alto)
            pie.rect((16 * e, alto - 25 * e, ancho - 32 * e, 13 * e), estilo.CUERO_OSCURO, estilo.ORO, 1.6 * e, radio=5 * e)
            for i in range(3):
                pie.circulo((cx + (i - 1) * 9 * e, alto - 18.5 * e), 2 * e, estilo.ORO_CLARO)
            s.blit(pie.resultado(), (0, 0))
            return s

        # nombre arriba, en dorado y centrado (hasta dos líneas)
        tam_nombre = round(ancho * 0.115)
        for tam_nombre in (round(ancho * 0.115), round(ancho * 0.1), round(ancho * 0.088)):   # si es largo, letra más pequeña
            lineas = estilo.envolver(titulo, tam_nombre, ancho * 0.8, "titulo")
            if len(lineas) <= 2:
                break
        lineas = lineas[:2]
        y0 = alto * 0.125 - (len(lineas) - 1) * tam_nombre * 0.5
        for i, linea in enumerate(lineas):
            estilo.texto(s, linea, (round(cx), round(y0 + i * tam_nombre * 1.05)), tam_nombre, estilo.ORO_CLARO, "titulo",
                         "centro", sombra=estilo.SOMBRA)
        # descripción en una placa de pergamino
        placa = pygame.Rect(round(ancho * 0.08), round(alto * 0.69), round(ancho * 0.84), round(alto * 0.245))
        s.blit(estilo.papel(placa.w, placa.h, round(8 * e), estilo.PERGAMINO_CLARO, estilo.TINTA, False, False).subsurface(
            (estilo.MARGEN_SOMBRA, estilo.MARGEN_SOMBRA, placa.w, placa.h)), placa)
        tam = round(ancho * 0.078)
        lineas = estilo.envolver(descripcion or "", tam, placa.w - round(ancho * 0.07))
        total = len(lineas) * tam * 1.2
        for i, linea in enumerate(lineas):
            estilo.texto(s, linea, (placa.centerx, round(placa.centery - total / 2 + (i + 0.5) * tam * 1.2)), tam,
                         estilo.TINTA, "cuerpo", "centro")
        return s
