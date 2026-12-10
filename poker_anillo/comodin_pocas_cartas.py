"""Comodín que premia jugar pocas cartas."""
from .comodin import Comodin


class ComodinPocasCartas(Comodin):
    def __init__(self, nombre, descripcion, precio, sprite, max_cartas, mult_extra):
        super().__init__(nombre, descripcion, precio, sprite)
        self.max_cartas = max_cartas
        self.mult_extra = mult_extra

    def aplicar(self, resultado):
        if resultado.num_cartas <= self.max_cartas:
            resultado.multiplicador += self.mult_extra
