"""Fondo del viaje: un paisaje pintado por capas para cada prueba, con fundido al cambiar.

Cada etapa tiene tres paisajes, uno por prueba: la Senda es de día, la Travesía al atardecer y el
Guardián tiene un cielo amenazante con su silueta.
"""
import math
import random
from functools import lru_cache

import pygame

from . import config, estilo
from .animacion import suave
from .dibujo import Pincel, aclarar, mezclar, oscurecer

W, H = config.ANCHO, config.ALTO

# Un paisaje base por etapa: cielo (arriba, abajo), astro (color, x, y, radio) o None, nubes (color, cantidad),
# las tres capas de relieve (de la más lejana a la más cercana) y las partículas
# (color, velocidad x, velocidad y, cantidad, radio). `adorno` dice qué se pinta además.
ETAPAS = [
    dict(nombre="La Comarca", cielo=((112, 160, 200), (238, 226, 178)), astro=((255, 240, 180), 930, 150, 52),
         nubes=((255, 250, 236), 6), capas=((138, 164, 130), (96, 130, 84), (56, 88, 54)),
         particulas=((255, 244, 180), 10, -6, 34, 3), torres=False, adorno="arboles"),
    dict(nombre="Moria", cielo=((18, 16, 26), (78, 58, 60)), astro=None, nubes=((84, 72, 90), 4),
         capas=((70, 60, 78), (46, 38, 56), (24, 20, 32)),
         particulas=((236, 168, 90), 0, 8, 40, 2), torres=False, adorno="estalactitas"),
    dict(nombre="Minas Tirith", cielo=((120, 150, 200), (236, 230, 214)), astro=((255, 248, 220), 300, 130, 46),
         nubes=((250, 250, 252), 5), capas=((168, 178, 204), (210, 212, 222), (118, 124, 150)),
         particulas=((255, 255, 255), 14, 4, 26, 3), torres=True, adorno=None),
    dict(nombre="Monte del Destino", cielo=((34, 8, 10), (200, 66, 24)), astro=((246, 120, 40), 640, 236, 64),
         nubes=((92, 30, 28), 4), capas=((62, 22, 26), (38, 14, 18), (18, 8, 10)),
         particulas=((255, 170, 60), 6, -30, 46, 3), torres=False, adorno="volcan"),
]
VARIANTES = 3   # una por prueba de la etapa: Senda, Travesía y Guardián

# Forma de cada capa: altura base, ondas (nº de ondas en toda la anchura, altura) y velocidad de desplazamiento.
# Las ondas son periódicas, así la capa se repite sin cortes al desplazarse.
FORMAS = [
    (430, ((2, 60), (3, 30), (5, 14)), 5),
    (520, ((3, 34), (6, 18), (11, 8)), 12),
    (610, ((5, 22), (13, 10), (29, 5)), 24),
]
PASO = 4   # separación en píxeles entre los puntos que forman el relieve


@lru_cache(maxsize=None)
def paisaje(etapa, variante):
    """Datos del paisaje de una prueba: el de la etapa, pasado por el filtro de la Senda, la Travesía o el Guardián."""
    base = ETAPAS[etapa]
    d = dict(base)
    if variante == 1:    # Travesía: el sol cae y el cielo se enciende
        arriba, abajo = base["cielo"]
        d["cielo"] = (mezclar(arriba, (84, 62, 120), 0.4), mezclar(abajo, (246, 150, 84), 0.55))
        d["capas"] = tuple(mezclar(c, (96, 52, 70), 0.28) for c in base["capas"])
        if base["astro"]:
            color, x, y, r = base["astro"]
            d["astro"] = (mezclar(color, (255, 150, 70), 0.5), x, min(y + 150, 330), r + 8)
        d["nubes"] = (mezclar(base["nubes"][0], (250, 170, 120), 0.4), base["nubes"][1])
    elif variante == 2:  # Guardián: cielo oscuro y rojizo, con tormenta
        arriba, abajo = base["cielo"]
        d["cielo"] = (oscurecer(mezclar(arriba, (60, 10, 18), 0.5), 0.3), oscurecer(mezclar(abajo, (150, 36, 28), 0.5), 0.25))
        d["capas"] = tuple(oscurecer(mezclar(c, (50, 14, 20), 0.3), 0.3) for c in base["capas"])
        if base["astro"]:
            color, x, y, r = base["astro"]
            d["astro"] = (mezclar(color, (160, 40, 30), 0.65), x, y, r)
        d["nubes"] = (oscurecer(mezclar(base["nubes"][0], (70, 20, 26), 0.6), 0.2), base["nubes"][1] + 2)
    d["variante"] = variante
    d["etapa"] = etapa
    return d


def _altura(x, base, ondas, fase):
    return base - sum(a * math.sin(2 * math.pi * k * x / W + fase + k) for k, a in ondas)


@lru_cache(maxsize=None)
def _relieve(etapa, i, variante=0):
    """Altura de la cima de una capa cada PASO píxeles, durante dos anchos de pantalla (así se repite sin cortes)."""
    base, ondas, _ = FORMAS[i]
    fase = etapa * 1.7 + i * 2.3 + variante * 0.9   # cada prueba tiene colinas distintas
    return [_altura(x, base, ondas, fase) for x in range(0, 2 * W + PASO + 1, PASO)]


@lru_cache(maxsize=None)
def _torres_de(etapa):
    """Torres de la ciudad blanca de Minas Tirith: (x, ancho, alto), repetidas en cada ancho de pantalla."""
    if not ETAPAS[etapa]["torres"]:
        return []
    azar = random.Random(7)
    return [(x, azar.choice((26, 30, 36)), azar.choice((60, 84, 110))) for x in (180, 330, 520, 760, 930, 1110)]


@lru_cache(maxsize=None)
def _arboles_de(etapa, i):
    """Árboles de una capa: (x, alto), repartidos con altura y separación irregulares."""
    azar = random.Random(etapa * 10 + i)
    return [(x + azar.randrange(-14, 14), azar.randrange(20, 40)) for x in range(20, W, 46)]


def _dibujar_capa(destino, etapa, i, desplazamiento, variante=0):
    """Dibuja una capa de relieve directamente en `destino`, desplazada `desplazamiento` píxeles."""
    d = paisaje(etapa, variante)
    ys = _relieve(etapa, i, variante)
    color = d["capas"][i]
    j0, resto = divmod(desplazamiento, PASO)
    n = W // PASO + 2
    puntos = [(PASO * k - resto, ys[j0 + k]) for k in range(n + 1)]
    pygame.draw.polygon(destino, color, puntos + [(puntos[-1][0], H), (puntos[0][0], H)])
    if d["adorno"] == "arboles" and i > 0:   # árboles redondos en las colinas de La Comarca
        copa = oscurecer(color, 0.22)
        for x, alto in _arboles_de(etapa, i):
            for copia in (x - desplazamiento, x - desplazamiento + W):
                if -30 < copia < W + 30:
                    y = ys[min(len(ys) - 1, max(0, round(x / PASO)))]
                    pygame.draw.rect(destino, oscurecer(color, 0.55), (copia - 2, y - 6, 4, 10))
                    pygame.draw.circle(destino, copa, (copia, y - 6 - alto // 3), max(8, alto // 2))
    if etapa == 2 and i == 1:   # la ciudad blanca
        for x, ancho, alto in _torres_de(etapa):
            for copia in (x - desplazamiento, x - desplazamiento + W):
                if -60 < copia < W + 60:
                    y = ys[x // PASO]
                    pygame.draw.rect(destino, (232, 228, 220), (copia - ancho // 2, y - alto, ancho, alto + 6))
                    pygame.draw.polygon(destino, (140, 150, 184), [(copia - ancho // 2 - 3, y - alto), (copia, y - alto - 34),
                                                                    (copia + ancho // 2 + 3, y - alto)])
                    pygame.draw.rect(destino, (92, 94, 112), (copia - ancho // 2, y - alto, ancho, alto + 6), 2)
    pygame.draw.aalines(destino, oscurecer(color, 0.5), False, puntos)


# ------------------------------------------------------------------ cielo pintado
def _silueta_jinete(s, x, y, escala, color):
    """Un jinete encapuchado a caballo, de perfil."""
    def e(*pts): return [(x + a * escala, y + b * escala) for a, b in pts]
    pygame.draw.ellipse(s, color, (x - 30 * escala, y - 14 * escala, 60 * escala, 26 * escala))          # cuerpo del caballo
    pygame.draw.polygon(s, color, e((22, -10), (38, -30), (50, -30), (54, -22), (42, -16), (30, 2)))     # cuello y cabeza
    for dx in (-24, -14, 14, 24):                                                                       # patas
        pygame.draw.line(s, color, (x + dx * escala, y + 8 * escala), (x + (dx + (3 if dx > 0 else -3)) * escala, y + 34 * escala),
                         max(2, round(4 * escala)))
    pygame.draw.polygon(s, color, e((-8, -12), (10, -12), (14, -50), (2, -62), (-10, -48)))              # capa
    pygame.draw.circle(s, color, (x + 2 * escala, y - 58 * escala), 9 * escala)                         # capucha
    pygame.draw.line(s, color, (x + 12 * escala, y - 40 * escala), (x + 26 * escala, y - 96 * escala), max(2, round(3 * escala)))  # lanza


def _silueta_alada(s, x, y, escala, color, ancho_ala=170):
    """Criatura alada (la montura del Rey Brujo, o el Balrog con las alas abiertas)."""
    a = ancho_ala * escala
    for lado in (-1, 1):
        pygame.draw.polygon(s, color, [(x, y), (x + lado * a * 0.35, y - 70 * escala), (x + lado * a * 0.75, y - 44 * escala),
                                       (x + lado * a, y + 20 * escala), (x + lado * a * 0.7, y + 4 * escala),
                                       (x + lado * a * 0.5, y + 34 * escala), (x + lado * a * 0.3, y + 6 * escala)])
    pygame.draw.ellipse(s, color, (x - 18 * escala, y - 18 * escala, 36 * escala, 70 * escala))
    pygame.draw.polygon(s, color, [(x - 16 * escala, y - 14 * escala), (x - 30 * escala, y - 40 * escala), (x - 6 * escala, y - 24 * escala)])
    pygame.draw.polygon(s, color, [(x + 16 * escala, y - 14 * escala), (x + 30 * escala, y - 40 * escala), (x + 6 * escala, y - 24 * escala)])


def _resplandor(s, centro, radio, color, alfa=7):
    """Halo suave de luz, hecho con círculos concéntricos transparentes."""
    halo = pygame.Surface((radio * 2, radio * 2), pygame.SRCALPHA)
    for k in range(16, 0, -1):
        pygame.draw.circle(halo, (*color, alfa), (radio, radio), round(radio * k / 16))
    s.blit(halo, halo.get_rect(center=centro))


@lru_cache(maxsize=None)
def _cielo(etapa, variante=0):
    d = paisaje(etapa, variante)
    azar = random.Random(etapa * 7 + variante)
    s = pygame.Surface((W, H))
    s.blit(estilo.degradado(W, H, *d["cielo"]), (0, 0))

    # lavados de acuarela: manchas anchas y muy suaves, más claras y más oscuras
    lavado = pygame.Surface((W, H), pygame.SRCALPHA)
    for _ in range(26):
        ancho, alto = azar.randrange(240, 620), azar.randrange(60, 170)
        claro = azar.random() < 0.5
        color = aclarar(d["cielo"][1], 0.4) if claro else oscurecer(d["cielo"][0], 0.3)
        pygame.draw.ellipse(lavado, (*color, azar.randrange(7, 16)), (azar.randrange(-100, W), azar.randrange(0, 420), ancho, alto))
    s.blit(lavado, (0, 0))

    if d["astro"]:
        color, x, y, r = d["astro"]
        _resplandor(s, (x, y), r * 6, color)
        pincel = Pincel(r * 2 + 4, r * 2 + 4)
        pincel.circulo((r + 2, r + 2), r, color)
        s.blit(pincel.resultado(), (x - r - 2, y - r - 2))

    adorno = d["adorno"]
    if adorno == "volcan":   # el Monte del Destino, con la lava brillando en la boca
        ladera = [(360, 620), (540, 260), (590, 244), (690, 244), (740, 260), (920, 620)]
        pygame.draw.polygon(s, (30, 10, 12), ladera)
        pygame.draw.aalines(s, (12, 4, 6), False, ladera)
        pygame.draw.polygon(s, (255, 130, 40), [(590, 244), (640, 256), (690, 244), (660, 226), (620, 226)])
        pygame.draw.polygon(s, (255, 196, 90), [(618, 246), (640, 254), (664, 246), (640, 236)])
        if variante == 2:   # el Guardián: la lava desborda y se ve un anillo de fuego sobre la cima
            _resplandor(s, (640, 240), 240, (255, 120, 30), 9)
            pygame.draw.circle(s, (255, 210, 110), (640, 150), 22, 5)
    elif adorno == "estalactitas":   # la bóveda de Moria
        for x in range(-20, W + 40, 38):
            largo = azar.randrange(30, 120) if variante < 2 else azar.randrange(50, 170)
            pygame.draw.polygon(s, (14, 11, 18), [(x, -4), (x + 40, -4), (x + 20 + azar.randrange(-6, 6), largo)])
    if variante == 2:   # la silueta del Guardián de la etapa
        negro = (14, 8, 12)
        if etapa == 0:      # el Jinete Negro
            _silueta_jinete(s, 980, 330, 1.5, negro)
        elif etapa == 1:    # el Balrog, con fuego detrás
            _resplandor(s, (640, 330), 300, (255, 110, 30), 8)
            _silueta_alada(s, 640, 300, 1.25, negro, 230)
        elif etapa == 2:    # el Rey Brujo sobre su montura alada
            _silueta_alada(s, 880, 190, 1.0, negro, 150)
            pygame.draw.polygon(s, negro, [(872, 170), (888, 170), (892, 140), (880, 128), (868, 140)])

    # grano de papel sobre todo el cielo
    grano = pygame.Surface((W, H), pygame.SRCALPHA)
    for _ in range(9000):
        x, y = azar.randrange(W), azar.randrange(H)
        grano.set_at((x, y), (*(oscurecer((90, 70, 50), 0.2) if azar.random() < 0.5 else (255, 245, 220)), azar.randrange(14, 34)))
    s.blit(grano, (0, 0))
    return s.convert()


@lru_cache(maxsize=None)
def _nube(radio, color):
    """Nube suave hecha de círculos difuminados."""
    azar = random.Random(radio)
    s = pygame.Surface((radio * 6, radio * 4), pygame.SRCALPHA)
    for _ in range(9):
        x = azar.randrange(int(radio * 1.3), int(radio * 4.7))
        y = azar.randrange(int(radio * 1.5), int(radio * 2.2))
        r = azar.randrange(int(radio * 0.5), radio)
        for k in range(5):
            pygame.draw.circle(s, (*color, 22), (x, y), r + k * 5 - 10)
    return s.subsurface(s.get_bounding_rect()).copy().convert_alpha()   # sin el borde vacío, que costaría de dibujar


@lru_cache(maxsize=16)
def _niebla(color, alto=110):
    """Franja de niebla que se desvanece hacia abajo, para dar profundidad entre las capas."""
    s = pygame.Surface((W, alto), pygame.SRCALPHA)
    for y in range(alto):
        pygame.draw.line(s, (*color, round(80 * math.sin(math.pi * y / alto) ** 1.5)), (0, y), (W, y))
    return s


@lru_cache(maxsize=1)
def _vineta():
    """Esquinas oscurecidas, como el borde quemado de un manuscrito: solo las cuatro franjas de los bordes."""
    s = pygame.Surface((W, H), pygame.SRCALPHA)
    for i in range(80):
        a = round(150 * (1 - i / 80) ** 2.0)
        pygame.draw.rect(s, (34, 18, 8, a), (i, i, W - 2 * i, H - 2 * i), 1)
    m = 80
    franjas = [(0, 0, W, m), (0, H - m, W, m), (0, m, m, H - 2 * m), (W - m, m, m, H - 2 * m)]
    return [(s.subsurface(r).copy(), r[:2]) for r in franjas]


@lru_cache(maxsize=256)
def _punto_brillante(radio, color, nivel):
    """Partícula con halo; `nivel` (0 a 7) es lo fuerte que brilla en este momento."""
    f = (nivel + 1) / 8
    s = pygame.Surface((radio * 6, radio * 6), pygame.SRCALPHA)
    pygame.draw.circle(s, (*color, round(60 * f)), (radio * 3, radio * 3), radio * 3)
    pygame.draw.circle(s, (*color, round(230 * f)), (radio * 3, radio * 3), radio)
    return s


class Fondo:
    DURACION_FUNDIDO = 0.9

    def __init__(self, etapa=0, variante=0):
        self.etapa = etapa
        self.variante = variante
        self._anterior = (etapa, variante)
        self._mezcla = 1.0
        self._tiempo = 0.0
        azar = random.Random(3)
        self._nubes = [(azar.randrange(0, W), azar.randrange(40, 250), azar.randrange(40, 70), azar.uniform(5, 14))
                       for _ in range(7)]
        self._particulas = [[azar.uniform(0, W), azar.uniform(0, H), azar.uniform(0, 6.28), azar.uniform(0.6, 1.4)]
                            for _ in range(60)]
        self._temporal = pygame.Surface((W, H))

    @property
    def actual(self):
        return (self.etapa, self.variante)

    def cambiar_etapa(self, etapa, variante=0):
        """Pasa al paisaje de otra prueba (etapa y variante) con un fundido."""
        if (etapa, variante) == self.actual:
            return
        self._anterior = self.actual
        self.etapa, self.variante = etapa, variante
        self._mezcla = 0.0

    def actualizar(self, dt):
        self._tiempo += dt
        if self._mezcla < 1:
            self._mezcla = min(1.0, self._mezcla + dt / self.DURACION_FUNDIDO)
        _, vx, vy, _, _ = paisaje(*self.actual)["particulas"]
        for p in self._particulas:
            p[0] = (p[0] + vx * p[3] * dt + math.sin(self._tiempo * p[3] + p[2]) * 12 * dt) % W
            p[1] = (p[1] + vy * p[3] * dt) % H

    def dibujar(self, lienzo):
        if self._mezcla < 1:
            self._componer(lienzo, *self._anterior)
            self._componer(self._temporal, *self.actual)
            self._temporal.set_alpha(round(255 * suave(self._mezcla)))
            lienzo.blit(self._temporal, (0, 0))
        else:
            self._componer(lienzo, *self.actual)
        for franja, pos in _vineta():
            lienzo.blit(franja, pos)

    def _componer(self, destino, etapa, variante):
        d = paisaje(etapa, variante)
        destino.blit(_cielo(etapa, variante), (0, 0))
        color_nube, cantidad = d["nubes"]
        for x, y, r, v in self._nubes[:cantidad]:
            img = _nube(r, color_nube)
            px = (x + self._tiempo * v) % (W + img.get_width()) - img.get_width()
            destino.blit(img, (px, y))
        for i in range(3):
            _dibujar_capa(destino, etapa, i, round(self._tiempo * FORMAS[i][2]) % W, variante)
            if i < 2:   # niebla entre una capa y la siguiente
                destino.blit(_niebla(d["cielo"][1]), (0, FORMAS[i][0] + 30))
        color, _, _, cantidad, radio = d["particulas"]
        for x, y, fase, v in self._particulas[:cantidad]:
            nivel = round(3.5 + 3.5 * math.sin(self._tiempo * 2 * v + fase))
            destino.blit(_punto_brillante(radio, color, nivel), (x - radio * 3, y - radio * 3))
