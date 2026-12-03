"""Comodín que suma al multiplicador de cualquier mano."""
from .comodin import Comodin


class ComodinMultiplicador(Comodin):
    def __init__(self, nombre, descripcion, precio, sprite, mult_extra):
        super().__init__(nombre, descripcion, precio, sprite)
        self.mult_extra = mult_extra

    def aplicar(self, resultado):
        resultado.multiplicador += self.mult_extra
