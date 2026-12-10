"""Una partida completa: el camino de pruebas, la mano de cartas, los comodines, el dinero y la tienda."""
import random

from . import config
from .baraja import Baraja
from .catalogo_cantos import canto_de
from .estado_prueba import EstadoPrueba
from .evaluador_manos import EvaluadorManos
from .prueba import crear_pruebas
from .ronda import Ronda
from .tienda import Tienda
from .ventaja import Ventaja


class Partida:
    def __init__(self, azar=None):
        azar = azar or random.Random()  # con semilla, las pruebas salen siempre igual
        self.baraja = Baraja(azar)
        self.tienda = Tienda(azar)
        self.pruebas = crear_pruebas(azar)
        self.indice_prueba = 0       # la prueba que toca ahora (se elige jugarla o saltarla)
        self.comodines = []
        self.niveles = {}            # TipoMano -> cantos aprendidos para esa mano
        self.dinero = config.DINERO_INICIAL
        self.mano = []
        self.seleccionadas = set()   # posiciones de las cartas elegidas dentro de la mano
        self.ronda = None            # solo existe mientras se juega una prueba
        # ventajas ganadas al saltar pruebas, que se gastan más adelante
        self.manos_extra = 0
        self.descartes_extra = 0
        self.regalo_pendiente = False
        self.rebaja_pendiente = False

    # ------------------------------------------------------------ el camino
    @property
    def prueba_actual(self):
        return self.pruebas[self.indice_prueba]

    @property
    def num_ronda(self):
        """Número de la prueba actual, empezando en 1."""
        return self.indice_prueba + 1

    @property
    def etapa(self):
        return self.prueba_actual.etapa

    @property
    def variante(self):
        """Posición de la prueba actual dentro de su etapa (0 Senda, 1 Travesía, 2 Guardián): decide el paisaje."""
        return self.indice_prueba % config.PRUEBAS_POR_ETAPA

    def paisaje(self):
        """(etapa, variante) del fondo que corresponde a la prueba actual, empezando las etapas en 0."""
        return (self.etapa - 1, self.variante)

    def pruebas_de_la_etapa(self):
        """Las tres pruebas de la etapa en la que se está."""
        return [pr for pr in self.pruebas if pr.etapa == self.etapa]

    def pruebas_superadas(self):
        """Cuántas pruebas se han superado (las saltadas no cuentan)."""
        return sum(1 for pr in self.pruebas if pr.estado == EstadoPrueba.SUPERADA)

    def max_cartas_jugadas(self):
        """Cartas que se pueden jugar a la vez; algún Guardián lo limita."""
        jefe = self.ronda.jefe if self.ronda else None
        if jefe and jefe.max_cartas:
            return min(config.MAX_CARTAS_JUGADAS, jefe.max_cartas)
        return config.MAX_CARTAS_JUGADAS

    def saltar_prueba(self):
        """Salta la prueba actual y se queda con su ventaja. Devuelve la ventaja ganada."""
        prueba = self.prueba_actual
        if not prueba.puede_saltarse():
            raise RuntimeError("Esta prueba no se puede saltar")
        ventaja = prueba.ventaja
        if ventaja == Ventaja.MONEDAS:
            self.dinero += config.MONEDAS_VENTAJA
        elif ventaja == Ventaja.COMODIN_GRATIS:
            self.regalo_pendiente = True
        elif ventaja == Ventaja.MANO_EXTRA:
            self.manos_extra += 1
        elif ventaja == Ventaja.DESCARTE_EXTRA:
            self.descartes_extra += 2
        elif ventaja == Ventaja.REBAJA:
            self.rebaja_pendiente = True
        prueba.estado = EstadoPrueba.SALTADA
        self.indice_prueba += 1
        return ventaja

    # ------------------------------------------------------------ rondas
    def iniciar_ronda(self):
        """Empieza la prueba actual con la baraja completa y una mano nueva."""
        prueba = self.prueba_actual
        jefe = prueba.jefe
        manos = config.MANOS_POR_RONDA + self.manos_extra - (jefe.manos_menos if jefe else 0)
        descartes = config.DESCARTES_POR_RONDA + self.descartes_extra - (jefe.descartes_menos if jefe else 0)
        self.manos_extra = 0
        self.descartes_extra = 0
        self.ronda = Ronda(prueba.objetivo, max(1, manos), max(0, descartes), jefe)
        self.baraja.reiniciar()
        self.mano = []
        self.seleccionadas.clear()
        self.robar_cartas()

    def ronda_terminada(self):
        """La ronda acaba al llegar al objetivo o al quedarse sin manos."""
        return self.ronda.superada() or self.ronda.sin_manos()

    def ha_ganado(self):
        return (self.ronda is not None and self.indice_prueba == len(self.pruebas) - 1
                and self.ronda.superada())

    def ha_perdido(self):
        return self.ronda is not None and self.ronda.sin_manos() and not self.ronda.superada()

    # ------------------------------------------------------------ cartas
    def robar_cartas(self):
        """Rellena la mano hasta las cartas que marcan las reglas y la ordena de mayor a menor."""
        faltan = config.CARTAS_EN_MANO - len(self.mano)
        if faltan > 0:
            self.mano.extend(self.baraja.robar(faltan))
        # solo se ordena cuando no hay nada seleccionado, porque la selección va por posiciones
        self.mano.sort(key=lambda c: (-c.rango, c.palo.name))

    def alternar_seleccion(self, i):
        """Marca o desmarca la carta i. Devuelve False si no se pudo (ya hay 5 elegidas)."""
        if not 0 <= i < len(self.mano):
            raise IndexError(f"No hay carta en la posición {i}")
        if i in self.seleccionadas:
            self.seleccionadas.remove(i)
            return True
        if len(self.seleccionadas) >= self.max_cartas_jugadas():
            return False
        self.seleccionadas.add(i)
        return True

    def jugar_mano(self):
        """Juega las cartas seleccionadas, aplica los comodines y apunta los puntos."""
        self._exigir_ronda_activa()
        resultado = self.evaluar_seleccion()
        if resultado is None:
            raise ValueError("Elige al menos una carta")
        cartas = self._cartas_seleccionadas()
        self.ronda.registrar_mano(resultado.total())
        self._retirar_seleccion(cartas)
        if not self.ronda_terminada():
            self.robar_cartas()
        return resultado

    def evaluar_seleccion(self):
        """Puntuación que daría la selección actual (con los comodines), o None si no hay nada elegido.

        No cambia nada de la partida: sirve para enseñar la vista previa antes de jugar.
        """
        cartas = self._cartas_seleccionadas()
        if not cartas:
            return None
        resultado = EvaluadorManos.evaluar(cartas)
        jefe = self.ronda.jefe
        if jefe and jefe.palo_anulado:
            resultado.anular_palo(jefe.palo_anulado)
        aprendidos = self.niveles.get(resultado.tipo, 0)
        if aprendidos:
            canto = canto_de(resultado.tipo)
            resultado.subir_nivel(aprendidos, canto.puntos, canto.mult)
        resultado.anotar_contexto(len(cartas), self.dinero, self.ronda.manos_restantes,
                                  self.ronda.descartes_restantes, jefe is not None)
        for comodin in self.comodines:
            comodin.aplicar(resultado)
        return resultado

    def descartar(self):
        """Cambia las cartas seleccionadas por otras nuevas. Devuelve False si no se pudo."""
        self._exigir_ronda_activa()
        cartas = self._cartas_seleccionadas()
        if not cartas or not self.ronda.gastar_descarte():
            return False
        self._retirar_seleccion(cartas)
        self.robar_cartas()
        return True

    # ------------------------------------------------------------ tienda
    def pasar_a_tienda(self):
        """Cobra la recompensa de la prueba, pasa a la siguiente y renueva la tienda.

        Devuelve el dinero ganado.
        """
        if not self.ronda.superada():
            raise RuntimeError("Primero hay que superar la ronda")
        if self.ha_ganado():
            raise RuntimeError("Era la última ronda: la partida está ganada")
        recompensa = self.recompensa_ronda()
        self.dinero += recompensa
        self.prueba_actual.estado = EstadoPrueba.SUPERADA
        self.indice_prueba += 1
        self.ronda = None  # la prueba ya está hecha
        self.tienda.generar_ofertas(regalo=self.regalo_pendiente, rebaja=self.rebaja_pendiente)
        self.regalo_pendiente = False
        self.rebaja_pendiente = False
        return recompensa

    def recompensa_ronda(self):
        """Anillos que da la prueba actual al superarla (con las manos que sobran)."""
        return self.prueba_actual.recompensa + self.ronda.manos_restantes * config.RECOMPENSA_POR_MANO

    def valor_venta(self, i):
        """Anillos que se reciben al vender el comodín i: la mitad de lo que cuesta, con un mínimo de 1."""
        return max(1, self.comodines[i].precio // 2)

    def vender_comodin(self, i):
        """Borra el comodín i de la colección y paga su valor de venta. Devuelve los anillos recibidos."""
        if not 0 <= i < len(self.comodines):
            raise IndexError("No hay ningún comodín en ese hueco")
        monedas = self.valor_venta(i)
        del self.comodines[i]
        self.dinero += monedas
        return monedas

    def comprar_comodin(self, i):
        """Compra la oferta i si hay dinero y hueco. Devuelve si se pudo comprar."""
        if not 0 <= i < len(self.tienda.ofertas):
            return False
        oferta = self.tienda.ofertas[i]
        if len(self.comodines) >= config.MAX_COMODINES or self.dinero < oferta.precio:
            return False
        self.dinero -= oferta.precio
        self.comodines.append(self.tienda.comprar(i))
        return True

    def nivel_de(self, tipo):
        """Nivel de un tipo de mano: 1 sin cantos, y uno más por cada canto aprendido."""
        return 1 + self.niveles.get(tipo, 0)

    def valores_de(self, tipo):
        """(puntos base, multiplicador) de un tipo de mano con el nivel que tiene ahora."""
        aprendidos = self.niveles.get(tipo, 0)
        canto = canto_de(tipo)
        return (tipo.puntos_base + aprendidos * canto.puntos, tipo.multiplicador + aprendidos * canto.mult)

    def comprar_canto(self):
        """Compra el canto de la tienda si hay dinero. Devuelve el canto aprendido, o None."""
        canto = self.tienda.canto
        if canto is None or self.dinero < canto.precio:
            return None
        self.dinero -= canto.precio
        self.tienda.comprar_canto()
        self.niveles[canto.tipo] = self.niveles.get(canto.tipo, 0) + 1
        return canto

    def reroll_tienda(self):
        """Paga por cambiar el escaparate. Devuelve si se pudo."""
        if self.dinero < self.tienda.precio_reroll:
            return False
        self.dinero -= self.tienda.precio_reroll
        self.tienda.reroll()
        return True

    # ------------------------------------------------------------ internos
    def _exigir_ronda_activa(self):
        if self.ronda_terminada():
            raise RuntimeError("La ronda ya ha terminado")

    def _cartas_seleccionadas(self):
        return [self.mano[i] for i in sorted(self.seleccionadas)]

    def _retirar_seleccion(self, cartas):
        """Quita las cartas jugadas o descartadas de la mano y las manda a los descartes."""
        self.mano = [c for i, c in enumerate(self.mano) if i not in self.seleccionadas]
        self.seleccionadas.clear()
        self.baraja.descartar(cartas)
