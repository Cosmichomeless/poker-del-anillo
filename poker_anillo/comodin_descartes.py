"""Comodín que suma puntos por cada descarte que quede sin usar."""
from .comodin import Comodin


class ComodinDescartes(Comodin):
    def __init__(self, nombre, descripcion, precio, sprite, puntos_por_descarte):
        super().__init__(nombre, descripcion, precio, sprite)
        self.puntos_por_descarte = puntos_por_descarte

    def aplicar(self, resultado):
        resultado.puntos_base += self.puntos_por_descarte * resultado.descartes_restantes
