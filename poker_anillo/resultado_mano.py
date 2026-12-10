"""Resultado de evaluar una mano jugada: qué tipo es y cuántos puntos da."""


class ResultadoMano:
    def __init__(self, tipo, cartas_puntuan):
        self.tipo = tipo
        self.cartas_puntuan = list(cartas_puntuan)
        # solo puntúan las cartas que forman la jugada (la pareja, el trío...)
        self.puntos_base = tipo.puntos_base + sum(c.puntos() for c in self.cartas_puntuan)
        self.multiplicador = float(tipo.multiplicador)
        # lo que vale la mano antes de sumar las cartas (cambia si el tipo ha subido de nivel)
        self.base_inicial = tipo.puntos_base
        self.mult_inicial = float(tipo.multiplicador)
        self.nivel = 1
        # datos de la ronda que miran algunos comodines; la Partida los completa antes de aplicarlos
        self.num_cartas = len(self.cartas_puntuan)
        self.anillos = 0
        self.manos_restantes = 0
        self.descartes_restantes = 0
        self.contra_guardian = False

    def anotar_contexto(self, num_cartas, anillos, manos_restantes, descartes_restantes, contra_guardian):
        """Guarda cómo está la ronda en el momento de jugar la mano."""
        self.num_cartas = num_cartas
        self.anillos = anillos
        self.manos_restantes = manos_restantes
        self.descartes_restantes = descartes_restantes
        self.contra_guardian = contra_guardian

    def total(self):
        return round(self.puntos_base * self.multiplicador)

    def subir_nivel(self, niveles, puntos, mult):
        """Aplica las mejoras de los cantos aprendidos: `niveles` veces `puntos` y `mult`."""
        self.nivel += niveles
        self.base_inicial += niveles * puntos
        self.mult_inicial += niveles * mult
        self.puntos_base += niveles * puntos
        self.multiplicador += niveles * mult

    def anular_palo(self, palo):
        """Las cartas de este palo dejan de puntuar (efecto de algunos Guardianes)."""
        self.cartas_puntuan = [c for c in self.cartas_puntuan if c.palo != palo]
        self.puntos_base = self.tipo.puntos_base + sum(c.puntos() for c in self.cartas_puntuan)
