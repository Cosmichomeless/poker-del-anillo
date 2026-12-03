"""La tienda que aparece entre rondas: ofrece comodines al azar."""
import random

from . import config
from .catalogo_comodines import crear_catalogo


class Tienda:
    def __init__(self, azar=None):
        self._azar = azar or random.Random()
        self.ofertas = []
        self.precio_reroll = config.PRECIO_REROLL
        self.rebaja = False  # con rebaja, todo cuesta la mitad mientras dure esta tienda
        self.generar_ofertas()

    def generar_ofertas(self, regalo=False, rebaja=False):
        """Elige comodines distintos al azar para el escaparate.

        Con `regalo`, el primero sale gratis; con `rebaja`, todos valen la mitad.
        """
        self.rebaja = rebaja
        self.ofertas = self._azar.sample(crear_catalogo(), config.OFERTAS_TIENDA)
        self._aplicar_precios()
        if regalo:
            self.ofertas[0].precio = 0

    def _aplicar_precios(self):
        if self.rebaja:
            for oferta in self.ofertas:
                oferta.precio = max(1, oferta.precio // 2)

    def comprar(self, i):
        """Saca la oferta i del escaparate y la devuelve. El dinero lo controla la Partida."""
        if not 0 <= i < len(self.ofertas):
            raise IndexError(f"No hay oferta número {i}")
        return self.ofertas.pop(i)

    def reroll(self):
        """Cambia todo el escaparate por comodines nuevos (la rebaja se mantiene, el regalo no)."""
        self.generar_ofertas(rebaja=self.rebaja)
