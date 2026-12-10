"""Ventana de ayuda que se abre encima de cualquier pantalla: las reglas y la tabla de manos."""
from functools import lru_cache

import pygame

from . import estilo
from .arte import Arte
from .boton import Boton
from .carta import Carta
from .estado_juego import EstadoJuego
from .evaluador_manos import EvaluadorManos
from .palo import Palo
from .pantalla import Pantalla, entrada
from .tipo_mano import TipoMano

PANEL = pygame.Rect(140, 30, 1000, 668)
REGLAS, MANOS = 0, 1

E, N, H, O = Palo.ELFO, Palo.ENANO, Palo.HOBBIT, Palo.ORCO
# una mano de ejemplo de cada tipo, de la mejor a la más floja: (rango, palo)
EJEMPLOS = (
    (TipoMano.ESCALERA_COLOR, ((10, E), (9, E), (8, E), (7, E), (6, E))),
    (TipoMano.POKER, ((12, E), (12, N), (12, H), (12, O), (4, N))),
    (TipoMano.FULL, ((13, N), (13, H), (13, O), (5, E), (5, N))),
    (TipoMano.COLOR, ((14, H), (11, H), (8, H), (6, H), (3, H))),
    (TipoMano.ESCALERA, ((9, E), (8, O), (7, N), (6, H), (5, E))),
    (TipoMano.TRIO, ((8, O), (8, E), (8, N), (13, H), (2, O))),
    (TipoMano.DOBLE_PAREJA, ((11, N), (11, E), (4, H), (4, O), (14, E))),
    (TipoMano.PAREJA, ((10, H), (10, O), (13, E), (6, N), (3, H))),
    (TipoMano.CARTA_ALTA, ((14, N), (12, H), (9, E), (6, O), (3, N))),
)

PARRAFOS = (
    ("El viaje", "Son cuatro etapas y en cada una hay tres pruebas. En cada prueba tienes que llegar a los puntos "
                 "del objetivo antes de quedarte sin manos."),
    ("Jugar", "Elige hasta 5 cartas y pulsa JUGAR. Solo puntúan las que forman la jugada: "
              "(puntos de la mano + valor de las cartas) × multiplicador."),
    ("Descartar", "Cambia las cartas elegidas por otras nuevas sin gastar una mano."),
    ("Saltar", "La Senda y la Travesía se pueden saltar a cambio de una ventaja. El Guardián es obligatorio "
               "y tiene una regla especial."),
    ("Tienda", "Con los anillos compras comodines, que mejoran la puntuación, y cantos, que suben de nivel "
               "un tipo de mano para toda la partida."),
    ("Teclas", "1 a 8 eligen cartas · Enter juega · D descarta · H abre esta ayuda · Esc la cierra."),
)


@lru_cache(maxsize=None)
def carta_pequena(carta, puntua):
    """Miniatura de una carta; las que no puntúan se ven apagadas."""
    img = pygame.transform.smoothscale(Arte.sprite_carta(carta), (34, 47)).copy()
    if not puntua:
        img.set_alpha(80)
    return img


def ejemplo(tipo):
    """Las cartas de ejemplo de un tipo de mano, cada una con si puntúa o no."""
    cartas = [Carta(rango, palo) for rango, palo in dict(EJEMPLOS)[tipo]]
    puntuan = EvaluadorManos.evaluar(cartas).cartas_puntuan
    return [(carta, carta in puntuan) for carta in cartas]


class Ayuda(Pantalla):
    def __init__(self, juego):
        super().__init__(juego)
        self.visible = False
        self.pestana = REGLAS
        self.boton_reglas = Boton((330, 112, 260, 40), "CÓMO JUGAR", "verde", 18)
        self.boton_manos = Boton((690, 112, 260, 40), "TABLA DE MANOS", "violeta", 18)
        self.boton_cerrar = Boton((1000, 52, 118, 40), "CERRAR", "rojo", 16)

    def abrir(self, pestana=REGLAS):
        self.al_entrar()
        self.visible = True
        self.pestana = pestana

    def cerrar(self):
        self.visible = False

    def cambiar_pestana(self, pestana):
        if pestana != self.pestana:
            self.pestana = pestana
            self.tiempo = 0.25   # los renglones vuelven a entrar, sin repetir la caída del panel

    def gestionar_evento(self, evento):
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.boton_cerrar.contiene(evento.pos):
                self.cerrar()
            elif self.boton_reglas.contiene(evento.pos):
                self.boton_reglas.pulsar()
                self.cambiar_pestana(REGLAS)
            elif self.boton_manos.contiene(evento.pos):
                self.boton_manos.pulsar()
                self.cambiar_pestana(MANOS)
        elif evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_ESCAPE, pygame.K_h):
                self.cerrar()
            elif evento.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_TAB):
                self.cambiar_pestana(MANOS if self.pestana == REGLAS else REGLAS)

    def dibujar(self, lienzo):
        raton = self.juego.raton()
        t = self.tiempo
        self._oscurecer(lienzo, round(180 * min(1.0, t / 0.2)))
        bajada = round((1 - entrada(t, 0.0, 0.45)) * -720)
        self._panel(lienzo, PANEL.move(0, bajada), radio=22, tono=estilo.PERGAMINO_CLARO)
        self._texto(lienzo, "EL LIBRO DEL VIAJERO", (640, 72 + bajada), 34, estilo.LACRE, "centro", "titulo")
        for boton, pestana in ((self.boton_reglas, REGLAS), (self.boton_manos, MANOS)):
            boton.dibujar(lienzo, raton)
            if self.pestana == pestana:   # subrayado dorado en la pestaña abierta
                pygame.draw.rect(lienzo, estilo.ORO, (boton.rect.x + 20, boton.rect.bottom + 6, boton.rect.w - 40, 4),
                                 border_radius=2)
        self.boton_cerrar.dibujar(lienzo, raton)
        if self.pestana == REGLAS:
            self._dibujar_reglas(lienzo)
        else:
            self._dibujar_manos(lienzo)

    def _dibujar_reglas(self, lienzo):
        y = 188
        for i, (titulo, texto) in enumerate(PARRAFOS):
            lado = round((1 - entrada(self.tiempo, 0.2 + 0.07 * i, 0.4)) * 900)
            self._texto(lienzo, titulo, (200 + lado, y + 12), 24, estilo.LACRE, "izq", "titulo")
            lineas = estilo.envolver(texto, 20, 700)
            for k, linea in enumerate(lineas):
                self._texto(lienzo, linea, (380 + lado, y + 12 + k * 27), 20, estilo.TINTA, "izq")
            y += max(2, len(lineas)) * 27 + 24
            if i < len(PARRAFOS) - 1:
                pygame.draw.line(lienzo, estilo.PERGAMINO_OSCURO, (200 + lado, y - 13), (1080 + lado, y - 13), 1)

    def valores(self, tipo):
        """(nivel, puntos, multiplicador) que se enseñan en la tabla para un tipo de mano."""
        if self.juego.estado == EstadoJuego.MENU:   # en el menú no hay viaje en marcha: valores de salida
            return 1, tipo.puntos_base, tipo.multiplicador
        return (self.partida.nivel_de(tipo), *self.partida.valores_de(tipo))

    def _dibujar_manos(self, lienzo):
        for texto, x in (("MANO", 190), ("EJEMPLO", 470), ("NIVEL", 690), ("PUNTOS", 840), ("MULT.", 990)):
            self._texto(lienzo, texto, (x, 180), 14, estilo.TINTA_SUAVE, "izq", "rotulo")
        for i, (tipo, _) in enumerate(EJEMPLOS):
            lado = round((1 - entrada(self.tiempo, 0.2 + 0.04 * i, 0.4)) * 900)
            y = 220 + i * 52
            nivel, puntos, mult = self.valores(tipo)
            if i % 2 == 0:
                pygame.draw.rect(lienzo, estilo.PERGAMINO, (170 + lado, y - 25, 940, 50), border_radius=10)
            self._texto(lienzo, tipo.nombre, (190 + lado, y), 21, estilo.TINTA, "izq", negrita=True)
            for k, (carta, puntua) in enumerate(ejemplo(tipo)):
                lienzo.blit(carta_pequena(carta, puntua), (470 + lado + k * 38, y - 23))
            self._texto(lienzo, str(nivel), (712 + lado, y), 22, estilo.VIOLETA if nivel > 1 else estilo.TINTA_SUAVE,
                        "centro", negrita=True)
            self._texto(lienzo, str(puntos), (872 + lado, y), 24, estilo.AZUL, "centro", negrita=True)
            self._texto(lienzo, f"×{mult}", (1014 + lado, y), 24, estilo.LACRE, "centro", negrita=True)
