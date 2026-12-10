"""Un canto: se aprende en la tienda y mejora para siempre un tipo de mano."""


class Canto:
    def __init__(self, nombre, tipo, puntos, mult, precio=3):
        self.nombre = nombre
        self.tipo = tipo          # el TipoMano que mejora
        self.puntos = puntos      # puntos base que suma por cada nivel
        self.mult = mult          # multiplicador que suma por cada nivel
        self.precio = precio

    @property
    def descripcion(self):
        return f"{self.tipo.nombre}: +{self.puntos} puntos y +{self.mult} al multiplicador"
