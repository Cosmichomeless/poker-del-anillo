"""Tienda que aparece entre pruebas: se compran comodines y cantos con anillos."""
import math

import pygame

from . import config, estilo
from .animacion import Contador, Seguidor
from .arte import ALTO_COMODIN, ANCHO_COMODIN, Arte, alto_comodin
from .boton import Boton
from .estado_juego import EstadoJuego
from .pantalla import Pantalla, entrada

ANCHO_OFERTA = 200
ALTO_OFERTA = alto_comodin(ANCHO_OFERTA)
Y_OFERTAS = 124
SEPARACION = 64
X_PROPIOS = 620
Y_PROPIOS = 566
SEP_PROPIOS = 12
PANEL_INFO = pygame.Rect(40, 520, 540, 170)
X_CANTO = 1140                                  # centro de la carta del canto, a la derecha de los comodines
RECT_CANTO = pygame.Rect(X_CANTO - ANCHO_OFERTA // 2, Y_OFERTAS, ANCHO_OFERTA, ALTO_OFERTA)


class PantallaTienda(Pantalla):
    def __init__(self, juego):
        super().__init__(juego)
        self.boton_cambiar = Boton((40, 36, 230, 48), "CAMBIAR", "violeta", 20)
        self.boton_siguiente = Boton((1010, 36, 230, 48), "SIGUIENTE", "oro", 20)
        self.botones_comprar = [Boton((0, 452, ANCHO_OFERTA, 42), "COMPRAR", "verde", 18)
                                for _ in range(config.OFERTAS_TIENDA)]
        self._aviso = None            # (texto, segundos que le quedan)
        self._dinero = Contador(0, 0.7)
        self._cartas = []             # por cada oferta: posición y elevación animadas
        self._t_ofertas = 0.0         # instante en que cayeron las ofertas actuales
        self._vuelos = []             # comodines comprados que vuelan hasta su hueco
        self._oculto = None           # hueco propio que aún no ha recibido su comodín
        self._elegido = None          # comodín propio seleccionado para venderlo
        self.boton_vender = Boton((0, 686, 128, 30), "VENDER", "rojo", 13)
        self.boton_canto = Boton((RECT_CANTO.x, 452, ANCHO_OFERTA, 42), "APRENDER", "violeta", 18)
        self._elev_canto = Seguidor(0.0, 16.0)

    def al_entrar(self):
        super().al_entrar()
        p = self.partida
        self.juego.fondo.cambiar_etapa(*p.paisaje())   # ya se ve el paisaje de la prueba que viene
        self._aviso = None
        self._vuelos = []
        self._oculto = None
        self._elegido = None
        self._dinero.saltar_a(p.dinero)
        self._nuevas_ofertas()

    def _nuevas_ofertas(self):
        n = len(self.partida.tienda.ofertas)
        self._cartas = [dict(x=Seguidor(self._x_oferta(i, n), 9.0), elev=Seguidor(0.0, 16.0)) for i in range(n)]
        self._t_ofertas = self.tiempo

    @staticmethod
    def _x_oferta(i, n):
        """Centro horizontal de la oferta i cuando hay n, centradas aunque queden menos de tres."""
        total = n * ANCHO_OFERTA + (n - 1) * SEPARACION
        return (config.ANCHO - total) // 2 + i * (ANCHO_OFERTA + SEPARACION) + ANCHO_OFERTA // 2

    def _rects_ofertas(self):
        """Rectángulos (en reposo) de las ofertas, para saber dónde se hace clic."""
        return [pygame.Rect(round(c["x"].valor) - ANCHO_OFERTA // 2, Y_OFERTAS, ANCHO_OFERTA, ALTO_OFERTA)
                for c in self._cartas]

    # ------------------------------------------------------------ acciones
    def comprar(self, i):
        """Intenta comprar la oferta i. Devuelve True si se compró."""
        p = self.partida
        if not 0 <= i < len(p.tienda.ofertas):
            return False
        oferta = p.tienda.ofertas[i]
        if len(p.comodines) >= config.MAX_COMODINES:
            self._aviso = ("No caben más comodines: máximo " + str(config.MAX_COMODINES), 2.0)
            return False
        if p.dinero < oferta.precio:
            self._aviso = ("No tienes anillos suficientes", 2.0)
            return False
        rect = self._rects_ofertas()[i]
        if not p.comprar_comodin(i):
            return False
        self._dinero.ir_a(p.dinero, 0.5)
        hueco = len(p.comodines) - 1
        self._oculto = hueco
        self._cartas.pop(i)
        destino = (X_PROPIOS + hueco * (ANCHO_COMODIN + SEP_PROPIOS) + ANCHO_COMODIN // 2, Y_PROPIOS + ALTO_COMODIN // 2)
        vuelo = dict(sprite=Arte.sprite_comodin(oferta.sprite, ANCHO_OFERTA, oferta.nombre, oferta.descripcion),
                     x=Seguidor(rect.centerx, 9.0),
                     y=Seguidor(rect.centery, 9.0), escala=Seguidor(1.0, 9.0), destino=destino)
        vuelo["x"].objetivo, vuelo["y"].objetivo = destino
        vuelo["escala"].objetivo = ANCHO_COMODIN / ANCHO_OFERTA
        self._vuelos.append(vuelo)
        self.agendar(0.6, lambda: self._llega(vuelo))
        return True

    def _llega(self, vuelo):
        if vuelo in self._vuelos:
            self._vuelos.remove(vuelo)
        self._oculto = None
        self.efectos.chispas(vuelo["destino"], 22, (estilo.ORO_CLARO, estilo.BLANCO, estilo.VIOLETA), 300, 0.8, 3)

    def _rect_propio(self, i):
        return pygame.Rect(X_PROPIOS + i * (ANCHO_COMODIN + SEP_PROPIOS), Y_PROPIOS, ANCHO_COMODIN, ALTO_COMODIN)

    def vender(self, i=None):
        """Borra un comodín propio (el elegido, si no se dice otro) y cobra la mitad de su precio."""
        p = self.partida
        i = self._elegido if i is None else i
        if i is None or not 0 <= i < len(p.comodines):
            return False
        rect = self._rect_propio(i)
        nombre = p.comodines[i].nombre
        monedas = p.vender_comodin(i)
        self._elegido = None
        self._dinero.ir_a(p.dinero)
        self.efectos.chispas(rect.center, 26, (estilo.ORO_CLARO, estilo.BLANCO, estilo.LACRE_CLARO), 320, 0.8, 3)
        self.efectos.onda(rect.center, estilo.ORO_CLARO, 90, 0.5, 4)
        self.efectos.texto(f"+{monedas}", (rect.centerx, rect.top - 6), estilo.ORO_CLARO, 36, 1.1, 60)
        self._aviso = (f"Has vendido {nombre} por {monedas} anillos", 2.0)
        return True

    def comprar_canto(self):
        """Aprende el canto de la tienda, que sube de nivel un tipo de mano. Devuelve True si se compró."""
        p = self.partida
        if p.tienda.canto is None:
            return False
        canto = p.comprar_canto()
        if canto is None:
            self._aviso = ("No tienes anillos suficientes", 2.0)
            return False
        self._dinero.ir_a(p.dinero, 0.5)
        nivel = p.nivel_de(canto.tipo)
        colores = (estilo.ORO_CLARO, estilo.BLANCO, estilo.AZUL_CLARO)
        self.efectos.onda(RECT_CANTO.center, estilo.ORO_CLARO, 200, 0.8, 7)
        self.efectos.onda(RECT_CANTO.center, estilo.AZUL_CLARO, 130, 0.6, 5)
        self.efectos.chispas(RECT_CANTO.center, 50, colores, 380, 1.2, 4)
        self.efectos.texto(f"¡Nivel {nivel}!", (X_CANTO, RECT_CANTO.centery - 30), estilo.ORO_CLARO, 44, 1.6, 70)
        self._aviso = (f"{canto.tipo.nombre} sube a nivel {nivel}", 2.4)
        self.juego.sacudir(5)
        return True

    def cambiar(self):
        p = self.partida
        if not p.reroll_tienda():
            self._aviso = ("No tienes anillos para cambiar las ofertas", 2.0)
            return False
        self._dinero.ir_a(p.dinero, 0.5)
        self._nuevas_ofertas()
        return True

    def siguiente(self):
        self.juego.cambiar_estado(EstadoJuego.CAMINO)

    # ------------------------------------------------------------ eventos
    def gestionar_evento(self, evento):
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = evento.pos
            if self.boton_siguiente.contiene(pos):
                self.boton_siguiente.pulsar()
                self.siguiente()
            elif self.boton_cambiar.contiene(pos):
                self.boton_cambiar.pulsar()
                self.cambiar()
            elif self.partida.tienda.canto and (RECT_CANTO.collidepoint(pos) or self.boton_canto.rect.collidepoint(pos)):
                self._elegido = None
                self.boton_canto.pulsar()
                self.comprar_canto()
            elif self._elegido is not None and self.boton_vender.contiene(pos):
                self.boton_vender.pulsar()
                self.vender()
            elif any(self._rect_propio(i).collidepoint(pos) for i in range(len(self.partida.comodines))):
                i = next(i for i in range(len(self.partida.comodines)) if self._rect_propio(i).collidepoint(pos))
                self._elegido = None if self._elegido == i else i   # un segundo clic lo suelta
            else:
                self._elegido = None
                for i, rect in enumerate(self._rects_ofertas()):
                    if rect.collidepoint(pos) or self.botones_comprar[i].rect.collidepoint(pos):
                        self.comprar(i)
                        break
        elif evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.siguiente()
            elif evento.key == pygame.K_r:
                self.cambiar()
            elif evento.key in (pygame.K_DELETE, pygame.K_BACKSPACE, pygame.K_v):
                if self._elegido is None:   # sin ninguno elegido, vende el que tenga el ratón encima
                    raton = self.juego.raton()
                    self._elegido = next((i for i in range(len(self.partida.comodines))
                                          if self._rect_propio(i).collidepoint(raton)), None)
                self.vender()
            elif pygame.K_1 <= evento.key <= pygame.K_3:
                self.comprar(evento.key - pygame.K_1)
            elif evento.key == pygame.K_4:
                self.comprar_canto()

    def actualizar(self, dt):
        super().actualizar(dt)
        p = self.partida
        raton = self.juego.raton()
        if self._aviso:
            texto, resto = self._aviso
            self._aviso = (texto, resto - dt) if resto - dt > 0 else None
        self._dinero.actualizar(dt)
        if self._elegido is not None and self._elegido >= len(p.comodines):
            self._elegido = None
        if self._elegido is not None:
            self.boton_vender.texto = f"VENDER · +{p.valor_venta(self._elegido)}"
            self.boton_vender.rect.centerx = self._rect_propio(self._elegido).centerx
        self.boton_cambiar.texto = f"CAMBIAR · {p.tienda.precio_reroll}"
        self.boton_cambiar.habilitado = p.dinero >= p.tienda.precio_reroll
        hay_hueco = len(p.comodines) < config.MAX_COMODINES
        n = len(self._cartas)
        for i, c in enumerate(self._cartas):
            c["x"].objetivo = self._x_oferta(i, n)
            c["x"].actualizar(dt)
            rect = pygame.Rect(round(c["x"].valor) - ANCHO_OFERTA // 2, Y_OFERTAS, ANCHO_OFERTA, ALTO_OFERTA)
            c["elev"].objetivo = 1.0 if rect.collidepoint(raton) or self.botones_comprar[i].rect.collidepoint(raton) else 0.0
            c["elev"].actualizar(dt)
            boton = self.botones_comprar[i]
            boton.rect.centerx = rect.centerx
            boton.habilitado = hay_hueco and p.dinero >= p.tienda.ofertas[i].precio
        canto = p.tienda.canto
        encima = canto is not None and (RECT_CANTO.collidepoint(raton) or self.boton_canto.rect.collidepoint(raton))
        self._elev_canto.objetivo = 1.0 if encima else 0.0
        self._elev_canto.actualizar(dt)
        self.boton_canto.habilitado = canto is not None and p.dinero >= canto.precio
        for v in self._vuelos:
            v["x"].actualizar(dt)
            v["y"].actualizar(dt)
            v["escala"].actualizar(dt)

    # ------------------------------------------------------------ dibujo
    def dibujar(self, lienzo):
        p = self.partida
        raton = self.juego.raton()
        t = self.tiempo

        y = -110 + 136 * entrada(t, 0.0, 0.6)
        self._panel(lienzo, (400, y - 2, 480, 92), radio=18)
        self._texto(lienzo, "LA TIENDA DEL CAMINO", (640, y + 28), 30, estilo.LACRE, "centro", "titulo")
        self._texto(lienzo, f"Anillos: {self._dinero.entero}", (640, y + 64), 26, estilo.ORO, "centro", negrita=True)
        self.boton_cambiar.dibujar(lienzo, raton)
        self.boton_siguiente.dibujar(lienzo, raton)

        info = None   # el comodín propio del que se enseña la descripción (las ofertas ya la llevan escrita)
        for i, c in enumerate(self._cartas):
            oferta = p.tienda.ofertas[i]
            caida = entrada(t - self._t_ofertas, 0.15 + 0.14 * i, 0.7)
            x = round(c["x"].valor)
            ya = Y_OFERTAS - round((1 - caida) * 620) - round(14 * c["elev"].valor)
            sprite = Arte.sprite_comodin(oferta.sprite, ANCHO_OFERTA, oferta.nombre, oferta.descripcion)
            sombra = pygame.Surface((ANCHO_OFERTA, 22), pygame.SRCALPHA)
            pygame.draw.ellipse(sombra, (0, 0, 0, 70), sombra.get_rect())
            lienzo.blit(sombra, (x - ANCHO_OFERTA // 2, Y_OFERTAS + ALTO_OFERTA - 8 + round(10 * c["elev"].valor)))
            lienzo.blit(sprite, (x - ANCHO_OFERTA // 2, ya))
            gratis = oferta.precio == 0
            color = estilo.VERDE_CLARO if gratis else (estilo.ORO_CLARO if p.dinero >= oferta.precio else estilo.LACRE_CLARO)
            self._texto(lienzo, "¡GRATIS!" if gratis else f"{oferta.precio} anillos", (x, Y_OFERTAS + ALTO_OFERTA + 24), 24,
                        color, "centro", sombra=estilo.SOMBRA, negrita=True)
            boton = self.botones_comprar[i]
            boton.rect.y = 452 + round((1 - caida) * 700)
            boton.dibujar(lienzo, raton)
        self._dibujar_canto(lienzo, raton)
        if p.tienda.rebaja:
            self._texto(lienzo, "¡REBAJAS! Todo cuesta la mitad", (640, 118), 22, estilo.VERDE_CLARO, "centro",
                        sombra=estilo.SOMBRA, negrita=True)

        # comodines que ya tiene el jugador
        self._texto(lienzo, f"Tus comodines {len(p.comodines)}/{config.MAX_COMODINES}", (X_PROPIOS, Y_PROPIOS - 22), 20,
                    estilo.BLANCO, "izq", sombra=estilo.SOMBRA)
        propio = self._fila_comodines(lienzo, X_PROPIOS, Y_PROPIOS, ANCHO_COMODIN, config.MAX_COMODINES, raton,
                                      SEP_PROPIOS, ocultar=self._oculto, seleccion=self._elegido)
        if propio is not None:
            info = p.comodines[propio]
        elif self._elegido is not None:
            info = p.comodines[self._elegido]
        if self._elegido is not None:
            self.boton_vender.dibujar(lienzo, raton)
        for v in self._vuelos:
            img = pygame.transform.rotozoom(v["sprite"], 0, v["escala"].valor)
            lienzo.blit(img, img.get_rect(center=(v["x"].valor, v["y"].valor)))

        # cuadro de información
        if self._aviso:
            self._panel(lienzo, PANEL_INFO, radio=16)
            self._texto(lienzo, self._aviso[0], (PANEL_INFO.centerx, PANEL_INFO.centery), 22, estilo.LACRE, "centro",
                        negrita=True)
        elif info is not None:
            self._info_comodin(lienzo, info, PANEL_INFO)
        else:
            self._panel(lienzo, PANEL_INFO, radio=16)
            self._texto(lienzo, "Pasa el ratón por tus comodines para ver lo que hacen", (PANEL_INFO.centerx, PANEL_INFO.centery - 14),
                        18, estilo.TINTA_SUAVE, "centro")
            self._texto(lienzo, "Haz clic en uno para venderlo por la mitad de su precio", (PANEL_INFO.centerx, PANEL_INFO.centery + 16),
                        18, estilo.TINTA_SUAVE, "centro")
        self.efectos.dibujar(lienzo)

    def _dibujar_canto(self, lienzo, raton):
        """La carta del canto en venta, con su precio y su botón."""
        p = self.partida
        canto = p.tienda.canto
        caida = entrada(self.tiempo - self._t_ofertas, 0.6, 0.7)
        self._texto(lienzo, "CANTO", (X_CANTO, Y_OFERTAS - 17), 17, estilo.BLANCO, "centro", "rotulo",
                    sombra=estilo.SOMBRA)
        if canto is None:
            self._hueco(lienzo, RECT_CANTO)
            self._texto(lienzo, "Canto aprendido", RECT_CANTO.center, 20, estilo.TINTA, "centro", negrita=True)
            return
        elev = self._elev_canto.valor
        flota = math.sin(self.tiempo * 2.2) * 4
        y = Y_OFERTAS - round((1 - caida) * 620) - round(14 * elev - flota * (1 - elev))
        halo = pygame.Surface((ANCHO_OFERTA + 60, ALTO_OFERTA + 60), pygame.SRCALPHA)
        for k in range(5):   # un resplandor violeta que respira alrededor de la carta
            alfa = round(10 + 6 * math.sin(self.tiempo * 2.2))
            pygame.draw.rect(halo, (190, 150, 240, alfa), halo.get_rect().inflate(-k * 10, -k * 10), border_radius=30)
        lienzo.blit(halo, (RECT_CANTO.x - 30, y - 30))
        lienzo.blit(Arte.sprite_comodin("lira", ANCHO_OFERTA, canto.nombre, canto.descripcion), (RECT_CANTO.x, y))
        color = estilo.ORO_CLARO if p.dinero >= canto.precio else estilo.LACRE_CLARO
        self._texto(lienzo, f"{canto.precio} anillos", (X_CANTO, Y_OFERTAS + ALTO_OFERTA + 24), 24, color, "centro",
                    sombra=estilo.SOMBRA, negrita=True)
        self.boton_canto.rect.y = 452 + round((1 - caida) * 700)
        self.boton_canto.dibujar(lienzo, raton)
