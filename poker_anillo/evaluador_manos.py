"""Decide qué mano de póker forman las cartas jugadas."""
from .resultado_mano import ResultadoMano
from .tipo_mano import TipoMano

MAX_CARTAS = 5


class EvaluadorManos:
    @staticmethod
    def evaluar(cartas):
        """Evalúa de 1 a 5 cartas y devuelve un ResultadoMano.

        Escalera, color y full necesitan las 5 cartas. Si no se forma nada,
        puntúa solo la carta más alta.
        """
        if not 1 <= len(cartas) <= MAX_CARTAS:
            raise ValueError(f"Se juegan de 1 a {MAX_CARTAS} cartas, no {len(cartas)}")

        grupos = EvaluadorManos._agrupar_rangos(cartas)
        tamanos = [len(g) for g in grupos]
        completa = len(cartas) == MAX_CARTAS
        color = completa and EvaluadorManos._es_color(cartas)
        escalera = completa and EvaluadorManos._es_escalera(cartas)

        if escalera and color:
            return ResultadoMano(TipoMano.ESCALERA_COLOR, cartas)
        if tamanos[0] == 4:
            return ResultadoMano(TipoMano.POKER, grupos[0])
        if tamanos[:2] == [3, 2]:
            return ResultadoMano(TipoMano.FULL, cartas)
        if color:
            return ResultadoMano(TipoMano.COLOR, cartas)
        if escalera:
            return ResultadoMano(TipoMano.ESCALERA, cartas)
        if tamanos[0] == 3:
            return ResultadoMano(TipoMano.TRIO, grupos[0])
        if tamanos[:2] == [2, 2]:
            return ResultadoMano(TipoMano.DOBLE_PAREJA, grupos[0] + grupos[1])
        if tamanos[0] == 2:
            return ResultadoMano(TipoMano.PAREJA, grupos[0])
        return ResultadoMano(TipoMano.CARTA_ALTA, grupos[0])

    @staticmethod
    def _agrupar_rangos(cartas):
        """Agrupa las cartas por rango. Primero los grupos más grandes y, a igual tamaño, el rango más alto."""
        por_rango = {}
        for carta in cartas:
            por_rango.setdefault(carta.rango, []).append(carta)
        return sorted(por_rango.values(), key=lambda g: (len(g), g[0].rango), reverse=True)

    @staticmethod
    def _es_color(cartas):
        return len({c.palo for c in cartas}) == 1

    @staticmethod
    def _es_escalera(cartas):
        rangos = {c.rango for c in cartas}
        if len(rangos) != len(cartas):
            return False  # hay rangos repetidos
        if max(rangos) - min(rangos) == len(cartas) - 1:
            return True
        return rangos == {14, 2, 3, 4, 5}  # el As también hace de 1
