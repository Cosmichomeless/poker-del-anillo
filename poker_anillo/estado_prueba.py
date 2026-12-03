"""En qué punto está una prueba del viaje."""
from enum import Enum


class EstadoPrueba(Enum):
    PENDIENTE = 1
    SUPERADA = 2
    SALTADA = 3
