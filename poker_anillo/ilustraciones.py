"""Dibujos de tinta de los palos y de los comodines.

Cada función pinta en un cuadrado de 120x120 con un `Pincel` y no sabe nada del tamaño final:
`arte.py` los reduce o los amplía según haga falta.
"""
import math

from .dibujo import aclarar, curva, girar, oscurecer
from .estilo import TINTA

LADO = 120
CENTRO = (60, 60)

# colores de cada palo
COLOR_ELFO = (58, 102, 140)
COLOR_ENANO = (150, 56, 38)
COLOR_HOBBIT = (72, 108, 58)
COLOR_ORCO = (56, 40, 52)
MADERA = (130, 88, 52)
ACERO = (170, 180, 194)
ORO = (214, 164, 52)


# ------------------------------------------------------------ piezas reutilizables
def _hoja(p, color, angulo=0, vena=True):
    """Hoja alargada con su vena central."""
    superior = curva((22, 98), (18, 30), (98, 22))
    inferior = curva((98, 22), (102, 92), (22, 98))
    puntos = superior + inferior[1:]
    venas = [(30, 90), (90, 30)]
    if angulo:
        superior = girar(superior, CENTRO, angulo)
        inferior = girar(inferior, CENTRO, angulo)
        puntos = girar(puntos, CENTRO, angulo)
        venas = girar(venas, CENTRO, angulo)
    p.poligono(superior, aclarar(color, 0.18))   # el lado que recibe la luz
    p.poligono(inferior, oscurecer(color, 0.22))  # el lado en sombra
    p.poligono(puntos, None, TINTA, 3.6)
    if vena:
        p.linea(venas[0], venas[1], aclarar(color, 0.55), 2.2)
        for t in (0.3, 0.5, 0.7):
            x = venas[0][0] + (venas[1][0] - venas[0][0]) * t
            y = venas[0][1] + (venas[1][1] - venas[0][1]) * t
            lados = girar([(x + 9, y + 9), (x - 9, y - 9)], (x, y), 0)
            p.linea((x, y), lados[0], aclarar(color, 0.4), 1.6)
            p.linea((x, y), lados[1], aclarar(color, 0.4), 1.6)


def _ojo(p):
    """El Ojo de Sauron: un ojo de llama con la pupila vertical."""
    llamas = [(60, 6), (72, 24), (88, 10), (92, 32), (112, 28), (100, 48), (106, 72), (60, 100),
              (14, 72), (20, 48), (8, 28), (28, 32), (32, 10), (48, 24)]
    p.poligono(llamas, (190, 52, 28), TINTA, 3)
    almendra = curva((12, 60), (60, 8), (108, 60)) + curva((108, 60), (60, 112), (12, 60))[1:]
    p.poligono(almendra, (244, 178, 44), TINTA, 3.4)
    p.circulo((60, 60), 22, (236, 112, 28), TINTA, 2)
    p.elipse((53, 32, 14, 56), (24, 14, 14), TINTA, 1.6)
    p.circulo((54, 50), 3, (255, 236, 160))


# ------------------------------------------------------------ palos
def elfo(p):
    _hoja(p, COLOR_ELFO)


def enano(p):
    """Martillo de guerra enano."""
    mango = girar([(54, 36), (66, 36), (66, 108), (54, 108)], CENTRO, 28)
    p.poligono(mango, MADERA, TINTA, 3)
    for y in (60, 76, 92):  # vendas del mango
        a, b = girar([(54, y), (66, y)], CENTRO, 28)
        p.linea(a, b, oscurecer(MADERA, 0.4), 2)
    cabeza = girar([(22, 12), (98, 12), (98, 46), (22, 46)], CENTRO, 28)
    p.poligono(cabeza, COLOR_ENANO, TINTA, 3.4)
    brillo = girar([(30, 19), (90, 19)], CENTRO, 28)
    p.linea(brillo[0], brillo[1], aclarar(COLOR_ENANO, 0.5), 3)
    sombra_cabeza = girar([(26, 40), (94, 40)], CENTRO, 28)
    p.linea(sombra_cabeza[0], sombra_cabeza[1], oscurecer(COLOR_ENANO, 0.35), 4)
    for x in (44, 60, 76):  # runas grabadas en la cabeza
        a, b, c = girar([(x - 3, 25), (x + 3, 33), (x - 3, 36)], CENTRO, 28)
        p.lineas([a, b, c], oscurecer(COLOR_ENANO, 0.5), 1.8)
    for x in (30, 90):  # remaches
        c = girar([(x, 29)], CENTRO, 28)[0]
        p.circulo(c, 3, aclarar(COLOR_ENANO, 0.45), TINTA, 1.4)


def hobbit(p):
    """Puerta redonda y verde de Bolsón Cerrado."""
    p.circulo(CENTRO, 54, (120, 84, 50), TINTA, 3.4)
    p.circulo(CENTRO, 45, COLOR_HOBBIT, TINTA, 2.6)
    for x in (-30, -15, 0, 15, 30):  # tablas
        alto = math.sqrt(45 ** 2 - x ** 2) - 4
        p.linea((60 + x, 60 - alto), (60 + x, 60 + alto), oscurecer(COLOR_HOBBIT, 0.35), 1.6)
    for y in (36, 84):  # bisagras de hierro
        p.rect((20, y, 22, 6), (60, 54, 48), TINTA, 1.4, radio=2)
    arco = [(60 + 38 * math.cos(math.radians(a)), 60 + 38 * math.sin(math.radians(a))) for a in range(200, 262, 6)]
    p.lineas(arco, aclarar(COLOR_HOBBIT, 0.45), 2.4)   # brillo en el borde
    p.circulo((60, 66), 9, ORO, TINTA, 2.4)
    p.circulo((57, 63), 2.6, aclarar(ORO, 0.7))


def orco(p):
    _ojo(p)


EMBLEMAS = {"ELFO": elfo, "ENANO": enano, "HOBBIT": hobbit, "ORCO": orco}
COLORES_PALO = {"ELFO": COLOR_ELFO, "ENANO": COLOR_ENANO, "HOBBIT": COLOR_HOBBIT, "ORCO": COLOR_ORCO}


# ------------------------------------------------------------ comodines
def lembas(p):
    p.poligono([(98, 50), (112, 58), (106, 82), (92, 78)], (238, 218, 160), TINTA, 2.6)   # el pan
    p.rect((14, 40, 82, 46), (120, 172, 90), TINTA, 3.2, radio=10)
    for x in (30, 70):
        p.linea((x, 44), (x + 8, 82), (84, 132, 62), 2)  # nervios de la hoja
    p.rect((50, 36, 14, 54), (214, 186, 112), TINTA, 2.6, radio=3)  # la cinta
    p.linea((57, 36), (57, 26), TINTA, 2.4)
    p.linea((57, 36), (68, 28), TINTA, 2.4)


def mithril(p):
    hexagono = [(60, 8), (102, 34), (102, 84), (60, 112), (18, 84), (18, 34)]
    p.poligono(hexagono, (176, 202, 226), TINTA, 3.4)
    p.poligono([(60, 8), (102, 34), (60, 60)], (226, 240, 252))
    p.poligono([(18, 34), (60, 60), (18, 84)], (150, 178, 208))
    p.poligono([(60, 60), (102, 84), (60, 112), (18, 84)], (120, 150, 188))
    p.poligono(hexagono, None, TINTA, 3.4)
    p.lineas([(18, 34), (60, 60), (102, 34)], TINTA, 1.8)
    p.linea((60, 60), (60, 112), TINTA, 1.8)


def dardo(p):
    p.linea((24, 100), (86, 36), MADERA, 6)
    p.poligono(girar([(96, 14), (78, 38), (90, 46)], (86, 36), 0), ACERO, TINTA, 2.6)
    p.poligono([(24, 100), (10, 92), (14, 78), (36, 88)], (190, 52, 42), TINTA, 2.2)
    p.poligono([(24, 100), (32, 112), (46, 106), (36, 88)], (244, 236, 212), TINTA, 2.2)


def anillo(p):
    p.circulo((60, 62), 46, TINTA)
    p.circulo((60, 62), 42, ORO)
    p.circulo((60, 62), 25, TINTA)
    p.circulo((60, 62), 22, (0, 0, 0, 0))
    for r, color in ((34, aclarar(ORO, 0.55)), (28, oscurecer(ORO, 0.25))):
        arco = [(60 + r * math.cos(math.radians(a)), 62 + r * math.sin(math.radians(a))) for a in range(200, 262, 6)]
        p.lineas(arco, color, 3)
    p.circulo((60, 62), 42, None, TINTA, 2.4)


def hoja_lorien(p):
    _hoja(p, (214, 178, 70), angulo=-12)
    p.linea((22, 98), (12, 110), TINTA, 3)


def hacha(p):
    p.poligono(girar([(52, 12), (62, 12), (62, 110), (52, 110)], CENTRO, 18), MADERA, TINTA, 3)
    filo = [(60, 18)] + curva((60, 18), (118, 38), (60, 74))[1:] + [(60, 18)]
    p.poligono(girar(filo, CENTRO, 18), ACERO, TINTA, 3.2)
    a, b = girar([(70, 34), (88, 48)], CENTRO, 18)
    p.linea(a, b, (232, 238, 246), 3)


def ojo(p):
    _ojo(p)


def pipa(p):
    p.poligono([(28, 66), (60, 66), (70, 98), (34, 100)], (112, 74, 44), TINTA, 3)      # el hornillo
    p.rect((26, 58, 38, 12), (146, 100, 60), TINTA, 2.6, radio=4)
    p.lineas(curva((62, 90), (96, 100), (106, 70)), MADERA, 7)                          # la boquilla
    p.lineas(curva((62, 90), (96, 100), (106, 70)), TINTA, 1.4)
    for i, (x, y) in enumerate(((44, 48), (52, 32), (44, 16))):                          # el humo
        p.circulo((x, y), 8 - i, (214, 214, 214, 200), (150, 150, 150), 1.6)


def frodo_sam(p):
    for (x, y), pelo in (((42, 70), (70, 44, 26)), ((80, 62), (150, 104, 56))):
        p.circulo((x, y - 8), 25, pelo, TINTA, 2.6)
        p.circulo((x, y), 23, (240, 204, 160), TINTA, 2.6)
        p.circulo((x - 8, y - 2), 2.8, TINTA)
        p.circulo((x + 8, y - 2), 2.8, TINTA)
        p.lineas(curva((x - 8, y + 9), (x, y + 17), (x + 8, y + 9)), TINTA, 2)
        p.circulo((x - 15, y + 7), 4, (232, 150, 120, 150))
        p.circulo((x + 15, y + 7), 4, (232, 150, 120, 150))


def cazadores(p):
    arco = curva((44, 8), (-6, 60), (44, 112))
    p.lineas(arco, MADERA, 7)
    p.lineas(arco, TINTA, 1.4)
    p.linea((44, 8), (44, 112), (230, 220, 196), 2)
    p.linea((30, 60), (108, 60), (146, 110, 70), 4)
    p.poligono([(116, 60), (98, 50), (98, 70)], ACERO, TINTA, 2.4)
    p.poligono([(30, 60), (20, 50), (36, 52)], (190, 52, 42), TINTA, 2)
    p.poligono([(30, 60), (20, 70), (36, 68)], (190, 52, 42), TINTA, 2)


def escaleras(p):
    escalones = [(12, 104), (12, 84), (36, 84), (36, 64), (60, 64), (60, 44), (84, 44), (84, 24), (108, 24), (108, 104)]
    p.poligono(escalones, (156, 150, 140), TINTA, 3.4)
    for (x, y) in ((12, 84), (36, 64), (60, 44), (84, 24)):
        p.linea((x, y), (x + 24, y), (214, 208, 196), 3)
    p.lineas([(36, 84), (36, 104)], oscurecer((156, 150, 140), 0.3), 1.6)
    p.lineas([(60, 64), (60, 104)], oscurecer((156, 150, 140), 0.3), 1.6)
    p.lineas([(84, 44), (84, 104)], oscurecer((156, 150, 140), 0.3), 1.6)


def jinetes(p):
    capa = [(60, 10), (86, 38), (102, 108), (18, 108), (34, 38)]
    p.poligono(capa, (54, 46, 66), TINTA, 3.4)
    p.linea((60, 30), (60, 108), (36, 30, 46), 2)
    p.elipse((44, 24, 32, 38), (14, 10, 18), TINTA, 2)
    p.circulo((54, 44), 3.2, (230, 60, 40))
    p.circulo((66, 44), 3.2, (230, 60, 40))
    p.linea((100, 26), (100, 112), MADERA, 4)
    p.poligono([(100, 8), (94, 28), (106, 28)], ACERO, TINTA, 2)


def lira(p):
    """Lira élfica: el dibujo de los cantos."""
    for lado in (1, -1):
        x = lambda v: 60 + lado * (v - 60)
        brazo = curva((x(44), 92), (x(6), 62), (x(30), 18))
        p.lineas(brazo, ORO, 9)
        p.lineas(brazo, TINTA, 1.4)
        p.circulo((x(30), 18), 7, aclarar(ORO, 0.4), TINTA, 2)
    p.rect((26, 28, 68, 8), MADERA, TINTA, 2.2, radio=3)
    p.rect((36, 88, 48, 16), oscurecer(ORO, 0.2), TINTA, 3, radio=6)
    for x_cuerda in (44, 52, 60, 68, 76):
        p.linea((x_cuerda, 36), (x_cuerda, 88), (92, 70, 50), 1.8)
    p.circulo((100, 74), 6, TINTA)
    p.linea((105, 74), (105, 48), TINTA, 3)
    p.linea((105, 48), (115, 54), TINTA, 3)


def tesoro(p):
    """Montón de oro con una gema."""
    for cx, cy in ((30, 92), (56, 98), (84, 94), (42, 76), (70, 78)):
        p.elipse((cx - 22, cy - 11, 44, 22), ORO, TINTA, 2.4)
        p.elipse((cx - 13, cy - 7, 26, 10), None, oscurecer(ORO, 0.3), 1.6)
    p.poligono([(56, 22), (80, 42), (56, 70), (32, 42)], (92, 160, 210), TINTA, 3)
    p.poligono([(56, 22), (68, 42), (44, 42)], (190, 228, 248), TINTA, 1.4)


def cuerno(p):
    """Cuerno de guerra con abrazaderas de plata."""
    cuerpo = curva((16, 30), (30, 108), (106, 90)) + curva((100, 62), (52, 72), (44, 22))
    p.poligono(cuerpo, (232, 214, 176), TINTA, 3.4)
    p.elipse((10, 16, 40, 22), (96, 66, 44), TINTA, 3)                 # la boca ancha
    for a, b in (((26, 62), (56, 50)), ((52, 86), (68, 62))):
        p.linea(a, b, ACERO, 8)
        p.linea(a, b, TINTA, 1.4)
    p.circulo((104, 76), 8, ORO, TINTA, 2.4)


def frasco(p):
    """El frasco con la luz de la estrella."""
    for k in range(8):
        a = math.tau * k / 8
        p.linea((60 + 38 * math.cos(a), 70 + 38 * math.sin(a)), (60 + 54 * math.cos(a), 70 + 54 * math.sin(a)),
                (232, 190, 70), 3)
    p.circulo((60, 70), 34, (196, 226, 244), TINTA, 3.4)
    p.circulo((60, 70), 18, (255, 252, 214))
    p.rect((49, 22, 22, 20), (170, 196, 216), TINTA, 2.8, radio=4)
    p.rect((46, 12, 28, 13), MADERA, TINTA, 2.6, radio=4)
    p.circulo((48, 58), 6, (255, 255, 255, 220))


def capa(p):
    """Capa élfica con su broche en forma de hoja."""
    tela = [(42, 14), (78, 14), (96, 44), (108, 106), (60, 98), (12, 106), (24, 44)]
    p.poligono(tela, (92, 118, 92), TINTA, 3.4)
    for x in (36, 60, 84):
        p.linea((60 + (x - 60) * 0.35, 42), (x, 96), (62, 84, 66), 2.4)
    p.poligono(curva((44, 34), (60, 14), (78, 34)) + curva((78, 34), (60, 54), (44, 34))[1:], (118, 176, 106), TINTA, 2.6)
    p.linea((46, 34), (76, 34), TINTA, 1.8)


def mapa(p):
    """Mapa viejo con una montaña y el camino marcado."""
    p.poligono([(14, 24), (44, 14), (76, 26), (106, 16), (106, 96), (76, 106), (44, 94), (14, 104)],
               (236, 216, 166), TINTA, 3.4)
    for a, b in (((44, 14), (44, 94)), ((76, 26), (76, 106))):
        p.linea(a, b, (178, 152, 108), 2)
    p.poligono([(66, 66), (82, 36), (98, 66)], (128, 118, 112), TINTA, 2.4)
    for x, y in ((26, 86), (34, 74), (46, 70), (56, 76), (68, 80)):
        p.circulo((x, y), 3, (170, 48, 36))
    p.linea((82, 74), (94, 86), (170, 48, 36), 4)
    p.linea((94, 74), (82, 86), (170, 48, 36), 4)


def corona(p):
    """Corona enana de siete puntas."""
    p.poligono([(16, 92), (10, 36), (34, 58), (44, 24), (60, 52), (76, 24), (86, 58), (110, 36), (104, 92)],
               ORO, TINTA, 3.4)
    p.rect((16, 78, 88, 18), oscurecer(ORO, 0.2), TINTA, 2.8, radio=4)
    for x, color in ((34, (180, 52, 42)), (60, (80, 140, 200)), (86, (180, 52, 42))):
        p.circulo((x, 87), 6, color, TINTA, 1.8)
    for punta in ((10, 36), (44, 24), (76, 24), (110, 36)):
        p.circulo(punta, 5, aclarar(ORO, 0.4), TINTA, 1.8)


def baston(p):
    """Bastón de mago con una piedra blanca en la punta."""
    p.linea((34, 110), (76, 34), MADERA, 9)
    p.linea((34, 110), (76, 34), TINTA, 1.4)
    p.lineas(curva((76, 34), (104, 22), (86, 6)), MADERA, 6)
    p.lineas(curva((76, 34), (56, 14), (70, 4)), MADERA, 6)
    p.circulo((79, 21), 13, (226, 242, 255), TINTA, 2.6)
    p.circulo((75, 17), 4, (255, 255, 255))
    for a, b in (((98, 40), (112, 46)), ((52, 12), (38, 8)), ((96, 4), (106, -2))):
        p.linea(a, b, (232, 190, 70), 3)


def jarra(p):
    """Jarra de la posada con su espuma."""
    p.lineas(curva((82, 50), (118, 66), (82, 90)), MADERA, 9)
    p.rect((24, 38, 62, 70), (176, 120, 66), TINTA, 3.4, radio=8)
    for y in (52, 92):
        p.rect((24, y, 62, 9), ACERO, TINTA, 2)
    for x in (44, 66):
        p.linea((x, 62), (x, 90), oscurecer(MADERA, 0.25), 2)
    for cx, cy, r in ((34, 36, 13), (52, 28, 16), (72, 34, 14), (84, 40, 9)):
        p.circulo((cx, cy), r, (250, 244, 224), TINTA, 2)
    p.rect((28, 36, 56, 9), (250, 244, 224))


def concilio(p):
    """Pergamino enrollado con el sello del concilio."""
    p.rect((26, 22, 68, 78), (238, 220, 172), TINTA, 3)
    for y in (38, 50, 62):
        p.linea((38, y), (82, y), (150, 124, 86), 2.4)
    for y in (14, 94):
        p.rect((16, y, 88, 15), (214, 188, 134), TINTA, 3, radio=7)
    p.circulo((60, 82), 14, (156, 42, 34), TINTA, 2.6)
    p.circulo((60, 82), 6, None, ORO, 2.6)


def palantir(p):
    """La piedra que ve a lo lejos, sobre su peana."""
    p.poligono([(34, 108), (86, 108), (76, 86), (44, 86)], oscurecer(ORO, 0.2), TINTA, 3)
    p.circulo((60, 54), 42, (34, 28, 48), TINTA, 3.4)
    p.circulo((60, 54), 28, (76, 52, 104))
    p.lineas(curva((42, 66), (60, 28), (80, 56)), (176, 130, 220), 3)
    p.lineas(curva((48, 76), (76, 74), (74, 48)), (130, 90, 180), 2.4)
    p.circulo((46, 38), 7, (230, 222, 246, 210))


COMODINES = {
    "lira": lira,
    "tesoro": tesoro, "cuerno": cuerno, "frasco": frasco, "capa": capa, "mapa": mapa,
    "corona": corona, "baston": baston, "jarra": jarra, "concilio": concilio, "palantir": palantir,
    "lembas": lembas, "mithril": mithril, "dardo": dardo, "anillo": anillo,
    "hoja_lorien": hoja_lorien, "hacha": hacha, "ojo": ojo, "pipa": pipa,
    "frodo_sam": frodo_sam, "cazadores": cazadores, "escaleras": escaleras, "jinetes": jinetes,
}
