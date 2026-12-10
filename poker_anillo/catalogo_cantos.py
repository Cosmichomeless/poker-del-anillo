"""Los cantos que pueden aprenderse, uno por cada tipo de mano."""
from .canto import Canto
from .tipo_mano import TipoMano

# (nombre, tipo de mano, puntos por nivel, multiplicador por nivel, precio)
_CANTOS = (
    ("Canto del Caminante", TipoMano.CARTA_ALTA, 10, 1, 2),
    ("Canto de los Compañeros", TipoMano.PAREJA, 12, 1, 3),
    ("Balada de los Dos Árboles", TipoMano.DOBLE_PAREJA, 15, 1, 3),
    ("Himno de los Tres", TipoMano.TRIO, 18, 2, 4),
    ("Marcha del Paso Alto", TipoMano.ESCALERA, 22, 2, 4),
    ("Canto de los Estandartes", TipoMano.COLOR, 22, 2, 4),
    ("Himno de Durin", TipoMano.FULL, 25, 2, 5),
    ("Cantar de la Marca", TipoMano.POKER, 30, 3, 5),
    ("La Gran Música", TipoMano.ESCALERA_COLOR, 40, 4, 6),
)


def crear_cantos():
    """Devuelve una lista nueva con todos los cantos."""
    return [Canto(*datos) for datos in _CANTOS]


def canto_de(tipo):
    """El canto que mejora ese tipo de mano."""
    return next(c for c in crear_cantos() if c.tipo == tipo)
