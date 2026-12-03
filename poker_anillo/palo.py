"""Los cuatro bandos de la Tierra Media, que hacen de palos de la baraja."""
from enum import Enum


class Palo(Enum):
    ELFO = "Elfos"
    ENANO = "Enanos"
    HOBBIT = "Hobbits"
    ORCO = "Orcos"  # los ejércitos de Sauron

    @property
    def nombre(self):
        return self.value
