"""Ventajas que se ganan al saltar una prueba."""
from enum import Enum


class Ventaja(Enum):
    # (nombre, descripción)
    MONEDAS = ("Bolsa de anillos", "+6 anillos ahora mismo")
    COMODIN_GRATIS = ("Regalo del camino", "Un comodín gratis en la próxima tienda")
    MANO_EXTRA = ("Paso ligero", "+1 mano en la próxima ronda")
    DESCARTE_EXTRA = ("Tiempo para pensar", "+2 descartes en la próxima ronda")
    REBAJA = ("Mercader amigo", "La próxima tienda cobra la mitad")

    def __init__(self, nombre, descripcion):
        self.nombre = nombre
        self.descripcion = descripcion
