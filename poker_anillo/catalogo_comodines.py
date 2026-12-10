"""Los comodines que pueden aparecer en la tienda."""
from .comodin_anillos import ComodinAnillos
from .comodin_descartes import ComodinDescartes
from .comodin_factor import ComodinFactor
from .comodin_figuras import ComodinFiguras
from .comodin_guardian import ComodinGuardian
from .comodin_multiplicador import ComodinMultiplicador
from .comodin_palo import ComodinPalo
from .comodin_pocas_cartas import ComodinPocasCartas
from .comodin_puntos import ComodinPuntos
from .comodin_tipo_mano import ComodinTipoMano
from .comodin_ultima_mano import ComodinUltimaMano
from .palo import Palo
from .tipo_mano import TipoMano


def crear_catalogo():
    """Devuelve una lista nueva con un ejemplar de cada comodín (así no se comparten entre partidas)."""
    return [
        ComodinPuntos("Lembas", "+30 puntos base", 3, "lembas", 30),
        ComodinPuntos("Mithril", "+50 puntos base", 5, "mithril", 50),
        ComodinMultiplicador("Dardo", "+2 al multiplicador", 4, "dardo", 2),
        ComodinMultiplicador("Anillo Único", "+4 al multiplicador", 7, "anillo", 4),
        ComodinPalo("Hoja de Lórien", "+1 de multiplicador por cada Elfos que puntúe", 4, "hoja_lorien",
                    Palo.ELFO, 1),
        ComodinPalo("Hacha de Gimli", "+1 de multiplicador por cada Enanos que puntúe", 4, "hacha",
                    Palo.ENANO, 1),
        ComodinPalo("Pipa de Bilbo", "+1 de multiplicador por cada Hobbits que puntúe", 4, "pipa",
                    Palo.HOBBIT, 1),
        ComodinPalo("Ojo de Sauron", "+1 de multiplicador por cada Orcos que puntúe", 4, "ojo",
                    Palo.ORCO, 1),
        ComodinTipoMano("Frodo y Sam", "+3 al multiplicador con Pareja", 4, "frodo_sam",
                        TipoMano.PAREJA, 3),
        ComodinTipoMano("Los Tres Cazadores", "+4 al multiplicador con Trío", 5, "cazadores",
                        TipoMano.TRIO, 4),
        ComodinTipoMano("Escaleras de Cirith Ungol", "+5 al multiplicador con Escalera", 6, "escaleras",
                        TipoMano.ESCALERA, 5),
        ComodinTipoMano("Jinetes de Rohan", "+5 al multiplicador con Color", 6, "jinetes",
                        TipoMano.COLOR, 5),
        ComodinTipoMano("Pony Pisador", "+4 al multiplicador con Doble pareja", 4, "jarra",
                        TipoMano.DOBLE_PAREJA, 4),
        ComodinTipoMano("Concilio de Elrond", "+8 al multiplicador con Full", 6, "concilio",
                        TipoMano.FULL, 8),
        ComodinTipoMano("Palantír", "+12 al multiplicador con Póker", 6, "palantir",
                        TipoMano.POKER, 12),
        ComodinAnillos("Tesoro de Erebor", "+1 al multiplicador por cada 5 anillos que tengas (hasta +6)", 6,
                       "tesoro", 5, 6),
        ComodinUltimaMano("Cuerno de Gondor", "+10 al multiplicador en tu última mano", 5, "cuerno", 10),
        ComodinGuardian("Luz de Eärendil", "+6 al multiplicador contra los Guardianes", 5, "frasco", 6),
        ComodinPocasCartas("Capa Élfica", "+5 al multiplicador si juegas 3 cartas o menos", 4, "capa", 3, 5),
        ComodinDescartes("Mapa de Thrór", "+15 puntos base por cada descarte sin usar", 4, "mapa", 15),
        ComodinFiguras("Corona de Durin", "+20 puntos base por cada J, Q o K que puntúe", 5, "corona", 20),
        ComodinFactor("Bastón de Gandalf", "Multiplica por 1,5 el multiplicador", 9, "baston", 1.5),
    ]
