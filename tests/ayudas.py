"""Funciones pequeñas para escribir las pruebas con manos legibles."""
from poker_anillo.carta import Carta
from poker_anillo.palo import Palo

_RANGOS = {"J": 11, "Q": 12, "K": 13, "A": 14}
_PALOS = {"E": Palo.ELFO, "N": Palo.ENANO, "H": Palo.HOBBIT, "B": Palo.ORCO}


def mano(texto):
    """Convierte '10E KN 2H' en cartas: rango seguido de la inicial del palo (E elfo, N enano, H hobbit, B orco, de Barad-dûr)."""
    cartas = []
    for trozo in texto.split():
        rango, palo = trozo[:-1], trozo[-1]
        cartas.append(Carta(_RANGOS.get(rango) or int(rango), _PALOS[palo]))
    return cartas
