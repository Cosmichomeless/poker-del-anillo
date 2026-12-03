"""Una ronda: hay que llegar al objetivo de puntos antes de quedarse sin manos."""
from . import config


class Ronda:
    def __init__(self, objetivo, manos=config.MANOS_POR_RONDA, descartes=config.DESCARTES_POR_RONDA, jefe=None):
        self.objetivo = objetivo
        self.jefe = jefe  # el Guardián de esta ronda, si lo hay
        self.puntos = 0
        self.manos_restantes = manos
        self.descartes_restantes = descartes

    def registrar_mano(self, puntos):
        """Apunta los puntos de una mano jugada y gasta una mano."""
        if self.manos_restantes <= 0:
            raise ValueError("No quedan manos en esta ronda")
        self.puntos += puntos
        self.manos_restantes -= 1

    def gastar_descarte(self):
        """Gasta un descarte. Devuelve False si ya no quedaban."""
        if self.descartes_restantes <= 0:
            return False
        self.descartes_restantes -= 1
        return True

    def superada(self):
        return self.puntos >= self.objetivo

    def sin_manos(self):
        return self.manos_restantes == 0
