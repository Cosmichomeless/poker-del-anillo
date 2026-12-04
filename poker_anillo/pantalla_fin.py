"""Pantalla de final de partida: victoria o derrota."""
import math

import pygame

from . import config, estilo
from .boton import Boton
from .pantalla import Pantalla, entrada


class PantallaFin(Pantalla):
    def __init__(self, juego):
        super().__init__(juego)
        self.boton_otra = Boton((350, 500, 300, 56), "OTRA PARTIDA", "verde", 24)
        self.boton_menu = Boton((680, 500, 250, 56), "MENÚ", "violeta", 24)

    def al_entrar(self):
        super().al_entrar()
        if self.juego.victoria:
            self.juego.fondo.cambiar_etapa(len(config.ETAPAS) - 1, 0)
            self.efectos.confeti(110)
            self.agendar(1.2, lambda: self.efectos.confeti(70))
        else:
            self.efectos.ceniza(70)

    def gestionar_evento(self, evento):
        if self.tiempo < 0.6:
            return
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.boton_otra.contiene(evento.pos):
                self.boton_otra.pulsar()
                self.juego.nueva_partida()
            elif self.boton_menu.contiene(evento.pos):
                self.boton_menu.pulsar()
                self.juego.volver_al_menu()
        elif evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.juego.nueva_partida()
            elif evento.key == pygame.K_ESCAPE:
                self.juego.volver_al_menu()

    def actualizar(self, dt):
        super().actualizar(dt)
        if not self.juego.victoria and int(self.tiempo * 3) != int((self.tiempo - dt) * 3):
            self.efectos.ceniza(3)   # sigue cayendo ceniza mientras se mira

    def dibujar(self, lienzo):
        raton = self.juego.raton()
        juego = self.juego
        t = self.tiempo

        sube = entrada(t, 0.0, 0.8)
        panel = pygame.Rect(290, 110 + round((1 - sube) * -500), 700, 360)
        self._panel(lienzo, panel, radio=22, tono=estilo.PERGAMINO_CLARO)
        x, y = panel.centerx, panel.y
        if juego.victoria:
            self._texto(lienzo, "VICTORIA", (x, y + 66), 72, estilo.ORO, "centro", "titulo", sombra=estilo.TINTA_SUAVE)
            self._texto(lienzo, "El Anillo llega al Monte del Destino", (x, y + 124), 26, estilo.TINTA, "centro")
        else:
            etapa = config.ETAPAS[self.partida.etapa - 1]
            self._texto(lienzo, "DERROTA", (x, y + 66), 72, estilo.LACRE, "centro", "titulo")
            self._texto(lienzo, f"Tu viaje termina en {etapa}", (x, y + 124), 26, estilo.TINTA, "centro")

        self._texto(lienzo, f"Pruebas superadas: {juego.rondas_superadas} de {config.RONDAS_PARA_GANAR}",
                    (x, y + 190), 32, estilo.TINTA, "centro", negrita=True)
        if juego.nuevo_record:
            latido = 1 + 0.08 * math.sin(t * 6)
            self._texto(lienzo, "¡NUEVO RÉCORD!", (x, y + 252), round(40 * latido), estilo.ORO, "centro", "titulo",
                        sombra=estilo.TINTA_SUAVE)
        else:
            self._texto(lienzo, f"Mejor viaje: {juego.record.mejor_ronda} de {config.RONDAS_PARA_GANAR}", (x, y + 252),
                        24, estilo.TINTA_SUAVE, "centro")

        for boton, retraso in ((self.boton_otra, 0.7), (self.boton_menu, 0.85)):
            boton.rect.y = 500 + round((1 - entrada(t, retraso, 0.5)) * 220)
            boton.dibujar(lienzo, raton)
        self.efectos.dibujar(lienzo)
