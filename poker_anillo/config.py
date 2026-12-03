"""Reglas de la partida. Cambiar un número aquí cambia el juego entero."""
from pathlib import Path

# Cada ronda
MANOS_POR_RONDA = 4
DESCARTES_POR_RONDA = 3
CARTAS_EN_MANO = 8
MAX_CARTAS_JUGADAS = 5

# El viaje tiene 4 etapas y en cada una hay tres pruebas: Senda, Travesía y Guardián.
ETAPAS = ("La Comarca", "Moria", "Minas Tirith", "Monte del Destino")
PRUEBAS_POR_ETAPA = 3

# Puntos que hay que conseguir en cada prueba, en orden. Superar la última gana la partida.
OBJETIVOS = (100, 140, 200,
             260, 340, 460,
             600, 760, 960,
             1250, 1600, 2200)
RONDAS_PARA_GANAR = len(OBJETIVOS)

# Dinero y tienda
DINERO_INICIAL = 4
RECOMPENSA_POR_MANO = 1     # anillos extra por cada mano que sobre al superar una prueba
MONEDAS_VENTAJA = 6         # lo que da la ventaja de anillos al saltar una prueba
OFERTAS_TIENDA = 3
PRECIO_REROLL = 2
MAX_COMODINES = 5

# Ventana
TITULO = "Póker del Anillo"
ANCHO = 1280
ALTO = 720
FPS = 60

# Pruebas superadas en la mejor partida (se guarda aquí, junto al proyecto)
FICHERO_RECORD = Path(__file__).resolve().parent.parent / "record.txt"
