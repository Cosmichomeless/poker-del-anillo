"""Comodín que suma al multiplicador por cada carta de un palo que puntúe."""
from .comodin import Comodin


class ComodinPalo(Comodin):
    def __init__(self, nombre, descripcion, precio, sprite, palo, mult_por_carta):
        super().__init__(nombre, descripcion, precio, sprite)
        self.palo = palo
        self.mult_por_carta = mult_por_carta

    def aplicar(self, resultado):
        coincidencias = sum(1 for carta in resultado.cartas_puntuan if carta.palo == self.palo)
        resultado.multiplicador += coincidencias * self.mult_por_carta
