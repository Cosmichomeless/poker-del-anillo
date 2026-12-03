"""Resultado de evaluar una mano jugada: qué tipo es y cuántos puntos da."""


class ResultadoMano:
    def __init__(self, tipo, cartas_puntuan):
        self.tipo = tipo
        self.cartas_puntuan = list(cartas_puntuan)
        # solo puntúan las cartas que forman la jugada (la pareja, el trío...)
        self.puntos_base = tipo.puntos_base + sum(c.puntos() for c in self.cartas_puntuan)
        self.multiplicador = float(tipo.multiplicador)

    def total(self):
        return round(self.puntos_base * self.multiplicador)

    def anular_palo(self, palo):
        """Las cartas de este palo dejan de puntuar (efecto de algunos Guardianes)."""
        self.cartas_puntuan = [c for c in self.cartas_puntuan if c.palo != palo]
        self.puntos_base = self.tipo.puntos_base + sum(c.puntos() for c in self.cartas_puntuan)
