"""Los Guardianes: la prueba final de cada etapa, con una regla especial que cambia cómo se juega."""
from .palo import Palo


class Jefe:
    def __init__(self, nombre, descripcion, descartes_menos=0, manos_menos=0, max_cartas=None, palo_anulado=None):
        self.nombre = nombre
        self.descripcion = descripcion
        self.descartes_menos = descartes_menos  # descartes que le quita a la ronda
        self.manos_menos = manos_menos          # manos que le quita a la ronda
        self.max_cartas = max_cartas            # máximo de cartas por jugada (None = lo normal)
        self.palo_anulado = palo_anulado        # las cartas de este palo no puntúan


def crear_jefes():
    """Un Guardián por etapa, en el orden del viaje."""
    return [
        Jefe("Jinete Negro", "Tienes un descarte menos", descartes_menos=1),
        Jefe("Balrog", "Las cartas de Enanos no puntúan", palo_anulado=Palo.ENANO),
        Jefe("Rey Brujo", "Solo puedes jugar 3 cartas", max_cartas=3),
        Jefe("Gollum", "Tienes una mano y un descarte menos", manos_menos=1, descartes_menos=1),
    ]
