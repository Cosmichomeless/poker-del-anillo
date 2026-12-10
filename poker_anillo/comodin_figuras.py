"""Comodín que suma puntos por cada figura (J, Q o K) que puntúe."""
from .comodin import Comodin


class ComodinFiguras(Comodin):
    def __init__(self, nombre, descripcion, precio, sprite, puntos_por_figura):
        super().__init__(nombre, descripcion, precio, sprite)
        self.puntos_por_figura = puntos_por_figura

    def aplicar(self, resultado):
        figuras = sum(1 for carta in resultado.cartas_puntuan if 11 <= carta.rango <= 13)
        resultado.puntos_base += figuras * self.puntos_por_figura
