"""Partidas completas con el juego entero, sin ventana (SDL_VIDEODRIVER=dummy)."""
import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")  # sin ventana, para poder probar el juego entero
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from poker_anillo import config
from poker_anillo.comodin_puntos import ComodinPuntos
from poker_anillo.estado_juego import EstadoJuego
from poker_anillo.estado_prueba import EstadoPrueba
from poker_anillo.juego import Juego
from poker_anillo.tipo_prueba import TipoPrueba
from poker_anillo.ventaja import Ventaja



def clic(juego, pos):
    """Simula un clic con el botón izquierdo en la posición (x, y) de la ventana."""
    pos = tuple(pos)
    juego.pantallas[juego.estado].gestionar_evento(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1))


def tecla(juego, codigo):
    juego.pantallas[juego.estado].gestionar_evento(pygame.event.Event(pygame.KEYDOWN, key=codigo))


def paso(juego, n=1):
    """Avanza n fotogramas. Solo se dibuja el último, para que las pruebas no tarden una eternidad."""
    for i in range(n):
        juego._actualizar(1 / 60)
    juego._dibujar()


def esperar(juego, condicion, maximo=900):
    """Avanza fotogramas hasta que se cumpla la condición (o falla si no llega)."""
    for _ in range(maximo // 6):
        if condicion():
            return
        paso(juego, 6)
    raise AssertionError("la animación no terminó a tiempo")


class BaseJuego(unittest.TestCase):
    def setUp(self):
        self._carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(self._carpeta.cleanup)
        self.ruta = Path(self._carpeta.name) / "record.txt"
        self.juego = Juego(self.ruta)

    @property
    def camino(self):
        return self.juego.pantallas[EstadoJuego.CAMINO]

    @property
    def ronda(self):
        return self.juego.pantallas[EstadoJuego.RONDA]

    @property
    def tienda(self):
        return self.juego.pantallas[EstadoJuego.TIENDA]

    @property
    def p(self):
        return self.juego.partida

    def empezar(self):
        """Nueva partida y entra en la primera prueba, con las cartas ya repartidas."""
        self.juego.nueva_partida()
        paso(self.juego, 60)
        self.camino.jugar()
        self.esperar_mano()

    def esperar_mano(self):
        esperar(self.juego, lambda: self.ronda._puede_actuar())

    def ganar_ronda(self):
        """Juega una carta con la prueba a un punto de superarse y continúa tras el resumen."""
        self.esperar_mano()
        self.ronda.alternar(0)
        self.p.ronda.puntos = self.p.ronda.objetivo - 1
        self.assertTrue(self.ronda.jugar())
        esperar(self.juego, lambda: self.ronda._resumen)
        paso(self.juego, 30)
        self.ronda.continuar()


class PruebasNavegacion(BaseJuego):
    def test_arranca_en_el_menu_y_se_dibuja(self):
        self.assertEqual(self.juego.estado, EstadoJuego.MENU)
        paso(self.juego, 90)

    def test_el_boton_jugar_lleva_al_camino(self):
        paso(self.juego, 90)
        clic(self.juego, self.juego.pantallas[EstadoJuego.MENU].boton_jugar.rect.center)
        self.assertEqual(self.juego.estado, EstadoJuego.CAMINO)

    def test_enter_en_el_menu_empieza_la_partida(self):
        tecla(self.juego, pygame.K_RETURN)
        self.assertEqual(self.juego.estado, EstadoJuego.CAMINO)

    def test_escape_en_el_menu_sale_del_juego(self):
        tecla(self.juego, pygame.K_ESCAPE)
        self.assertFalse(self.juego.ejecutando)

    def test_el_boton_salir_sale(self):
        paso(self.juego, 90)
        clic(self.juego, self.juego.pantallas[EstadoJuego.MENU].boton_salir.rect.center)
        self.assertFalse(self.juego.ejecutando)

    def test_escape_en_el_camino_y_en_la_ronda_vuelve_al_menu(self):
        self.juego.nueva_partida()
        tecla(self.juego, pygame.K_ESCAPE)
        self.assertEqual(self.juego.estado, EstadoJuego.MENU)
        self.empezar()
        tecla(self.juego, pygame.K_ESCAPE)
        self.assertEqual(self.juego.estado, EstadoJuego.MENU)

    def test_cada_partida_nueva_empieza_de_cero(self):
        self.empezar()
        self.p.dinero = 99
        self.juego.volver_al_menu()
        self.juego.nueva_partida()
        self.assertEqual(self.p.dinero, config.DINERO_INICIAL)
        self.assertEqual(self.p.num_ronda, 1)
        self.assertEqual(self.juego.estado, EstadoJuego.CAMINO)

    def test_al_cambiar_de_pantalla_hay_fundido(self):
        self.juego.nueva_partida()
        self.assertEqual(self.juego._fundido, 1.0)
        paso(self.juego, 40)
        self.assertEqual(self.juego._fundido, 0.0)

    def test_el_fondo_sigue_la_etapa(self):
        self.juego.nueva_partida()
        self.assertEqual(self.juego.fondo.etapa, 0)
        self.p.indice_prueba = 3   # primera prueba de la segunda etapa
        self.camino.al_entrar()
        self.assertEqual(self.juego.fondo.etapa, 1)


class PruebasCamino(BaseJuego):
    def setUp(self):
        super().setUp()
        self.juego.nueva_partida()
        paso(self.juego, 60)

    def test_se_dibuja_con_las_tres_pruebas(self):
        self.assertEqual([pr.tipo for pr in self.p.pruebas_de_la_etapa()],
                         [TipoPrueba.SENDA, TipoPrueba.TRAVESIA, TipoPrueba.GUARDIAN])
        paso(self.juego, 5)

    def test_jugar_con_el_boton_empieza_la_prueba(self):
        clic(self.juego, self.camino.boton_jugar.rect.center)
        self.assertEqual(self.juego.estado, EstadoJuego.RONDA)
        self.assertEqual(self.p.ronda.objetivo, config.OBJETIVOS[0])

    def test_jugar_con_enter(self):
        tecla(self.juego, pygame.K_RETURN)
        self.assertEqual(self.juego.estado, EstadoJuego.RONDA)

    def test_saltar_da_la_ventaja_y_pasa_a_la_siguiente_prueba(self):
        self.p.pruebas[0].ventaja = Ventaja.MONEDAS
        paso(self.juego, 2)
        clic(self.juego, self.camino.boton_saltar.rect.center)
        self.assertEqual(self.juego.estado, EstadoJuego.CAMINO)
        self.assertEqual(self.p.indice_prueba, 1)
        self.assertEqual(self.p.dinero, config.DINERO_INICIAL + config.MONEDAS_VENTAJA)
        self.assertEqual(self.p.pruebas[0].estado, EstadoPrueba.SALTADA)
        paso(self.juego, 30)   # se dibuja el sello

    def test_tras_saltar_hay_una_pausa_antes_de_poder_actuar(self):
        self.camino.saltar()
        self.assertFalse(self.camino.saltar())
        paso(self.juego, 10)
        self.assertFalse(self.camino.boton_jugar.habilitado)
        paso(self.juego, 60)
        self.assertTrue(self.camino.boton_jugar.habilitado)

    def test_saltar_con_la_tecla_s(self):
        tecla(self.juego, pygame.K_s)
        self.assertEqual(self.p.indice_prueba, 1)

    def test_el_guardian_no_se_puede_saltar(self):
        self.p.indice_prueba = 2
        self.camino.al_entrar()
        paso(self.juego, 60)
        self.assertFalse(self.camino.boton_saltar.habilitado)
        self.assertFalse(self.camino.saltar())
        tecla(self.juego, pygame.K_s)
        self.assertEqual(self.p.indice_prueba, 2)
        paso(self.juego, 5)

    def test_al_volver_tras_superar_una_prueba_se_ve_su_sello(self):
        self.camino.jugar()
        self.ganar_ronda()
        paso(self.juego, 5)
        self.tienda.siguiente()
        self.assertEqual(self.juego.estado, EstadoJuego.CAMINO)
        self.assertIn(self.p.pruebas[0], self.camino._inicio_sello)
        paso(self.juego, 60)

    def test_se_dibuja_con_comodines_ventajas_y_el_raton_sobre_uno(self):
        self.p.comodines.append(ComodinPuntos("Lembas", "+30 puntos base", 3, "lembas", 30))
        self.p.manos_extra = 1
        self.p.descartes_extra = 2
        self.p.regalo_pendiente = True
        self.p.rebaja_pendiente = True
        self.juego.raton = lambda: (60, 650)
        paso(self.juego, 5)

    def test_en_la_segunda_etapa_se_ve_el_guardian_con_su_regla(self):
        self.p.indice_prueba = 5
        self.camino.al_entrar()
        paso(self.juego, 60)
        self.assertEqual(self.p.etapa, 2)


class PruebasRonda(BaseJuego):
    def setUp(self):
        super().setUp()
        self.empezar()

    def test_se_muestran_las_cartas_de_la_mano(self):
        self.assertEqual(len(self.ronda._lista), config.CARTAS_EN_MANO)
        self.assertEqual(len(self.ronda.cartas), config.CARTAS_EN_MANO)

    def test_las_cartas_se_reparten_desde_el_mazo_con_retraso(self):
        self.ronda.al_entrar()
        self.assertTrue(all(cv.retraso > 0 for cv in self.ronda._lista))
        self.assertFalse(self.ronda._puede_actuar())
        paso(self.juego, 5)

    def test_clic_en_una_carta_la_selecciona_y_otro_clic_la_suelta(self):
        centro = self.ronda._lista[0].zona.center
        clic(self.juego, centro)
        self.assertEqual(self.p.seleccionadas, {0})
        clic(self.juego, centro)
        self.assertEqual(self.p.seleccionadas, set())

    def test_las_cartas_elegidas_suben(self):
        cv = self.ronda._lista[0]
        y = cv.rect.centery
        self.ronda.alternar(0)
        paso(self.juego, 40)
        self.assertLess(cv.rect.centery, y - 20)

    def test_la_carta_bajo_el_raton_se_marca(self):
        self.juego.raton = lambda: self.ronda._lista[2].zona.center
        paso(self.juego, 3)
        self.assertEqual([cv.encima for cv in self.ronda._lista].count(True), 1)
        self.assertTrue(self.ronda._lista[2].encima)

    def test_las_teclas_de_1_a_8_eligen_cartas(self):
        tecla(self.juego, pygame.K_3)
        tecla(self.juego, pygame.K_8)
        self.assertEqual(self.p.seleccionadas, {2, 7})

    def test_no_se_pueden_elegir_mas_de_cinco(self):
        for i in range(8):
            self.ronda.alternar(i)
        self.assertEqual(len(self.p.seleccionadas), config.MAX_CARTAS_JUGADAS)

    def test_jugar_sin_cartas_elegidas_no_hace_nada(self):
        paso(self.juego, 2)
        self.assertFalse(self.ronda.boton_jugar.habilitado)
        clic(self.juego, self.ronda.boton_jugar.rect.center)
        tecla(self.juego, pygame.K_RETURN)
        self.assertEqual(self.p.ronda.manos_restantes, config.MANOS_POR_RONDA)

    def test_jugar_con_el_boton_anima_y_despues_repone_la_mano(self):
        self.ronda.alternar(0)
        self.ronda.alternar(1)
        paso(self.juego, 2)
        clic(self.juego, self.ronda.boton_jugar.rect.center)
        self.assertEqual(self.p.ronda.manos_restantes, config.MANOS_POR_RONDA - 1)
        self.assertGreater(self.p.ronda.puntos, 0)
        self.assertEqual(len(self.ronda._volando), 2)          # las cartas jugadas vuelan al centro
        self.assertFalse(self.ronda._puede_actuar())           # y mientras tanto no se puede jugar
        paso(self.juego, 60)
        esperar(self.juego, lambda: self.ronda._puntos.entero > 0)   # el marcador cuenta hacia arriba
        self.esperar_mano()
        esperar(self.juego, lambda: not self.ronda._volando)   # las cartas jugadas acaban de desvanecerse
        self.assertEqual(len(self.ronda._lista), config.CARTAS_EN_MANO)
        self.assertEqual(self.ronda._puntos.entero, self.p.ronda.puntos)

    def test_durante_la_animacion_se_ignoran_los_controles(self):
        self.ronda.alternar(0)
        self.ronda.jugar()
        self.ronda.alternar(3)
        self.assertEqual(self.p.seleccionadas, set())
        self.assertFalse(self.ronda.jugar())
        self.assertFalse(self.ronda.descartar())

    def test_se_dibuja_cada_momento_de_la_animacion(self):
        for i in range(5):
            self.ronda.alternar(i)
        self.ronda.jugar()
        for _ in range(12):
            paso(self.juego, 25)

    def test_jugar_con_enter(self):
        self.ronda.alternar(0)
        tecla(self.juego, pygame.K_RETURN)
        self.assertEqual(self.p.ronda.manos_restantes, config.MANOS_POR_RONDA - 1)

    def test_descartar_con_la_tecla_d(self):
        self.ronda.alternar(0)
        tecla(self.juego, pygame.K_d)
        self.assertEqual(self.p.ronda.descartes_restantes, config.DESCARTES_POR_RONDA - 1)
        self.assertEqual(self.p.ronda.manos_restantes, config.MANOS_POR_RONDA)
        self.assertEqual(len(self.ronda._volando), 1)
        self.esperar_mano()
        self.assertEqual(len(self.ronda._lista), config.CARTAS_EN_MANO)

    def test_el_boton_descartar_se_apaga_sin_descartes(self):
        self.p.ronda.descartes_restantes = 0
        self.ronda.alternar(0)
        paso(self.juego, 2)
        self.assertFalse(self.ronda.boton_descartar.habilitado)
        self.assertFalse(self.ronda.descartar())

    def test_las_cartas_que_se_quedan_conservan_su_dibujo(self):
        antes = {cv.carta: cv for cv in self.ronda._lista}
        self.ronda.alternar(0)
        self.ronda.descartar()
        conservadas = [cv for cv in self.ronda._lista if cv.carta in antes]
        self.assertEqual(len(conservadas), config.CARTAS_EN_MANO - 1)
        for cv in conservadas:
            self.assertIs(cv, antes[cv.carta])

    def test_se_dibuja_con_comodines_y_con_el_raton_encima_de_uno(self):
        self.p.comodines.append(ComodinPuntos("Lembas", "+30 puntos base", 3, "lembas", 30))
        self.juego.raton = lambda: (330, 60)
        paso(self.juego, 3)

    def test_los_comodines_brillan_al_puntuar(self):
        self.p.comodines.append(ComodinPuntos("Lembas", "+30 puntos base", 3, "lembas", 30))
        self.ronda.alternar(0)
        self.ronda.jugar()
        paso(self.juego, 100)
        self.assertGreater(len(self.ronda.efectos.particulas) + len(self.ronda.efectos.textos), 0)

    def test_se_dibuja_con_una_seleccion_y_la_vista_previa_la_calcula(self):
        self.ronda.alternar(0)
        self.ronda.alternar(1)
        paso(self.juego, 3)
        self.assertIsNotNone(self.p.evaluar_seleccion())

    def test_el_guardian_cambia_las_reglas_de_la_ronda(self):
        self.p.indice_prueba = next(i for i, pr in enumerate(self.p.pruebas) if pr.jefe and pr.jefe.nombre == "Rey Brujo")
        self.camino.al_entrar()
        self.camino.jugar()
        self.esperar_mano()
        for i in range(8):
            self.ronda.alternar(i)
        self.assertEqual(len(self.p.seleccionadas), 3)
        paso(self.juego, 3)


class PruebasFinDeRonda(BaseJuego):
    def setUp(self):
        super().setUp()
        self.empezar()

    def test_superar_la_ronda_lleva_a_la_tienda_con_la_recompensa(self):
        manos = self.p.ronda.manos_restantes - 1
        dinero = self.p.dinero
        recompensa = self.p.prueba_actual.recompensa + manos * config.RECOMPENSA_POR_MANO
        self.ganar_ronda()
        self.assertEqual(self.juego.estado, EstadoJuego.TIENDA)
        self.assertEqual(self.p.dinero, dinero + recompensa)
        self.assertEqual(self.p.num_ronda, 2)

    def test_el_resumen_se_abre_despues_de_la_animacion_y_bloquea_la_mano(self):
        self.ronda.alternar(0)
        self.p.ronda.puntos = self.p.ronda.objetivo - 1
        self.ronda.jugar()
        self.assertFalse(self.ronda._resumen)
        esperar(self.juego, lambda: self.ronda._resumen)
        paso(self.juego, 30)
        self.ronda.alternar(0)
        self.assertEqual(self.p.seleccionadas, set())
        self.assertFalse(self.ronda.jugar())

    def test_el_resumen_no_se_cierra_hasta_que_termina_de_aparecer(self):
        self.ronda.alternar(0)
        self.p.ronda.puntos = self.p.ronda.objetivo - 1
        self.ronda.jugar()
        esperar(self.juego, lambda: self.ronda._resumen)
        tecla(self.juego, pygame.K_RETURN)
        self.assertEqual(self.juego.estado, EstadoJuego.RONDA)
        paso(self.juego, 40)
        tecla(self.juego, pygame.K_RETURN)
        self.assertEqual(self.juego.estado, EstadoJuego.TIENDA)

    def test_quedarse_sin_manos_termina_la_partida_con_derrota(self):
        for _ in range(config.MANOS_POR_RONDA):
            self.esperar_mano()
            self.ronda.alternar(0)
            self.ronda.jugar()
        esperar(self.juego, lambda: self.ronda._resumen)
        paso(self.juego, 30)
        self.ronda.continuar()
        self.assertEqual(self.juego.estado, EstadoJuego.FIN_PARTIDA)
        self.assertFalse(self.juego.victoria)
        self.assertEqual(self.juego.rondas_superadas, 0)
        self.assertFalse(self.juego.nuevo_record)
        paso(self.juego, 120)

    def test_ganar_las_doce_pruebas_da_la_victoria_y_guarda_el_record(self):
        for i in range(len(self.p.pruebas)):
            self.assertEqual(self.juego.estado, EstadoJuego.RONDA)
            self.assertEqual(self.p.num_ronda, i + 1)
            self.ganar_ronda()
            if i < len(self.p.pruebas) - 1:
                self.assertEqual(self.juego.estado, EstadoJuego.TIENDA)
                paso(self.juego, 3)
                self.tienda.siguiente()
                self.assertEqual(self.juego.estado, EstadoJuego.CAMINO)
                paso(self.juego, 60)
                self.camino.jugar()
                self.esperar_mano()
        self.assertEqual(self.juego.estado, EstadoJuego.FIN_PARTIDA)
        self.assertTrue(self.juego.victoria)
        self.assertEqual(self.juego.rondas_superadas, config.RONDAS_PARA_GANAR)
        self.assertTrue(self.juego.nuevo_record)
        self.assertEqual(self.ruta.read_text(), str(config.RONDAS_PARA_GANAR))
        paso(self.juego, 120)

    def test_saltando_las_pruebas_opcionales_tambien_se_llega_al_final(self):
        self.juego.nueva_partida()   # partida nueva: en cada etapa se saltan la Senda y la Travesía
        paso(self.juego, 60)
        victorias = 0
        for etapa in range(len(config.ETAPAS)):
            for _ in range(2):
                paso(self.juego, 60)
                self.assertTrue(self.camino.saltar())
            paso(self.juego, 60)
            self.camino.jugar()
            self.ganar_ronda()
            victorias += 1
            if etapa < len(config.ETAPAS) - 1:
                self.tienda.siguiente()
        self.assertEqual(self.juego.estado, EstadoJuego.FIN_PARTIDA)
        self.assertTrue(self.juego.victoria)
        self.assertEqual(self.juego.rondas_superadas, len(config.ETAPAS))  # solo cuentan los Guardianes
        self.assertEqual(victorias, len(config.ETAPAS))

    def test_desde_el_final_se_puede_empezar_otra_o_volver_al_menu(self):
        self.p.pruebas[0].objetivo = 10 ** 6   # imposible: se pierde
        for _ in range(config.MANOS_POR_RONDA):
            self.esperar_mano()
            self.ronda.alternar(0)
            self.ronda.jugar()
        esperar(self.juego, lambda: self.ronda._resumen)
        self.ronda.continuar()
        paso(self.juego, 60)
        fin = self.juego.pantallas[EstadoJuego.FIN_PARTIDA]
        clic(self.juego, fin.boton_otra.rect.center)
        self.assertEqual(self.juego.estado, EstadoJuego.CAMINO)
        self.assertEqual(self.p.num_ronda, 1)

        self.p.pruebas[0].objetivo = 10 ** 6
        self.camino.jugar()
        for _ in range(config.MANOS_POR_RONDA):
            self.esperar_mano()
            self.ronda.alternar(0)
            self.ronda.jugar()
        esperar(self.juego, lambda: self.ronda._resumen)
        self.ronda.continuar()
        paso(self.juego, 60)
        clic(self.juego, fin.boton_menu.rect.center)
        self.assertEqual(self.juego.estado, EstadoJuego.MENU)

    def test_la_pantalla_final_ignora_clics_nada_mas_entrar(self):
        self.juego.terminar_partida(False)
        fin = self.juego.pantallas[EstadoJuego.FIN_PARTIDA]
        clic(self.juego, fin.boton_menu.rect.center)
        self.assertEqual(self.juego.estado, EstadoJuego.FIN_PARTIDA)

    def test_la_victoria_y_la_derrota_se_dibujan(self):
        self.juego.terminar_partida(True)
        paso(self.juego, 90)
        self.juego.terminar_partida(False)
        paso(self.juego, 90)


class PruebasTienda(BaseJuego):
    def setUp(self):
        super().setUp()
        self.empezar()
        self.ganar_ronda()
        paso(self.juego, 60)

    def test_la_tienda_ofrece_comodines(self):
        self.assertEqual(self.juego.estado, EstadoJuego.TIENDA)
        self.assertEqual(len(self.p.tienda.ofertas), config.OFERTAS_TIENDA)

    def test_comprar_con_dinero_hace_volar_el_comodin_a_su_hueco(self):
        self.p.dinero = 50
        precio = self.p.tienda.ofertas[0].precio
        self.assertTrue(self.tienda.comprar(0))
        self.assertEqual(len(self.p.comodines), 1)
        self.assertEqual(self.p.dinero, 50 - precio)
        self.assertEqual(len(self.tienda._vuelos), 1)
        self.assertEqual(self.tienda._oculto, 0)
        paso(self.juego, 10)
        esperar(self.juego, lambda: not self.tienda._vuelos)
        self.assertIsNone(self.tienda._oculto)
        self.assertEqual(len(self.tienda._cartas), config.OFERTAS_TIENDA - 1)

    def test_vender_un_comodin_devuelve_la_mitad_del_precio(self):
        self.p.dinero = 50
        self.tienda.comprar(0)
        esperar(self.juego, lambda: not self.tienda._vuelos)
        precio = self.p.comodines[0].precio
        dinero = self.p.dinero
        self.assertTrue(self.tienda.vender(0))
        self.assertEqual(self.p.comodines, [])
        self.assertEqual(self.p.dinero, dinero + max(1, precio // 2))

    def test_elegir_con_clic_y_vender_con_el_boton(self):
        self.p.dinero = 50
        self.tienda.comprar(0)
        esperar(self.juego, lambda: not self.tienda._vuelos)
        paso(self.juego, 10)
        clic(self.juego, self.tienda._rect_propio(0).center)
        self.assertEqual(self.tienda._elegido, 0)
        paso(self.juego, 6)
        clic(self.juego, self.tienda.boton_vender.rect.center)
        self.assertEqual(self.p.comodines, [])
        self.assertIsNone(self.tienda._elegido)

    def test_un_segundo_clic_suelta_el_comodin_elegido(self):
        self.p.dinero = 50
        self.tienda.comprar(0)
        esperar(self.juego, lambda: not self.tienda._vuelos)
        clic(self.juego, self.tienda._rect_propio(0).center)
        clic(self.juego, self.tienda._rect_propio(0).center)
        self.assertIsNone(self.tienda._elegido)
        self.assertEqual(len(self.p.comodines), 1)

    def test_vender_sin_comodines_no_hace_nada(self):
        self.assertFalse(self.tienda.vender(0))

    def test_comprar_haciendo_clic_en_la_carta(self):
        self.p.dinero = 50
        paso(self.juego, 60)
        clic(self.juego, self.tienda._rects_ofertas()[1].center)
        self.assertEqual(len(self.p.comodines), 1)

    def test_comprar_con_las_teclas_1_2_3(self):
        self.p.dinero = 50
        tecla(self.juego, pygame.K_2)
        self.assertEqual(len(self.p.comodines), 1)

    def test_sin_monedas_no_compra_y_avisa(self):
        self.p.dinero = 0
        self.assertFalse(self.tienda.comprar(0))
        self.assertEqual(self.p.comodines, [])
        self.assertIsNotNone(self.tienda._aviso)
        paso(self.juego, 3)

    def test_el_aviso_desaparece_solo(self):
        self.p.dinero = 0
        self.tienda.comprar(0)
        paso(self.juego, 180)
        self.assertIsNone(self.tienda._aviso)

    def test_con_el_maximo_de_comodines_no_compra(self):
        self.p.dinero = 99
        self.p.comodines = [ComodinPuntos("x", "", 1, "lembas", 1)] * config.MAX_COMODINES
        self.assertFalse(self.tienda.comprar(0))
        self.assertIsNotNone(self.tienda._aviso)

    def test_cambiar_las_ofertas_cuesta_monedas_y_las_vuelve_a_dejar_caer(self):
        self.p.dinero = 10
        self.assertTrue(self.tienda.cambiar())
        self.assertEqual(self.p.dinero, 10 - config.PRECIO_REROLL)
        self.assertEqual(len(self.tienda._cartas), config.OFERTAS_TIENDA)
        self.p.dinero = 0
        self.assertFalse(self.tienda.cambiar())

    def test_las_ofertas_que_quedan_se_recolocan_tras_una_compra(self):
        self.p.dinero = 50
        self.tienda.comprar(0)
        paso(self.juego, 90)
        xs = [round(c["x"].valor) for c in self.tienda._cartas]
        self.assertEqual(xs, [self.tienda._x_oferta(i, 2) for i in range(2)])

    def test_siguiente_vuelve_al_camino_con_la_prueba_nueva(self):
        paso(self.juego, 2)
        clic(self.juego, self.tienda.boton_siguiente.rect.center)
        self.assertEqual(self.juego.estado, EstadoJuego.CAMINO)
        self.assertEqual(self.p.num_ronda, 2)
        self.assertIsNone(self.p.ronda)
        self.camino.jugar()
        self.assertEqual(self.p.ronda.objetivo, config.OBJETIVOS[1])

    def test_un_comodin_comprado_sirve_en_la_ronda_siguiente(self):
        self.p.dinero = 50
        self.p.tienda.ofertas[0] = ComodinPuntos("Cohete", "+1000", 1, "lembas", 1000)
        self.tienda.comprar(0)
        self.tienda.siguiente()
        paso(self.juego, 60)
        self.camino.jugar()
        self.esperar_mano()
        self.ronda.alternar(0)
        self.assertGreater(self.p.evaluar_seleccion().total(), 1000)

    def test_el_regalo_y_la_rebaja_se_notan_en_la_tienda(self):
        self.tienda.siguiente()
        paso(self.juego, 60)
        self.p.regalo_pendiente = True
        self.p.rebaja_pendiente = True
        self.camino.jugar()
        self.ganar_ronda()
        self.assertEqual(self.p.tienda.ofertas[0].precio, 0)
        self.assertTrue(self.p.tienda.rebaja)
        paso(self.juego, 60)
        self.juego.raton = lambda: self.tienda._rects_ofertas()[0].center
        paso(self.juego, 20)

    def test_se_dibuja_con_el_raton_sobre_una_oferta_y_sobre_un_comodin_propio(self):
        self.p.dinero = 50
        self.tienda.comprar(0)
        paso(self.juego, 60)
        self.juego.raton = lambda: self.tienda._rects_ofertas()[0].center
        paso(self.juego, 20)
        self.juego.raton = lambda: (660, 620)
        paso(self.juego, 3)


if __name__ == "__main__":
    unittest.main()
