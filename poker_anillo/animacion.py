"""Funciones de suavizado y pequeños ayudantes para las animaciones."""
import math


def limitar(x, minimo=0.0, maximo=1.0):
    return max(minimo, min(maximo, x))


def lineal(t):
    return limitar(t)


def suave(t):
    """Arranca y frena despacio (curva en S)."""
    t = limitar(t)
    return t * t * (3 - 2 * t)


def salida(t):
    """Arranca rápido y frena al llegar."""
    t = limitar(t)
    return 1 - (1 - t) ** 3


def rebote(t):
    """Se pasa un poco del destino y vuelve, como un muelle."""
    t = limitar(t)
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def elastico(t):
    t = limitar(t)
    if t in (0, 1):
        return t
    return 2 ** (-9 * t) * math.sin((t * 10 - 0.75) * (2 * math.pi) / 3) + 1


def interpolar(a, b, t):
    return a + (b - a) * t


class Seguidor:
    """Un número que va hacia su objetivo con suavidad (para posiciones, escalas, brillos)."""

    def __init__(self, valor=0.0, rapidez=14.0):
        self.valor = float(valor)
        self.objetivo = float(valor)
        self.rapidez = rapidez

    def actualizar(self, dt):
        # amortiguación exponencial: estable aunque dt sea grande
        self.valor += (self.objetivo - self.valor) * (1 - math.exp(-self.rapidez * dt))
        return self.valor

    def saltar_a(self, valor):
        self.valor = self.objetivo = float(valor)


class Contador:
    """Un número entero que sube (o baja) contando hasta su meta, para las puntuaciones."""

    def __init__(self, valor=0, duracion=0.6):
        self.valor = float(valor)
        self.meta = valor
        self.duracion = duracion
        self._inicio = float(valor)
        self._tiempo = duracion

    def ir_a(self, meta, duracion=None):
        self._inicio = self.valor
        self.meta = meta
        self.duracion = duracion if duracion is not None else self.duracion
        self._tiempo = 0.0

    def saltar_a(self, valor):
        self.valor = self._inicio = float(valor)
        self.meta = valor
        self._tiempo = self.duracion

    def actualizar(self, dt):
        if self._tiempo < self.duracion:
            self._tiempo += dt
            t = salida(self._tiempo / self.duracion) if self.duracion > 0 else 1
            self.valor = self._inicio + (self.meta - self._inicio) * t
        else:
            self.valor = float(self.meta)

    @property
    def entero(self):
        return round(self.valor)

    @property
    def activo(self):
        return self._tiempo < self.duracion
