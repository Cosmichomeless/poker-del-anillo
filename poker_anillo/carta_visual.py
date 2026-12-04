"""Una carta de la mano en pantalla, con sus animaciones: reparto en arco, elevación, inclinación y vuelo."""
import math
from functools import lru_cache

import pygame

from .animacion import Seguidor, limitar
from .arte import ALTO_CARTA, ANCHO_CARTA, Arte
from .dibujo import Pincel

MAZO = (1186, 76)   # de aquí salen las cartas repartidas y aquí van al jugarse


@lru_cache(maxsize=1)
def _sombra():
    m = 12
    p = Pincel(ANCHO_CARTA + 2 * m, ALTO_CARTA + 2 * m)
    for i, a in enumerate((20, 18, 16, 14)):
        p.rect((m - 2 + i * 1.5, m - 2 + i * 1.5, ANCHO_CARTA + 4 - 3 * i, ALTO_CARTA + 4 - 3 * i), (0, 0, 0, a), radio=12)
    return p.resultado()


class CartaVisual(pygame.sprite.Sprite):
    ELEVACION = 34   # píxeles que sube una carta al elegirla

    def __init__(self, carta, x, y, entrada=False, retraso=0.0):
        super().__init__()
        self.carta = carta
        self.seleccionada = False
        self.encima = False                  # el ratón está sobre ella
        self.raton_x = None                  # posición horizontal del ratón, para inclinarse hacia él
        self.base = Arte.sprite_carta(carta)
        self.destino_x = float(x)
        self.destino_y = float(y)
        origen = MAZO if entrada else (x, y)
        self._x = Seguidor(origen[0], 9.0 if entrada else 11.0)
        self._y = Seguidor(origen[1], 9.0 if entrada else 11.0)
        self._elevacion = Seguidor(0.0, 18.0)
        self._raton = Seguidor(0.0, 16.0)
        self._inclinacion = Seguidor(0.0, 14.0)   # grados hacia los que se ladea al pasar el ratón
        self._opacidad = Seguidor(0.0 if entrada else 1.0, 14.0)
        self._latido = 0.0
        self._encogimiento = Seguidor(1.0, 9.0)   # escala extra para vuelos
        self.retraso = retraso if entrada else 0.0
        self._agenda = []                    # [segundos, función] pendientes
        self.vida = None                     # segundos hasta desaparecer, si se ha mandado salir
        self.muerta = False
        self.al_llegar = None                # función que se llama una vez al aterrizar tras un vuelo
        self._en_vuelo = entrada
        self._fase = (hash(carta) % 100) / 100 * 6.28
        self._tiempo = 0.0
        self._lejos = 0.0                    # distancia al destino, para el arco y el giro del reparto
        self.image = self.base
        self.rect = self.base.get_rect(center=origen)
        self.update(0.0)

    # ------------------------------------------------------------ colocación
    @property
    def zona(self):
        """Rectángulo en el que responde al ratón (el de la carta sin girar)."""
        return pygame.Rect(0, 0, ANCHO_CARTA, ALTO_CARTA).move(
            round(self._x.valor - ANCHO_CARTA / 2), round(self._y.valor - ALTO_CARTA / 2))

    def contiene(self, pos):
        return self.retraso <= 0 and self.zona.collidepoint(pos)

    def colocar(self, x, y=None):
        """Cambia el sitio de la mano en el que descansa la carta (se desliza hasta allí)."""
        self.destino_x = float(x)
        if y is not None:
            self.destino_y = float(y)

    def alternar_seleccion(self):
        self.seleccionada = not self.seleccionada

    def latir(self, fuerza=1.0):
        """Un pequeño salto de tamaño, para cuando la carta puntúa o aterriza."""
        self._latido = fuerza

    def volar_a(self, pos, rapidez=11.0, escala=1.0):
        """Manda la carta a otro punto de la pantalla, soltándola de la mano."""
        self.destino_x, self.destino_y = float(pos[0]), float(pos[1])
        self._x.rapidez = self._y.rapidez = rapidez
        self._encogimiento.objetivo = escala
        self.seleccionada = False
        self._en_vuelo = True

    def agendar(self, segundos, accion):
        self._agenda.append([segundos, accion])

    def morir_en(self, segundos):
        self.vida = segundos

    # ------------------------------------------------------------ animación
    def update(self, dt):
        self._tiempo += dt
        if self.retraso > 0:
            self.retraso -= dt
            self._opacidad.valor = 0.0
            return
        for tarea in list(self._agenda):
            tarea[0] -= dt
            if tarea[0] <= 0:
                self._agenda.remove(tarea)
                tarea[1]()
        if self.vida is not None:
            self.vida -= dt
            self._opacidad.objetivo = 0.0 if self.vida < 0.25 else 1.0
            if self.vida <= 0:
                self.muerta = True
        else:
            self._opacidad.objetivo = 1.0

        self._elevacion.objetivo = 1.0 if self.seleccionada else 0.0
        self._raton.objetivo = 1.0 if self.encima and not self.seleccionada else 0.0
        # al pasar el ratón la carta se ladea hacia el lado en el que está el puntero
        if self.encima and self.raton_x is not None:
            self._inclinacion.objetivo = limitar((self.raton_x - self._x.valor) / (ANCHO_CARTA / 2), -1, 1) * -7
        else:
            self._inclinacion.objetivo = 0.0
        elev = self._elevacion.actualizar(dt)
        sobre = self._raton.actualizar(dt)
        apart = self._opacidad.actualizar(dt)
        enc = self._encogimiento.actualizar(dt)
        inclinacion = self._inclinacion.actualizar(dt)
        self._latido = max(0.0, self._latido - dt * 3.5)

        self._x.objetivo = self.destino_x
        self._y.objetivo = self.destino_y
        falta_x = self.destino_x - self._x.actualizar(dt)
        falta_y = self.destino_y - self._y.actualizar(dt)
        self._lejos = math.hypot(falta_x, falta_y)
        if self._en_vuelo and self._lejos < 3:   # ha aterrizado: un pequeño rebote y se avisa
            self._en_vuelo = False
            self._latido = max(self._latido, 0.4)
            if self.al_llegar:
                accion, self.al_llegar = self.al_llegar, None
                accion()

        # en vuelo gira en la dirección del movimiento y describe un arco; en reposo respira
        angulo = limitar(-falta_x * 0.06, -24, 24) + inclinacion + 2.2 * elev * (1 if self._fase % 2 < 1 else -1)
        arco = -min(70.0, self._lejos * 0.22) if self._en_vuelo else 0.0
        respiracion = 0.0
        if not self._en_vuelo and not self.seleccionada:
            respiracion = math.sin(self._tiempo * 1.7 + self._fase) * 2.2
            angulo += math.sin(self._tiempo * 1.1 + self._fase) * 0.5
        escala = (1 + 0.06 * sobre + 0.05 * elev + 0.22 * self._latido) * enc
        y = self._y.valor - self.ELEVACION * elev - 12 * sobre + arco + respiracion
        img = self.base
        if abs(angulo) > 0.3 or abs(escala - 1) > 0.004:
            img = pygame.transform.rotozoom(self.base, angulo, escala)
        self.image = img
        self.image.set_alpha(round(255 * limitar(apart)))
        self.rect = img.get_rect(center=(self._x.valor, y))
        # la sombra acompaña a la carta, algo más separada cuanto más alta está
        self._sombra_desplazamiento = 7 + 10 * max(elev, sobre) + min(26, self._lejos * 0.1) - 0.55 * self.ELEVACION * elev + arco

    def dibujar(self, lienzo):
        if self.retraso > 0 or self._opacidad.valor < 0.02:
            return
        sombra = _sombra()
        sombra.set_alpha(round(255 * limitar(self._opacidad.valor) * (0.6 if self._en_vuelo else 1.0)))
        lienzo.blit(sombra, (self.rect.centerx - sombra.get_width() // 2 + 4,
                             self._y.valor - sombra.get_height() // 2 + self._sombra_desplazamiento))
        lienzo.blit(self.image, self.rect)
