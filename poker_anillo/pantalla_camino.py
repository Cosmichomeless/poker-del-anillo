"""El camino del viaje: en cada etapa se elige jugar o saltar las pruebas que se pueden saltar."""
import math
from functools import lru_cache

import pygame

from . import config, estilo
from .boton import Boton
from .animacion import salida
from .estado_juego import EstadoJuego
from .estado_prueba import EstadoPrueba
from .ilustraciones import COMODINES, LADO
from .dibujo import Pincel
from .pantalla import Pantalla, entrada
from .tipo_prueba import TipoPrueba

ANCHO_TARJETA = 330
ALTO_TARJETA = 440
SEPARACION = 40
Y_TARJETAS = 136

COLOR_TIPO = {TipoPrueba.SENDA: estilo.VERDE, TipoPrueba.TRAVESIA: estilo.AZUL, TipoPrueba.GUARDIAN: estilo.LACRE}
ICONO_TIPO = {TipoPrueba.SENDA: "hoja_lorien", TipoPrueba.TRAVESIA: "escaleras"}
ICONO_JEFE = {"Jinete Negro": "jinetes", "Balrog": "ojo", "Rey Brujo": "jinetes", "Gollum": "anillo"}


@lru_cache(maxsize=16)
def _icono(nombre, tam):
    pincel = Pincel(LADO, LADO)
    COMODINES[nombre](pincel)
    return pincel.resultado(tam, tam)


@lru_cache(maxsize=8)
def _sello(texto, color):
    """Sello de tinta con el estado de una prueba, ya girado."""
    f = estilo.fuente(30, "rotulo", True)
    t = f.render(texto, True, color)
    s = pygame.Surface((t.get_width() + 44, t.get_height() + 24), pygame.SRCALPHA)
    pygame.draw.rect(s, color, s.get_rect(), 5, border_radius=10)
    pygame.draw.rect(s, color, s.get_rect().inflate(-14, -14), 2, border_radius=7)
    s.blit(t, t.get_rect(center=s.get_rect().center))
    return pygame.transform.rotozoom(s, 12, 1.0)


class PantallaCamino(Pantalla):
    def __init__(self, juego):
        super().__init__(juego)
        self.boton_jugar = Boton((0, 0, 140, 46), "JUGAR", "verde", 22)
        self.boton_saltar = Boton((0, 0, 140, 46), "SALTAR", "oro", 22)
        self._inicio_sello = {}   # prueba -> instante (de self.tiempo) en que cae su sello
        self._bloqueo = 0.0       # mientras es >0 no se aceptan clics

    def al_entrar(self):
        super().al_entrar()
        p = self.partida
        self.juego.fondo.cambiar_etapa(*p.paisaje())
        self._bloqueo = 0.0
        self._inicio_sello = {}
        anterior = p.pruebas[p.indice_prueba - 1] if p.indice_prueba > 0 else None
        for pr in p.pruebas_de_la_etapa():
            if pr.estado != EstadoPrueba.PENDIENTE:
                # la que se acaba de hacer deja caer su sello al entrar; las anteriores ya lo tienen
                self._inicio_sello[pr] = 0.7 if pr is anterior else -10.0

    # ------------------------------------------------------------ acciones
    def jugar(self):
        """Empieza la prueba actual."""
        if self._bloqueo > 0:
            return
        self.partida.iniciar_ronda()
        self.juego.cambiar_estado(EstadoJuego.RONDA)

    def saltar(self):
        """Salta la prueba actual y se queda con su ventaja. Devuelve False si no se podía."""
        p = self.partida
        if self._bloqueo > 0 or not p.prueba_actual.puede_saltarse():
            return False
        prueba = p.prueba_actual
        ventaja = p.saltar_prueba()
        self._inicio_sello[prueba] = self.tiempo
        self._bloqueo = 0.9
        rect = self._rect_tarjeta(p.pruebas_de_la_etapa().index(prueba))
        self.efectos.chispas(rect.center, 26, (estilo.ORO_CLARO, estilo.BLANCO, estilo.VERDE_CLARO), 380, 1.0, 4)
        self.efectos.texto(ventaja.nombre, (rect.centerx, rect.y + 90), estilo.ORO_CLARO, 36, 1.6, 90)
        if p.indice_prueba >= len(p.pruebas):  # no puede pasar: el último Guardián no se salta
            return True
        self.juego.fondo.cambiar_etapa(*p.paisaje())   # el paisaje pasa al de la prueba siguiente
        return True

    # ------------------------------------------------------------ eventos
    def gestionar_evento(self, evento):
        p = self.partida
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.boton_jugar.contiene(evento.pos):
                self.boton_jugar.pulsar()
                self.jugar()
            elif self.boton_saltar.contiene(evento.pos):
                self.boton_saltar.pulsar()
                self.saltar()
        elif evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.jugar()
            elif evento.key == pygame.K_s and p.prueba_actual.puede_saltarse():
                self.saltar()
            elif evento.key == pygame.K_ESCAPE:
                self.juego.volver_al_menu()

    def actualizar(self, dt):
        super().actualizar(dt)
        self._bloqueo = max(0.0, self._bloqueo - dt)
        activa = self._bloqueo <= 0 and self.tiempo > 0.7
        self.boton_jugar.habilitado = activa
        self.boton_saltar.habilitado = activa and self.partida.prueba_actual.puede_saltarse()

    # ------------------------------------------------------------ dibujo
    @staticmethod
    def _rect_tarjeta(i):
        x0 = (config.ANCHO - (3 * ANCHO_TARJETA + 2 * SEPARACION)) // 2
        return pygame.Rect(x0 + i * (ANCHO_TARJETA + SEPARACION), Y_TARJETAS, ANCHO_TARJETA, ALTO_TARJETA)

    def dibujar(self, lienzo):
        p = self.partida
        raton = self.juego.raton()
        t = self.tiempo

        # cabecera con la etapa
        caida = entrada(t, 0.0, 0.6)
        y = -120 + 142 * caida
        self._panel(lienzo, (390, y - 2, 500, 102), radio=18)
        self._texto(lienzo, f"ETAPA {p.etapa} DE {len(config.ETAPAS)}", (640, y + 24), 20, estilo.TINTA_SUAVE)
        self._texto(lienzo, config.ETAPAS[p.etapa - 1].upper(), (640, y + 66), 40, estilo.LACRE, "centro", "titulo")

        pruebas = p.pruebas_de_la_etapa()
        for i, prueba in enumerate(pruebas):
            actual = prueba is p.prueba_actual
            self._dibujar_tarjeta(lienzo, i, prueba, actual, raton)

        self._dibujar_pie(lienzo, raton)
        self.efectos.dibujar(lienzo)

    def _dibujar_tarjeta(self, lienzo, i, prueba, actual, raton):
        t = self.tiempo
        r = self._rect_tarjeta(i)
        aparece = entrada(t, 0.25 + 0.14 * i, 0.7)
        r.y += round((1 - aparece) * 560)
        pendiente = prueba.estado == EstadoPrueba.PENDIENTE
        if actual:
            r.y -= round(16 + math.sin(t * 2.2) * 4)
        elif pendiente:
            r.y += 18   # las pruebas que aún no tocan quedan más abajo

        tarjeta = pygame.Surface((r.w + 40, r.h + 40), pygame.SRCALPHA)
        sobre = pygame.Rect(20, 20, r.w, r.h)
        self._panel(tarjeta, sobre, radio=18, tono=estilo.PERGAMINO_CLARO)
        color = COLOR_TIPO[prueba.tipo]
        cx = sobre.centerx
        self._texto(tarjeta, prueba.tipo.nombre.upper(), (cx, sobre.y + 44), 32, color, "centro", "titulo")
        pygame.draw.line(tarjeta, color, (sobre.x + 40, sobre.y + 72), (sobre.right - 40, sobre.y + 72), 2)

        icono = ICONO_JEFE.get(prueba.jefe.nombre) if prueba.jefe else ICONO_TIPO[prueba.tipo]
        tarjeta.blit(_icono(icono, 96), (cx - 48, sobre.y + 80))
        if prueba.jefe:
            self._texto(tarjeta, prueba.jefe.nombre, (cx, sobre.y + 192), 26, estilo.TINTA, "centro", "titulo")
        else:
            self._texto(tarjeta, "Un tramo del camino", (cx, sobre.y + 192), 22, estilo.TINTA_SUAVE, "centro")

        self._texto(tarjeta, "OBJETIVO", (cx, sobre.y + 222), 16, estilo.TINTA_SUAVE, "centro", "rotulo")
        self._texto(tarjeta, f"{prueba.objetivo} puntos", (cx, sobre.y + 252), 34, estilo.TINTA, "centro", negrita=True)
        self._texto(tarjeta, f"Recompensa: +{prueba.recompensa} anillos", (cx, sobre.y + 284), 19, estilo.ORO, "centro",
                    negrita=True)
        if prueba.jefe:
            for k, linea in enumerate(estilo.envolver(prueba.jefe.descripcion, 20, sobre.w - 56)):
                self._texto(tarjeta, linea, (cx, sobre.y + 324 + k * 24), 20, estilo.LACRE, "centro", negrita=True)
        else:
            v = prueba.ventaja
            self._texto(tarjeta, "Si la saltas:", (cx, sobre.y + 316), 16, estilo.TINTA_SUAVE, "centro")
            self._texto(tarjeta, v.nombre, (cx, sobre.y + 338), 21, estilo.VERDE, "centro", negrita=True)
            for k, linea in enumerate(estilo.envolver(v.descripcion, 17, sobre.w - 50)):
                self._texto(tarjeta, linea, (cx, sobre.y + 360 + k * 20), 17, estilo.TINTA_SUAVE, "centro")

        if not actual:  # las pruebas que no tocan se ven apagadas
            velo = pygame.Surface(sobre.size, pygame.SRCALPHA)
            pygame.draw.rect(velo, (60, 40, 24, 70 if pendiente else 110), velo.get_rect(), border_radius=18)
            tarjeta.blit(velo, sobre.topleft)
        lienzo.blit(tarjeta, (r.x - 20, r.y - 20))

        # sello de "superada" o "saltada"
        if prueba in self._inicio_sello:
            ts = self.tiempo - self._inicio_sello[prueba]
            if ts > 0:
                texto, col = ("SUPERADA", estilo.VERDE) if prueba.estado == EstadoPrueba.SUPERADA else ("SALTADA", estilo.TINTA_SUAVE)
                sello = _sello(texto, col)
                escala = 1 + 1.2 * (1 - salida(ts / 0.22))
                img = pygame.transform.rotozoom(sello, 0, escala) if escala > 1.01 else sello.copy()
                img.set_alpha(round(255 * min(1.0, ts / 0.12)))
                lienzo.blit(img, img.get_rect(center=(r.centerx, r.centery + 40)))

        # botones de la prueba actual
        if actual:
            base = r.y + r.h - 64
            if prueba.puede_saltarse():
                self.boton_jugar.rect.topleft = (r.x + 18, base)
                self.boton_saltar.rect.topleft = (r.right - 18 - 140, base)
                self.boton_saltar.dibujar(lienzo, raton)
            else:
                self.boton_jugar.rect.topleft = (r.centerx - 70, base)
                self.boton_saltar.rect.topleft = (-400, -400)
            self.boton_jugar.dibujar(lienzo, raton)

    def _dibujar_pie(self, lienzo, raton):
        p = self.partida
        aparece = entrada(self.tiempo, 0.9, 0.6)
        desplazamiento = round((1 - aparece) * 200)
        # comodines
        self._texto(lienzo, f"Tus comodines ({len(p.comodines)}/{config.MAX_COMODINES})", (40, 604 + desplazamiento),
                    20, estilo.BLANCO, "izq", sombra=estilo.SOMBRA)
        ancho = 62
        encima = self._fila_comodines(lienzo, 40, 618 + desplazamiento, ancho, config.MAX_COMODINES, raton, 10)
        if encima is not None:
            self._info_comodin(lienzo, p.comodines[encima], pygame.Rect(400, 596, 360, 112))
        # anillos y ventajas guardadas
        self._panel(lienzo, (800, 600 + desplazamiento, 440, 100), radio=16)
        self._texto(lienzo, f"Anillos: {p.dinero}", (824, 626 + desplazamiento), 26, estilo.ORO, "izq", negrita=True)
        ventajas = []
        if p.manos_extra:
            ventajas.append(f"+{p.manos_extra} mano")
        if p.descartes_extra:
            ventajas.append(f"+{p.descartes_extra} descartes")
        if p.regalo_pendiente:
            ventajas.append("comodín gratis")
        if p.rebaja_pendiente:
            ventajas.append("tienda a mitad de precio")
        texto = "Ventajas guardadas: " + (", ".join(ventajas) if ventajas else "ninguna")
        for k, linea in enumerate(estilo.envolver(texto, 18, 400)):
            self._texto(lienzo, linea, (824, 660 + k * 22 + desplazamiento), 18, estilo.TINTA, "izq")
