"""Una prueba del viaje: lo que hay que superar en una ronda (o saltarse)."""
from . import config
from .estado_prueba import EstadoPrueba
from .jefe import crear_jefes
from .tipo_prueba import TipoPrueba
from .ventaja import Ventaja


class Prueba:
    def __init__(self, etapa, tipo, objetivo, jefe=None, ventaja=None):
        self.etapa = etapa          # 1 a 4
        self.tipo = tipo
        self.objetivo = objetivo
        self.jefe = jefe            # solo los Guardianes
        self.ventaja = ventaja      # lo que da saltarla (solo las que se pueden saltar)
        self.estado = EstadoPrueba.PENDIENTE

    @property
    def nombre(self):
        return self.jefe.nombre if self.jefe else self.tipo.nombre

    @property
    def recompensa(self):
        return self.tipo.recompensa

    def puede_saltarse(self):
        return self.tipo.se_puede_saltar


def crear_pruebas(azar):
    """Las pruebas de toda la partida: en cada etapa Senda, Travesía y Guardián."""
    jefes = crear_jefes()
    pruebas = []
    for etapa in range(1, len(config.ETAPAS) + 1):
        for tipo in TipoPrueba:
            jefe = jefes[etapa - 1] if tipo == TipoPrueba.GUARDIAN else None
            ventaja = azar.choice(list(Ventaja)) if tipo.se_puede_saltar else None
            pruebas.append(Prueba(etapa, tipo, config.OBJETIVOS[len(pruebas)], jefe, ventaja))
    return pruebas
