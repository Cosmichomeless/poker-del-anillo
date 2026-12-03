import random
import unittest

from poker_anillo import config
from poker_anillo.comodin_puntos import ComodinPuntos
from poker_anillo.estado_prueba import EstadoPrueba
from poker_anillo.partida import Partida
from poker_anillo.tipo_mano import TipoMano
from poker_anillo.tipo_prueba import TipoPrueba
from poker_anillo.ventaja import Ventaja

from .ayudas import mano


def partida_con_mano(texto, semilla=3):
    """Partida con una mano fija para poder comprobar los puntos exactos."""
    p = Partida(random.Random(semilla))
    p.iniciar_ronda()
    p.mano = mano(texto)
    p.seleccionadas.clear()
    return p


MANO_FIJA = "5E 5N 9H JB KE 2H 3B 4N"  # no está ordenada a propósito


class PruebasVenderComodines(unittest.TestCase):
    def setUp(self):
        self.p = Partida(random.Random(5))
        self.p.comodines = [ComodinPuntos("Uno", "d", 5, "lembas", 30), ComodinPuntos("Dos", "d", 1, "mithril", 50)]
        self.p.dinero = 0

    def test_se_cobra_la_mitad_del_precio(self):
        self.assertEqual(self.p.vender_comodin(0), 2)
        self.assertEqual(self.p.dinero, 2)
        self.assertEqual([c.nombre for c in self.p.comodines], ["Dos"])

    def test_siempre_se_cobra_al_menos_una_moneda(self):
        self.assertEqual(self.p.valor_venta(1), 1)

    def test_un_hueco_vacio_da_error(self):
        with self.assertRaises(IndexError):
            self.p.vender_comodin(5)


class PruebasInicio(unittest.TestCase):
    def test_estado_inicial(self):
        p = Partida(random.Random(1))
        self.assertIsNone(p.ronda)  # al principio se elige la prueba, todavía no se juega
        p.iniciar_ronda()
        self.assertEqual(p.num_ronda, 1)
        self.assertEqual(p.ronda.objetivo, config.OBJETIVOS[0])
        self.assertEqual(len(p.mano), config.CARTAS_EN_MANO)
        self.assertEqual(p.dinero, config.DINERO_INICIAL)
        self.assertEqual(p.comodines, [])
        self.assertEqual(len(p.baraja.cartas), 52 - config.CARTAS_EN_MANO)

    def test_la_mano_sale_ordenada_de_mayor_a_menor(self):
        p = Partida(random.Random(1))
        p.iniciar_ronda()
        rangos = [c.rango for c in p.mano]
        self.assertEqual(rangos, sorted(rangos, reverse=True))


class PruebasSeleccion(unittest.TestCase):
    def setUp(self):
        self.p = partida_con_mano(MANO_FIJA)

    def test_seleccionar_y_deseleccionar(self):
        self.assertTrue(self.p.alternar_seleccion(2))
        self.assertEqual(self.p.seleccionadas, {2})
        self.assertTrue(self.p.alternar_seleccion(2))
        self.assertEqual(self.p.seleccionadas, set())

    def test_no_se_pueden_elegir_mas_de_cinco(self):
        for i in range(5):
            self.assertTrue(self.p.alternar_seleccion(i))
        self.assertFalse(self.p.alternar_seleccion(5))
        self.assertEqual(len(self.p.seleccionadas), 5)

    def test_se_puede_quitar_una_con_cinco_elegidas(self):
        for i in range(5):
            self.p.alternar_seleccion(i)
        self.assertTrue(self.p.alternar_seleccion(0))
        self.assertTrue(self.p.alternar_seleccion(7))

    def test_posicion_inexistente(self):
        with self.assertRaises(IndexError):
            self.p.alternar_seleccion(8)


class PruebasJugarMano(unittest.TestCase):
    def setUp(self):
        self.p = partida_con_mano(MANO_FIJA)
        self.p.alternar_seleccion(0)
        self.p.alternar_seleccion(1)  # 5E 5N: una pareja

    def test_jugar_sin_seleccion_da_error(self):
        self.p.seleccionadas.clear()
        with self.assertRaises(ValueError):
            self.p.jugar_mano()

    def test_puntos_y_manos(self):
        r = self.p.jugar_mano()
        self.assertEqual(r.tipo, TipoMano.PAREJA)
        self.assertEqual(self.p.ronda.puntos, 38)
        self.assertEqual(self.p.ronda.manos_restantes, config.MANOS_POR_RONDA - 1)

    def test_repone_la_mano_y_manda_las_jugadas_a_descartes(self):
        self.p.jugar_mano()
        self.assertEqual(len(self.p.mano), config.CARTAS_EN_MANO)
        self.assertEqual(len(self.p.baraja.descartes), 2)
        self.assertEqual(self.p.seleccionadas, set())

    def test_aplica_los_comodines(self):
        self.p.comodines.append(ComodinPuntos("Lembas", "", 3, "lembas", 30))
        self.p.jugar_mano()
        self.assertEqual(self.p.ronda.puntos, 98)

    def test_no_se_puede_jugar_con_la_ronda_terminada(self):
        self.p.ronda.manos_restantes = 0
        with self.assertRaises(RuntimeError):
            self.p.jugar_mano()


class PruebasDescartar(unittest.TestCase):
    def setUp(self):
        self.p = partida_con_mano(MANO_FIJA)
        self.p.alternar_seleccion(5)
        self.p.alternar_seleccion(6)

    def test_gasta_un_descarte_pero_no_una_mano(self):
        self.assertTrue(self.p.descartar())
        self.assertEqual(self.p.ronda.descartes_restantes, config.DESCARTES_POR_RONDA - 1)
        self.assertEqual(self.p.ronda.manos_restantes, config.MANOS_POR_RONDA)
        self.assertEqual(self.p.ronda.puntos, 0)
        self.assertEqual(len(self.p.mano), config.CARTAS_EN_MANO)

    def test_sin_seleccion_no_descarta(self):
        self.p.seleccionadas.clear()
        self.assertFalse(self.p.descartar())
        self.assertEqual(self.p.ronda.descartes_restantes, config.DESCARTES_POR_RONDA)

    def test_sin_descartes_no_descarta(self):
        self.p.ronda.descartes_restantes = 0
        self.assertFalse(self.p.descartar())
        self.assertEqual(len(self.p.seleccionadas), 2)


class PruebasFinDeRonda(unittest.TestCase):
    def test_se_supera_al_llegar_al_objetivo(self):
        p = partida_con_mano(MANO_FIJA)
        p.ronda.puntos = p.ronda.objetivo - 38
        p.alternar_seleccion(0)
        p.alternar_seleccion(1)
        p.jugar_mano()
        self.assertTrue(p.ronda.superada())
        self.assertTrue(p.ronda_terminada())
        self.assertFalse(p.ha_perdido())

    def test_se_pierde_al_quedarse_sin_manos(self):
        p = partida_con_mano(MANO_FIJA)
        for _ in range(config.MANOS_POR_RONDA):
            p.alternar_seleccion(0)
            p.jugar_mano()  # una sola carta cada vez: casi no puntúa
        self.assertTrue(p.ha_perdido())
        self.assertFalse(p.ha_ganado())

    def test_pasar_a_tienda_exige_ronda_superada(self):
        p = partida_con_mano(MANO_FIJA)
        with self.assertRaises(RuntimeError):
            p.pasar_a_tienda()

    def test_recompensa_por_ronda_y_manos_sobrantes(self):
        p = partida_con_mano(MANO_FIJA)
        p.ronda.puntos = p.ronda.objetivo
        p.ronda.manos_restantes = 2
        ganado = p.pasar_a_tienda()
        self.assertEqual(ganado, p.pruebas[0].recompensa + 2 * config.RECOMPENSA_POR_MANO)
        self.assertEqual(p.dinero, config.DINERO_INICIAL + ganado)

    def test_la_siguiente_ronda_sube_el_objetivo_y_reparte_de_nuevo(self):
        p = partida_con_mano(MANO_FIJA)
        p.ronda.puntos = p.ronda.objetivo
        p.pasar_a_tienda()
        p.iniciar_ronda()
        self.assertEqual(p.num_ronda, 2)
        self.assertEqual(p.ronda.objetivo, config.OBJETIVOS[1])
        self.assertEqual(p.ronda.puntos, 0)
        self.assertEqual(len(p.mano), config.CARTAS_EN_MANO)
        self.assertEqual(len(p.baraja.cartas), 52 - config.CARTAS_EN_MANO)

    def test_ganar_en_la_ultima_ronda(self):
        p = partida_con_mano(MANO_FIJA)
        p.indice_prueba = len(p.pruebas) - 1
        p.iniciar_ronda()
        p.ronda.puntos = p.ronda.objetivo
        self.assertTrue(p.ha_ganado())
        with self.assertRaises(RuntimeError):
            p.pasar_a_tienda()

    def test_en_la_tienda_no_se_da_por_ganada_la_partida(self):
        p = partida_con_mano(MANO_FIJA)
        p.indice_prueba = len(p.pruebas) - 2
        p.iniciar_ronda()
        p.ronda.puntos = p.ronda.objetivo
        p.pasar_a_tienda()
        self.assertFalse(p.ha_ganado())


class PruebasTiendaDePartida(unittest.TestCase):
    def setUp(self):
        self.p = Partida(random.Random(2))
        self.p.dinero = 20

    def test_comprar_resta_dinero_y_guarda_el_comodin(self):
        oferta = self.p.tienda.ofertas[0]
        self.assertTrue(self.p.comprar_comodin(0))
        self.assertEqual(self.p.dinero, 20 - oferta.precio)
        self.assertEqual(self.p.comodines, [oferta])
        self.assertNotIn(oferta, self.p.tienda.ofertas)

    def test_sin_dinero_no_compra(self):
        self.p.dinero = 0
        self.assertFalse(self.p.comprar_comodin(0))
        self.assertEqual(self.p.comodines, [])
        self.assertEqual(len(self.p.tienda.ofertas), config.OFERTAS_TIENDA)

    def test_no_caben_mas_comodines_del_maximo(self):
        self.p.comodines = [ComodinPuntos("x", "", 1, "x", 1)] * config.MAX_COMODINES
        self.assertFalse(self.p.comprar_comodin(0))
        self.assertEqual(self.p.dinero, 20)

    def test_oferta_inexistente(self):
        self.assertFalse(self.p.comprar_comodin(9))

    def test_reroll_cuesta_dinero(self):
        self.assertTrue(self.p.reroll_tienda())
        self.assertEqual(self.p.dinero, 20 - config.PRECIO_REROLL)

    def test_reroll_sin_dinero(self):
        self.p.dinero = config.PRECIO_REROLL - 1
        self.assertFalse(self.p.reroll_tienda())
        self.assertEqual(self.p.dinero, config.PRECIO_REROLL - 1)


class PruebasVistaPrevia(unittest.TestCase):
    def test_sin_seleccion_no_hay_vista_previa(self):
        self.assertIsNone(partida_con_mano(MANO_FIJA).evaluar_seleccion())

    def test_la_vista_previa_da_los_puntos_pero_no_cambia_nada(self):
        p = partida_con_mano(MANO_FIJA)
        p.alternar_seleccion(0)
        p.alternar_seleccion(1)
        mano_antes = list(p.mano)
        r = p.evaluar_seleccion()
        self.assertEqual(r.tipo, TipoMano.PAREJA)
        self.assertEqual(r.total(), 38)
        self.assertEqual(p.ronda.puntos, 0)
        self.assertEqual(p.ronda.manos_restantes, config.MANOS_POR_RONDA)
        self.assertEqual(p.mano, mano_antes)
        self.assertEqual(p.seleccionadas, {0, 1})

    def test_la_vista_previa_cuenta_los_comodines(self):
        p = partida_con_mano(MANO_FIJA)
        p.comodines.append(ComodinPuntos("Lembas", "", 3, "lembas", 30))
        p.alternar_seleccion(0)
        p.alternar_seleccion(1)
        self.assertEqual(p.evaluar_seleccion().total(), 98)


class PruebasCamino(unittest.TestCase):
    """Elegir o saltar las pruebas de cada etapa."""

    def setUp(self):
        self.p = Partida(random.Random(5))

    def test_el_viaje_tiene_cuatro_etapas_de_tres_pruebas(self):
        self.assertEqual(len(self.p.pruebas), len(config.ETAPAS) * config.PRUEBAS_POR_ETAPA)
        self.assertEqual([pr.tipo.nombre for pr in self.p.pruebas_de_la_etapa()], ["Senda", "Travesía", "Guardián"])
        self.assertEqual(self.p.pruebas[-1].tipo, TipoPrueba.GUARDIAN)

    def test_solo_los_guardianes_tienen_jefe_y_solo_los_otros_ventaja(self):
        for pr in self.p.pruebas:
            self.assertEqual(pr.jefe is not None, pr.tipo == TipoPrueba.GUARDIAN)
            self.assertEqual(pr.ventaja is not None, pr.puede_saltarse())

    def test_los_objetivos_crecen(self):
        objetivos = [pr.objetivo for pr in self.p.pruebas]
        self.assertEqual(objetivos, sorted(objetivos))

    def test_saltar_avanza_sin_jugar_ni_cobrar_la_recompensa(self):
        dinero = self.p.dinero
        self.p.pruebas[0].ventaja = Ventaja.REBAJA
        self.p.saltar_prueba()
        self.assertEqual(self.p.indice_prueba, 1)
        self.assertEqual(self.p.pruebas[0].estado, EstadoPrueba.SALTADA)
        self.assertEqual(self.p.dinero, dinero)
        self.assertEqual(self.p.pruebas_superadas(), 0)

    def test_el_guardian_no_se_puede_saltar(self):
        self.p.indice_prueba = 2
        with self.assertRaises(RuntimeError):
            self.p.saltar_prueba()

    def test_ventaja_de_monedas(self):
        self.p.pruebas[0].ventaja = Ventaja.MONEDAS
        self.p.saltar_prueba()
        self.assertEqual(self.p.dinero, config.DINERO_INICIAL + config.MONEDAS_VENTAJA)

    def test_ventajas_de_mano_y_descartes_se_gastan_en_la_siguiente_ronda(self):
        self.p.pruebas[0].ventaja = Ventaja.MANO_EXTRA
        self.p.pruebas[1].ventaja = Ventaja.DESCARTE_EXTRA
        self.p.saltar_prueba()
        self.p.saltar_prueba()
        self.p.iniciar_ronda()  # el Guardián
        jefe = self.p.ronda.jefe
        self.assertEqual(self.p.ronda.manos_restantes, config.MANOS_POR_RONDA + 1 - jefe.manos_menos)
        self.assertEqual(self.p.ronda.descartes_restantes, config.DESCARTES_POR_RONDA + 2 - jefe.descartes_menos)
        self.p.ronda.puntos = self.p.ronda.objetivo
        self.p.pasar_a_tienda()
        self.p.iniciar_ronda()
        self.assertEqual(self.p.ronda.descartes_restantes, config.DESCARTES_POR_RONDA)  # ya no queda ventaja

    def test_regalo_y_rebaja_llegan_a_la_tienda(self):
        self.p.pruebas[0].ventaja = Ventaja.COMODIN_GRATIS
        self.p.pruebas[1].ventaja = Ventaja.REBAJA
        self.p.saltar_prueba()
        self.p.saltar_prueba()
        self.p.iniciar_ronda()
        self.p.ronda.puntos = self.p.ronda.objetivo
        self.p.pasar_a_tienda()
        self.assertEqual(self.p.tienda.ofertas[0].precio, 0)
        self.assertTrue(all(o.precio <= 4 for o in self.p.tienda.ofertas))
        self.assertTrue(self.p.tienda.rebaja)
        self.assertFalse(self.p.regalo_pendiente or self.p.rebaja_pendiente)

    def test_superar_una_prueba_la_marca_y_avanza(self):
        self.p.iniciar_ronda()
        self.p.ronda.puntos = self.p.ronda.objetivo
        self.p.pasar_a_tienda()
        self.assertEqual(self.p.pruebas[0].estado, EstadoPrueba.SUPERADA)
        self.assertEqual(self.p.pruebas_superadas(), 1)
        self.assertEqual(self.p.num_ronda, 2)


class PruebasGuardianes(unittest.TestCase):
    def _ronda_con_jefe(self, nombre):
        p = Partida(random.Random(5))
        p.indice_prueba = next(i for i, pr in enumerate(p.pruebas) if pr.jefe and pr.jefe.nombre == nombre)
        p.iniciar_ronda()
        return p

    def test_jinete_negro_quita_un_descarte(self):
        p = self._ronda_con_jefe("Jinete Negro")
        self.assertEqual(p.ronda.descartes_restantes, config.DESCARTES_POR_RONDA - 1)

    def test_gollum_quita_una_mano_y_un_descarte(self):
        p = self._ronda_con_jefe("Gollum")
        self.assertEqual(p.ronda.manos_restantes, config.MANOS_POR_RONDA - 1)
        self.assertEqual(p.ronda.descartes_restantes, config.DESCARTES_POR_RONDA - 1)

    def test_rey_brujo_limita_a_tres_cartas(self):
        p = self._ronda_con_jefe("Rey Brujo")
        p.mano = mano(MANO_FIJA)
        for i in range(3):
            self.assertTrue(p.alternar_seleccion(i))
        self.assertFalse(p.alternar_seleccion(3))
        self.assertEqual(p.max_cartas_jugadas(), 3)

    def test_balrog_anula_las_cartas_de_enanos(self):
        p = self._ronda_con_jefe("Balrog")
        p.mano = mano("5N 5N 9H JB KE 2H 3B 4N")  # pareja de enanos
        p.alternar_seleccion(0)
        p.alternar_seleccion(1)
        r = p.evaluar_seleccion()
        self.assertEqual(r.tipo, TipoMano.PAREJA)
        self.assertEqual(r.puntos_base, TipoMano.PAREJA.puntos_base)  # las cartas no suman nada

    def test_balrog_no_toca_a_las_cartas_de_otros_palos(self):
        p = self._ronda_con_jefe("Balrog")
        p.mano = mano("5E 5H 9H JB KE 2H 3B 4N")
        p.alternar_seleccion(0)
        p.alternar_seleccion(1)
        self.assertEqual(p.evaluar_seleccion().puntos_base, TipoMano.PAREJA.puntos_base + 10)


if __name__ == "__main__":
    unittest.main()
