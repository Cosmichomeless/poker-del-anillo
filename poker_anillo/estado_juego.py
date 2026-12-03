"""Las pantallas por las que pasa el juego."""
from enum import Enum


class EstadoJuego(Enum):
    MENU = 1
    CAMINO = 2   # se elige jugar o saltar la prueba que toca
    RONDA = 3
    TIENDA = 4
    FIN_PARTIDA = 5
