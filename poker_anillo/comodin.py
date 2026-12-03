"""Clase base de los comodines: objetos que mejoran la puntuación de las manos."""
from abc import ABC, abstractmethod


class Comodin(ABC):
    def __init__(self, nombre, descripcion, precio, sprite):
        self.nombre = nombre
        self.descripcion = descripcion
        self.precio = precio
        self.sprite = sprite  # nombre del sprite en arte.py

    @abstractmethod
    def aplicar(self, resultado):
        """Modifica un ResultadoMano (sus puntos base o su multiplicador)."""
