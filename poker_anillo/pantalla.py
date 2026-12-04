"""Clase base de las pantallas del juego y utilidades de dibujo que comparten."""
from abc import ABC, abstractmethod

import math

import pygame

from . import estilo
from .animacion import limitar, rebote
from .arte import ALTO_COMODIN, ANCHO_COMODIN, Arte
from .particulas import Efectos


class Pantalla(ABC):
    def __init__(self, juego):
        self.juego = juego
        self.efectos = Efectos()
        self.tiempo = 0.0          # segundos desde que se entró en la pantalla
        self._agenda = []          # [segundos, función]: cosas que ocurren más tarde

    @property
    def partida(self):
        # siempre la partida actual del juego (cambia al empezar otra)
        return self.juego.partida

    def al_entrar(self):
        """Se llama cada vez que el juego pasa a esta pantalla."""
        self.tiempo = 0.0
        self._agenda.clear()
        self.efectos.limpiar()

    def agendar(self, segundos, accion):
        """Ejecuta `accion` dentro de `segundos` segundos (sirve para encadenar animaciones)."""
        self._agenda.append([segundos, accion])

    @abstractmethod
    def gestionar_evento(self, evento):
        """Reacciona a un evento de pygame (ratón o teclado)."""

    def actualizar(self, dt):
        """Avanza el reloj, las tareas agendadas y los efectos `dt` segundos."""
        self.tiempo += dt
        for tarea in list(self._agenda):
            tarea[0] -= dt
            if tarea[0] <= 0:
                if tarea in self._agenda:
                    self._agenda.remove(tarea)
                tarea[1]()
        self.efectos.actualizar(dt)

    @abstractmethod
    def dibujar(self, lienzo):
        """Dibuja la pantalla en el lienzo."""

    # ------------------------------------------------------------ utilidades de dibujo
    @staticmethod
    def _panel(lienzo, rect, **opciones):
        estilo.dibujar_papel(lienzo, rect, **opciones)

    @staticmethod
    def _texto(lienzo, txt, pos, tam=22, color=estilo.TINTA, ancla="centro", estilo_fuente="cuerpo", **opciones):
        return estilo.texto(lienzo, txt, pos, tam, color, estilo_fuente, ancla, **opciones)

    @staticmethod
    def _titulo(lienzo, txt, pos, tam=40, color=estilo.BLANCO, ancla="centro"):
        """Título con la tipografía clásica y sombra, pensado para ir sobre el paisaje."""
        return estilo.texto(lienzo, txt, pos, tam, color, "titulo", ancla, sombra=estilo.SOMBRA)

    @staticmethod
    def _oscurecer(lienzo, alfa):
        estilo.oscurecer_pantalla(lienzo, alfa)

    def _fila_comodines(self, lienzo, x, y, ancho, huecos, raton, separacion=12, ocultar=None, seleccion=None):
        """Dibuja los comodines del jugador y los huecos libres.

        Devuelve la posición del comodín que está bajo el ratón (o None). `ocultar` es la posición
        de un comodín que todavía no ha llegado a su sitio y no debe verse aún.
        """
        alto = round(ancho * ALTO_COMODIN / ANCHO_COMODIN)
        encima = None
        for i in range(huecos):
            rect = pygame.Rect(x + i * (ancho + separacion), y, ancho, alto)
            if i < len(self.partida.comodines):
                if i == ocultar:
                    continue
                sobre = rect.collidepoint(raton)
                sprite = Arte.sprite_comodin(self.partida.comodines[i].sprite, ancho)
                elegido = i == seleccion
                lienzo.blit(sprite, rect.move(0, -10 if elegido else -5 if sobre else 0))
                if elegido:   # marco dorado que late alrededor del comodín elegido
                    brillo = 3 + round(2 * (1 + math.sin(pygame.time.get_ticks() / 180)) / 2)
                    pygame.draw.rect(lienzo, estilo.ORO_CLARO, rect.move(0, -10).inflate(brillo, brillo), 3, border_radius=11)
                if sobre:
                    encima = i
            else:  # hueco libre: un recuadro de tinta discontinua
                self._hueco(lienzo, rect)
        return encima

    @staticmethod
    def _hueco(lienzo, rect):
        fondo = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(fondo, (*estilo.PERGAMINO, 70), fondo.get_rect(), border_radius=10)
        lienzo.blit(fondo, rect)
        pygame.draw.rect(lienzo, (*estilo.TINTA_SUAVE,), rect, 2, border_radius=10)

    def _info_comodin(self, lienzo, comodin, rect):
        """Cuadro con el nombre y la descripción de un comodín."""
        self._panel(lienzo, rect)
        self._texto(lienzo, comodin.nombre, (rect.x + 28, rect.y + 34), 26, estilo.LACRE, "izq", "titulo")
        for i, linea in enumerate(estilo.envolver(comodin.descripcion, 20, rect.w - 56)):
            self._texto(lienzo, linea, (rect.x + 28, rect.y + 70 + i * 26), 20, estilo.TINTA, "izq")


def entrada(tiempo, retraso=0.0, duracion=0.55):
    """Progreso (0 a 1, con un pequeño rebote) de una animación de entrada que empieza tras `retraso`."""
    return rebote(limitar((tiempo - retraso) / duracion))

