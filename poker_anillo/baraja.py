"""La baraja de 52 cartas con su pila de descartes."""
import random

from .carta import RANGO_MAX, RANGO_MIN, Carta
from .palo import Palo


class Baraja:
    def __init__(self, azar=None):
        # se puede pasar un random.Random con semilla para que las pruebas sean repetibles
        self._azar = azar or random.Random()
        self.cartas = []
        self.descartes = []
        self.reiniciar()

    def reiniciar(self):
        """Vuelve a juntar las 52 cartas y las baraja."""
        self.cartas = [Carta(rango, palo) for palo in Palo for rango in range(RANGO_MIN, RANGO_MAX + 1)]
        self.descartes = []
        self.barajar()

    def barajar(self):
        self._azar.shuffle(self.cartas)

    def robar(self, n):
        """Roba n cartas. Si se acaba el mazo, baraja los descartes y sigue robando."""
        robadas = []
        while len(robadas) < n:
            if not self.cartas:
                if not self.descartes:
                    break  # no queda ninguna carta en todo el juego
                self.cartas, self.descartes = self.descartes, []
                self.barajar()
            robadas.append(self.cartas.pop())
        return robadas

    def descartar(self, cartas):
        """Manda cartas a la pila de descartes (se reutilizan cuando se acaba el mazo)."""
        self.descartes.extend(cartas)
