"""Pantalla de inicio."""
import math

import pygame

from . import config, estilo
from .arte import Arte
from .boton import Boton
from .pantalla import Pantalla, entrada
from .palo import Palo


class PantallaMenu(Pantalla):
    def __init__(self, juego):
        super().__init__(juego)
        self.boton_jugar = Boton((540, 470, 200, 52), "JUGAR", "verde", 26)
        self.boton_ayuda = Boton((415, 540, 220, 52), "CÓMO JUGAR", "violeta", 22)
        self.boton_salir = Boton((645, 540, 220, 52), "SALIR", "rojo", 22)
        self._brillo = 0.0

    def al_entrar(self):
        super().al_entrar()
        self.juego.fondo.cambiar_etapa(0, 0)

    def gestionar_evento(self, evento):
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = evento.pos
            if self.boton_jugar.contiene(pos):
                self.boton_jugar.pulsar()
                self.juego.nueva_partida()
            elif self.boton_ayuda.contiene(pos):
                self.boton_ayuda.pulsar()
                self.juego.ayuda.abrir()
            elif self.boton_salir.contiene(pos):
                self.boton_salir.pulsar()
                self.juego.salir()
        elif evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.juego.nueva_partida()
            elif evento.key == pygame.K_ESCAPE:
                self.juego.salir()

    def actualizar(self, dt):
        super().actualizar(dt)
        # de vez en cuando el Anillo suelta unas chispas doradas
        self._brillo += dt
        if self._brillo > 0.35:
            self._brillo = 0
            a = self.tiempo * 1.3
            self.efectos.chispas((640 + math.cos(a) * 60, 330 + math.sin(a) * 60), 2, velocidad=70, vida=1.0, radio=2,
                                 gravedad=-30)

    def dibujar(self, lienzo):
        raton = self.juego.raton()
        t = self.tiempo

        # título: cae desde arriba con un rebote
        caida = entrada(t, 0.1, 0.8)
        y_titulo = -140 + (120 + 140) * caida
        self._panel(lienzo, (240, y_titulo - 62, 800, 124), radio=20)
        self._texto(lienzo, "PÓKER DEL ANILLO", (640, y_titulo - 8), 66, estilo.LACRE, "centro", "titulo")
        self._texto(lienzo, "un viaje de cuatro etapas por la Tierra Media", (640, y_titulo + 40), 24,
                    estilo.TINTA_SUAVE, "centro")

        # el Anillo flota y los cuatro bandos giran a su alrededor
        flota = math.sin(t * 1.8) * 8
        centro = (640, 330 + flota)
        halo = pygame.Surface((360, 360), pygame.SRCALPHA)
        for k in range(10, 0, -1):
            pygame.draw.circle(halo, (*estilo.ORO_CLARO, 9), (180, 180), 40 + k * 15)
        lienzo.blit(halo, halo.get_rect(center=centro))
        anillo = Arte.sprite_anillo(130)
        lienzo.blit(anillo, anillo.get_rect(center=centro))
        aparece = entrada(t, 0.6, 0.8)
        for i, palo in enumerate(Palo):
            angulo = t * 0.7 + i * math.pi / 2
            radio = 190 * aparece
            emblema = Arte.sprite_palo(palo, 84)
            pos = (centro[0] + math.cos(angulo) * radio * 1.15, centro[1] + math.sin(angulo) * radio * 0.55)
            self._moneda(lienzo, emblema, pos)

        # botones: aparecen con un pequeño retraso cada uno
        for boton, retraso, destino in ((self.boton_jugar, 0.9, 470), (self.boton_ayuda, 1.0, 540),
                                        (self.boton_salir, 1.1, 540)):
            boton.rect.y = destino + round((1 - entrada(t, retraso, 0.5)) * 160)
            boton.dibujar(lienzo, raton)

        mejor = self.juego.record.mejor_ronda
        if mejor:
            self._texto(lienzo, f"Mejor viaje: {mejor} de {config.RONDAS_PARA_GANAR} pruebas superadas",
                        (640, 628), 22, estilo.BLANCO, "centro", sombra=estilo.SOMBRA)
        self._texto(lienzo, "Ratón o Enter para empezar · H para la ayuda · Esc para salir", (640, 686), 18, estilo.PERGAMINO,
                    "centro", sombra=estilo.SOMBRA)
        self.efectos.dibujar(lienzo)

    @staticmethod
    def _moneda(lienzo, emblema, pos):
        """Emblema de un palo sobre un disco de pergamino."""
        disco = pygame.Surface((110, 110), pygame.SRCALPHA)
        pygame.draw.circle(disco, (*estilo.PERGAMINO_CLARO, 235), (55, 55), 52)
        pygame.draw.circle(disco, estilo.TINTA, (55, 55), 52, 3)
        pygame.draw.circle(disco, (*estilo.ORO, 200), (55, 55), 46, 1)
        lienzo.blit(disco, disco.get_rect(center=pos))
        lienzo.blit(emblema, emblema.get_rect(center=pos))
