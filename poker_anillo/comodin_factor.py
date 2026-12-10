"""Comodín que multiplica el multiplicador (cuanto más a la derecha, más rinde)."""
from .comodin import Comodin


class ComodinFactor(Comodin):
    def __init__(self, nombre, descripcion, precio, sprite, factor):
        super().__init__(nombre, descripcion, precio, sprite)
        self.factor = factor

    def aplicar(self, resultado):
        resultado.multiplicador *= self.factor
