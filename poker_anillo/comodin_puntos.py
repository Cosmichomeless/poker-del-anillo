"""Comodín que suma puntos base a cualquier mano."""
from .comodin import Comodin


class ComodinPuntos(Comodin):
    def __init__(self, nombre, descripcion, precio, sprite, puntos_extra):
        super().__init__(nombre, descripcion, precio, sprite)
        self.puntos_extra = puntos_extra

    def aplicar(self, resultado):
        resultado.puntos_base += self.puntos_extra
