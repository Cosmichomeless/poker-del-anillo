"""Una carta de la baraja: rango (2 a 14, donde 14 es el As) y palo."""
from dataclasses import dataclass

from .palo import Palo

RANGO_MIN = 2
RANGO_MAX = 14  # el As

_ETIQUETAS = {11: "J", 12: "Q", 13: "K", 14: "A"}


@dataclass(frozen=True)
class Carta:
    rango: int
    palo: Palo

    def __post_init__(self):
        if not RANGO_MIN <= self.rango <= RANGO_MAX:
            raise ValueError(f"El rango debe estar entre {RANGO_MIN} y {RANGO_MAX}, no {self.rango}")

    @property
    def etiqueta(self):
        """Lo que se escribe en la carta: 2..10, J, Q, K o A."""
        return _ETIQUETAS.get(self.rango, str(self.rango))

    def puntos(self):
        """Puntos que suma la carta al puntuar: su número, 10 las figuras y 11 el As."""
        if self.rango == RANGO_MAX:
            return 11
        return min(self.rango, 10)

    def nombre(self):
        return f"{self.etiqueta} de {self.palo.nombre}"
