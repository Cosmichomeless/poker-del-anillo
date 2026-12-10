"""Comodín que solo actúa en la última mano de la ronda."""
from .comodin import Comodin


class ComodinUltimaMano(Comodin):
    def __init__(self, nombre, descripcion, precio, sprite, mult_extra):
        super().__init__(nombre, descripcion, precio, sprite)
        self.mult_extra = mult_extra

    def aplicar(self, resultado):
        if resultado.manos_restantes == 1:
            resultado.multiplicador += self.mult_extra
