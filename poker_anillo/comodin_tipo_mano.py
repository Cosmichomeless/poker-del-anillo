"""Comodín que suma al multiplicador cuando la mano es de un tipo concreto."""
from .comodin import Comodin


class ComodinTipoMano(Comodin):
    def __init__(self, nombre, descripcion, precio, sprite, tipo, mult_extra):
        super().__init__(nombre, descripcion, precio, sprite)
        self.tipo = tipo
        self.mult_extra = mult_extra

    def aplicar(self, resultado):
        if resultado.tipo == self.tipo:
            resultado.multiplicador += self.mult_extra
