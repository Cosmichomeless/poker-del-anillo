"""Comodín que suma al multiplicador según los anillos que se tengan ahorrados."""
from .comodin import Comodin


class ComodinAnillos(Comodin):
    def __init__(self, nombre, descripcion, precio, sprite, cada, maximo):
        super().__init__(nombre, descripcion, precio, sprite)
        self.cada = cada        # anillos que hacen falta para sumar 1
        self.maximo = maximo

    def aplicar(self, resultado):
        resultado.multiplicador += min(self.maximo, resultado.anillos // self.cada)
