"""Los comodines que pueden aparecer en la tienda."""
from .comodin_multiplicador import ComodinMultiplicador
from .comodin_palo import ComodinPalo
from .comodin_puntos import ComodinPuntos
from .comodin_tipo_mano import ComodinTipoMano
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
    ]
