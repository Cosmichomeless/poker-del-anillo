"""Las tres pruebas de cada etapa del viaje."""
from enum import Enum


class TipoPrueba(Enum):
    # (nombre, se puede saltar, anillos de recompensa)
    SENDA = ("Senda", True, 3)
    TRAVESIA = ("Travesía", True, 4)
    GUARDIAN = ("Guardián", False, 6)

    def __init__(self, nombre, se_puede_saltar, recompensa):
        self.nombre = nombre
        self.se_puede_saltar = se_puede_saltar
        self.recompensa = recompensa
