"""Comodín que ayuda contra los Guardianes."""
from .comodin import Comodin


class ComodinGuardian(Comodin):
    def __init__(self, nombre, descripcion, precio, sprite, mult_extra):
        super().__init__(nombre, descripcion, precio, sprite)
        self.mult_extra = mult_extra

    def aplicar(self, resultado):
        if resultado.contra_guardian:
            resultado.multiplicador += self.mult_extra
