"""Bucle principal del juego y cambio entre pantallas."""
import math

import pygame

from . import config, estilo
from .ayuda import Ayuda
from .estado_juego import EstadoJuego
from .fondo import Fondo
from .gestor_record import GestorRecord
from .pantalla_camino import PantallaCamino
from .pantalla_fin import PantallaFin
from .pantalla_menu import PantallaMenu
from .pantalla_ronda import PantallaRonda
from .pantalla_tienda import PantallaTienda
from .partida import Partida

DURACION_FUNDIDO = 0.55   # lo que tarda la cortina de cuero en retirarse


class Juego:
    def __init__(self, ruta_record=None):
        pygame.init()
        pygame.display.set_caption(config.TITULO)
        tam = (config.ANCHO, config.ALTO)
        try:
            # SCALED ajusta la ventana a la pantalla y traduce el ratón a las coordenadas del juego
            self.lienzo = pygame.display.set_mode(tam, pygame.SCALED)
        except pygame.error:
            self.lienzo = pygame.display.set_mode(tam)
        self.reloj = pygame.time.Clock()
        self.ejecutando = True
        self.record = GestorRecord(ruta_record or config.FICHERO_RECORD)
        self.partida = Partida()
        self.fondo = Fondo()
        # resultado de la última partida, para la pantalla final
        self.victoria = False
        self.rondas_superadas = 0
        self.nuevo_record = False
        self._fundido = 0.0   # 1 recién cambiada la pantalla (tapada por la cortina) y baja hasta 0
        self._sacudida = 0.0  # amplitud de la sacudida de pantalla, que se apaga sola
        self._escena = pygame.Surface(tam)   # donde se dibuja mientras la pantalla tiembla
        self.pantallas = {
            EstadoJuego.MENU: PantallaMenu(self),
            EstadoJuego.CAMINO: PantallaCamino(self),
            EstadoJuego.RONDA: PantallaRonda(self),
            EstadoJuego.TIENDA: PantallaTienda(self),
            EstadoJuego.FIN_PARTIDA: PantallaFin(self),
        }
        self.ayuda = Ayuda(self)   # se abre encima de la pantalla que haya
        self.estado = EstadoJuego.MENU
        self.pantallas[self.estado].al_entrar()

    def ejecutar(self):
        while self.ejecutando:
            # limitamos dt para que un tirón no haga saltar las animaciones
            dt = min(self.reloj.tick(config.FPS) / 1000, 0.05)
            self._gestionar_eventos()
            self._actualizar(dt)
            self._dibujar()
        pygame.quit()

    # ------------------------------------------------------------ estados
    def cambiar_estado(self, estado):
        self.estado = estado
        self._fundido = 1.0
        self.pantallas[estado].al_entrar()

    def nueva_partida(self):
        self.partida = Partida()
        self.cambiar_estado(EstadoJuego.CAMINO)

    def volver_al_menu(self):
        self.cambiar_estado(EstadoJuego.MENU)

    def terminar_partida(self, victoria):
        """Apunta el resultado (y el récord) y pasa a la pantalla final."""
        self.victoria = victoria
        self.rondas_superadas = self.partida.pruebas_superadas() + (1 if victoria else 0)
        self.nuevo_record = self.record.registrar(self.rondas_superadas)
        self.cambiar_estado(EstadoJuego.FIN_PARTIDA)

    def salir(self):
        self.ejecutando = False

    def sacudir(self, amplitud):
        """Hace temblar toda la pantalla (para los golpes de puntuación). Se suma a la que hubiera."""
        self._sacudida = min(18.0, max(self._sacudida, amplitud))

    # ------------------------------------------------------------ ratón
    @staticmethod
    def raton():
        """Posición del ratón. Con la ventana SCALED ya viene en las coordenadas del juego (1280x720)."""
        return pygame.mouse.get_pos()

    # ------------------------------------------------------------ bucle
    def _gestionar_eventos(self):
        for evento in pygame.event.get():
            self.gestionar(evento)

    def gestionar(self, evento):
        """Reparte un evento: a la ayuda si está abierta y, si no, a la pantalla actual."""
        if evento.type == pygame.QUIT:
            self.salir()
        elif self.ayuda.visible:
            self.ayuda.gestionar_evento(evento)
        elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_h:
            self.ayuda.abrir()
        else:
            self.pantallas[self.estado].gestionar_evento(evento)

    def _actualizar(self, dt):
        self.fondo.actualizar(dt)
        if self.ayuda.visible:   # con la ayuda abierta el juego queda en pausa
            self.ayuda.actualizar(dt)
        else:
            self.pantallas[self.estado].actualizar(dt)
        self._fundido = max(0.0, self._fundido - dt / DURACION_FUNDIDO)
        self._sacudida = max(0.0, self._sacudida - dt * 40)

    def _dibujar(self):
        temblando = self._sacudida > 0.5
        destino = self._escena if temblando else self.lienzo
        self.fondo.dibujar(destino)
        self.pantallas[self.estado].dibujar(destino)
        if self.ayuda.visible:
            self.ayuda.dibujar(destino)
        if self._fundido > 0:
            self._cortina(destino)
        if temblando:
            a = self._sacudida
            self.lienzo.blit(destino, (round(math.sin(self._reloj_vibracion() * 61) * a), round(math.cos(self._reloj_vibracion() * 47) * a)))
        pygame.display.flip()

    @staticmethod
    def _reloj_vibracion():
        return pygame.time.get_ticks() / 1000

    def _cortina(self, destino):
        """Cortina de cuero con un filete de oro que se retira hacia la derecha, descubriendo la pantalla nueva."""
        progreso = 1 - self._fundido
        borde = config.ANCHO * (progreso ** 0.8)   # sale de la izquierda y acelera
        inclinacion = 90
        puntos = [(borde + inclinacion, 0), (config.ANCHO + inclinacion * 2, 0), (config.ANCHO + inclinacion * 2, config.ALTO),
                  (borde - inclinacion, config.ALTO)]
        pygame.draw.polygon(destino, estilo.CUERO_OSCURO, puntos)
        pygame.draw.polygon(destino, estilo.CUERO, [(borde + inclinacion + 26, 0), (config.ANCHO + inclinacion * 2, 0),
                                                    (config.ANCHO + inclinacion * 2, config.ALTO), (borde - inclinacion + 26, config.ALTO)])
        pygame.draw.line(destino, estilo.ORO_CLARO, (borde + inclinacion + 14, 0), (borde - inclinacion + 14, config.ALTO), 4)
        pygame.draw.line(destino, estilo.ORO, (borde + inclinacion + 26, 0), (borde - inclinacion + 26, config.ALTO), 2)
