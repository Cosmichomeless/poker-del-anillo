"""Guarda en un fichero la mejor partida: cuántas rondas se llegaron a superar."""
from . import config


class GestorRecord:
    def __init__(self, ruta=config.FICHERO_RECORD):
        self._ruta = ruta  # las pruebas pasan otra ruta para no tocar el récord real
        self.mejor_ronda = 0
        self.cargar()

    def cargar(self):
        try:
            valor = int(self._ruta.read_text().strip())
        except (OSError, ValueError):
            valor = 0  # no existe todavía o está mal escrito
        self.mejor_ronda = max(0, min(valor, config.RONDAS_PARA_GANAR))

    def guardar(self):
        try:
            self._ruta.write_text(str(self.mejor_ronda))
        except OSError:
            pass  # si no se puede escribir, el juego sigue igual

    def registrar(self, ronda):
        """Apunta las rondas superadas de una partida. Devuelve True si es un récord nuevo."""
        if ronda <= self.mejor_ronda:
            return False
        self.mejor_ronda = min(ronda, config.RONDAS_PARA_GANAR)
        self.guardar()
        return True
