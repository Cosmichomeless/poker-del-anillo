"""Tipos de mano de póker, de la más floja a la mejor, con su puntuación base."""
from enum import Enum


class TipoMano(Enum):
    # (nombre, puntos base, multiplicador)
    CARTA_ALTA = ("Carta alta", 4, 1)
    PAREJA = ("Pareja", 9, 2)
    DOBLE_PAREJA = ("Doble pareja", 15, 3)
    TRIO = ("Trío", 21, 3)
    ESCALERA = ("Escalera", 30, 4)
    COLOR = ("Color", 33, 4)
    FULL = ("Full", 40, 5)
    POKER = ("Póker", 55, 7)
    ESCALERA_COLOR = ("Escalera de color", 90, 9)

    def __init__(self, nombre, puntos_base, multiplicador):
        self.nombre = nombre
        self.puntos_base = puntos_base
        self.multiplicador = multiplicador
