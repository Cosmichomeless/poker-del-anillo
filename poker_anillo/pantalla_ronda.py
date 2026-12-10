"""Pantalla principal: la mano de cartas, la puntuación y los comodines."""
import pygame

from . import config, estilo
from .ayuda import MANOS
from .animacion import Contador, limitar, rebote
from .arte import ALTO_CARTA, ALTO_COMODIN, ANCHO_CARTA, ANCHO_COMODIN, Arte
from .boton import Boton
from .carta_visual import MAZO, CartaVisual
from .estado_juego import EstadoJuego
from . import vista_resumen
from .pantalla import Pantalla

# ---- colocación (el lienzo es de 1280x720)
X_PRIMERA = 369           # centro de la primera carta de la mano
PASO_MANO = 116
Y_MANO = 572              # centro de las cartas de la mano
Y_JUGADA = 430            # fila donde se colocan las cartas jugadas
X_JUGADA = 700
X_COMODINES = 290
Y_COMODINES = 22
PANEL_CENTRO = pygame.Rect(500, 156, 540, 190)   # descripción de un comodín al pasar el ratón


class PantallaRonda(Pantalla):
    def __init__(self, juego):
        super().__init__(juego)
        self.cartas = pygame.sprite.Group()
        self._lista = []          # las cartas de la mano, en orden
        self._volando = []        # cartas que se han jugado o descartado y todavía se ven
        self.boton_jugar = Boton((560, 662, 180, 42), "JUGAR", "verde", 20)
        self.boton_descartar = Boton((760, 662, 180, 42), "DESCARTAR", "rojo", 20)
        self.boton_continuar = Boton((540, 0, 200, 52), "CONTINUAR", "oro", 24)
        self.boton_manos = Boton((1100, 662, 150, 42), "MANOS (H)", "violeta", 16)
        self._puntos = Contador(0, 0.9)
        self._dinero = Contador(0, 0.8)
        self._pulso_dinero = 0.0   # el anillo del contador late cuando llega otro
        self._ultima = None       # la última mano jugada, para enseñar su puntuación
        self._bloqueo = 0.0       # mientras es >0 se ignoran los controles (animación en curso)
        self._resumen = False     # True cuando la ronda ha terminado y se enseña el resultado
        self._t_resumen = 0.0

    def al_entrar(self):
        super().al_entrar()
        p = self.partida
        self.juego.fondo.cambiar_etapa(*p.paisaje())
        self._ultima = None
        self._resumen = False
        self._volando = []
        self._lista = []
        self.cartas.empty()
        self._sincronizar_cartas(retraso_base=0.35)
        self._puntos.saltar_a(0)
        self._dinero.saltar_a(p.dinero)
        self._bloqueo = 0.35 + len(self._lista) * 0.08 + 0.3   # hasta que se reparten las cartas

    # ------------------------------------------------------------ cartas
    @staticmethod
    def _posicion_mano(i):
        return X_PRIMERA + i * PASO_MANO

    def _sincronizar_cartas(self, retraso_base=0.0):
        """Hace que las cartas en pantalla sean las de la mano, reutilizando las que ya estaban.

        Las cartas nuevas se reparten desde el mazo, una tras otra.
        """
        existentes = {cv.carta: cv for cv in self._lista}
        nuevas, repartidas = [], 0
        for i, carta in enumerate(self.partida.mano):
            cv = existentes.pop(carta, None)
            if cv is None:
                cv = CartaVisual(carta, self._posicion_mano(i), Y_MANO, entrada=True,
                                 retraso=retraso_base + repartidas * 0.08)
                repartidas += 1
            cv.colocar(self._posicion_mano(i), Y_MANO)
            nuevas.append(cv)
        self._lista = nuevas
        self.cartas.empty()
        self.cartas.add(nuevas)

    def alternar(self, i):
        if self._puede_actuar() and 0 <= i < len(self._lista):
            self.partida.alternar_seleccion(i)

    def _puede_actuar(self):
        return not self._resumen and self._bloqueo <= 0

    def _sacar(self, indices):
        """Quita cartas de la mano (siguen viéndose mientras vuelan) y las devuelve."""
        cartas = [self._lista[i] for i in indices]
        for cv in cartas:
            self._lista.remove(cv)
            self._volando.append(cv)
        return cartas

    # ------------------------------------------------------------ acciones
    def jugar(self):
        """Juega las cartas elegidas. Devuelve False si no se podía."""
        p = self.partida
        if not self._puede_actuar() or not p.seleccionadas:
            return False
        indices = sorted(p.seleccionadas)
        jugadas = self._sacar(indices)
        r = p.jugar_mano()
        duracion = self._coreografia(jugadas, r)
        self._sincronizar_cartas(retraso_base=duracion - 0.4)
        return True

    def _coreografia(self, jugadas, r):
        """Anima la puntuación de una mano: cartas al centro, una a una, base × mult, total y salida.

        Devuelve cuánto dura la animación, en segundos.
        """
        p = self.partida
        n = len(jugadas)
        for k, cv in enumerate(jugadas):
            cv.volar_a((X_JUGADA + (k - (n - 1) / 2) * PASO_MANO, Y_JUGADA), 12.0)
        puntuan = [cv for cv in jugadas if cv.carta in r.cartas_puntuan]
        base = Contador(r.base_inicial, 0.2)
        mult = Contador(r.mult_inicial, 0.3)
        ultima = dict(r=r, base=base, mult=mult, total=False)
        self._ultima = ultima

        t = 0.55
        for cv in puntuan:
            self.agendar(t, lambda cv=cv: self._puntua(cv, base))
            t += 0.24
        t += 0.2
        self.agendar(t, lambda: self._comodines(r, base, mult))
        t += 0.55 if p.comodines else 0.1
        self.agendar(t, lambda: self._total(ultima, r))
        t += 1.0
        for cv in jugadas:
            self.agendar(t, lambda cv=cv: self._despedir(cv))
        self._bloqueo = t + 0.55
        if p.ronda_terminada():
            self.agendar(t + 0.7, self._abrir_resumen)
        # al terminar, la vista previa enseña de nuevo lo que haya elegido el jugador
        self.agendar(t + 0.3, lambda: self._olvidar(ultima))
        return t + 0.5

    def _puntua(self, cv, base):
        cv.latir()
        self.efectos.onda(cv.rect.center, estilo.ORO_CLARO, 70, 0.4, 3)
        self.efectos.chispas(cv.rect.center, 12, (estilo.ORO_CLARO, estilo.BLANCO), 240, 0.7, 3)
        self.efectos.texto(f"+{cv.carta.puntos()}", (cv.rect.centerx, cv.rect.top - 14), estilo.AZUL_CLARO, 34, 1.0, 50)
        base.ir_a(base.meta + cv.carta.puntos(), 0.18)

    def _comodines(self, r, base, mult):
        """Los comodines modifican la puntuación: brillan y los números suben."""
        for i, comodin in enumerate(self.partida.comodines):
            centro = (X_COMODINES + i * (ANCHO_COMODIN + 14) + ANCHO_COMODIN // 2, Y_COMODINES + ALTO_COMODIN // 2)
            self.agendar(0.12 * i, lambda c=centro: self._brillo_comodin(c))
        base.ir_a(r.puntos_base, 0.4)
        mult.ir_a(r.multiplicador, 0.4)

    def _brillo_comodin(self, centro):
        self.efectos.onda(centro, estilo.VERDE_CLARO, 80, 0.5, 4)
        self.efectos.chispas(centro, 16, (estilo.ORO_CLARO, estilo.VERDE_CLARO), 220, 0.7, 3)

    def _olvidar(self, ultima):
        if self._ultima is ultima:   # si ya hay otra mano en pantalla, esa se queda
            self._ultima = None

    def _total(self, ultima, r):
        ultima["total"] = True
        ultima["t_total"] = self.tiempo
        ultima["base"].ir_a(r.puntos_base, 0.1)
        ultima["mult"].ir_a(r.multiplicador, 0.1)
        self._puntos.ir_a(self.partida.ronda.puntos if self.partida.ronda else self._puntos.meta, 0.9)
        self.efectos.chispas((140, 292), 24, (estilo.ORO_CLARO, estilo.BLANCO, estilo.LACRE_CLARO), 300, 0.9, 4)
        self.efectos.chispas((X_JUGADA, Y_JUGADA), 26, (estilo.ORO_CLARO, estilo.BLANCO, estilo.LACRE_CLARO), 380, 1.0, 4)
        self.efectos.texto(f"+{r.total()}", (X_JUGADA, Y_JUGADA - 110), estilo.ORO_CLARO, 60, 1.4, 70)
        self.efectos.onda((X_JUGADA, Y_JUGADA), estilo.ORO_CLARO, 220, 0.7, 7)
        objetivo = self.partida.ronda.objetivo if self.partida.ronda else r.total()
        self.juego.sacudir(min(14.0, 3 + 22 * r.total() / max(1, objetivo)))   # cuanto más puntúa, más tiembla

    def _despedir(self, cv):
        cv.volar_a(MAZO, 9.0, 0.5)
        cv.morir_en(0.6)

    def descartar(self):
        p = self.partida
        if not self._puede_actuar() or not p.seleccionadas or p.ronda.descartes_restantes <= 0:
            return False
        indices = sorted(p.seleccionadas)
        cartas = self._sacar(indices)
        if not p.descartar():
            return False
        for cv in cartas:
            cv.volar_a((MAZO[0], MAZO[1]), 8.0, 0.5)
            cv.morir_en(0.45)
        self._sincronizar_cartas(retraso_base=0.3)
        self._bloqueo = 0.8
        return True

    def _abrir_resumen(self):
        self._resumen = True
        self._t_resumen = 0.0
        p = self.partida
        if not p.ha_perdido():
            self.efectos.confeti(70)

    def _efectos_resumen(self, antes, ahora):
        """Onda y chispas en el instante en que aparece cada estrella de valoración y suena el total."""
        p = self.partida
        if p.ha_perdido():
            return
        ronda = p.ronda
        ganados = 3 if p.ha_ganado() else vista_resumen.valoracion(ronda.puntos, ronda.objetivo)
        for i in range(ganados):
            if antes < vista_resumen.instante_anillo(i) <= ahora:
                pos = vista_resumen.posicion_anillo(i)
                self.efectos.onda(pos, estilo.ORO_CLARO, 90, 0.6, 5)
                self.efectos.chispas(pos, 18, (estilo.ORO_CLARO, estilo.BLANCO), 260, 0.8, 3)
        if ahora > 0.1 >= antes:
            self.juego.sacudir(4)
        total = p.recompensa_ronda()
        for k in range(vista_resumen.monedas_visibles(total)):
            if antes < vista_resumen.t_llegada(k, p, ronda) <= ahora:   # el anillo llega al contador
                self._dinero.ir_a(self._dinero.meta + vista_resumen.valor_moneda(total, k), 0.25)
                self._pulso_dinero = 1.0
                self.efectos.chispas(vista_resumen.DESTINO_MONEDAS, 6, (estilo.ORO_CLARO, estilo.BLANCO), 120, 0.4, 2)

    def continuar(self):
        """Sale del resumen de la ronda: a la tienda, o al final si se ganó o se perdió."""
        if not self._resumen:
            return
        p = self.partida
        if p.ha_perdido():
            self.juego.terminar_partida(False)
        elif p.ha_ganado():
            self.juego.terminar_partida(True)
        else:
            p.pasar_a_tienda()
            self.juego.cambiar_estado(EstadoJuego.TIENDA)

    # ------------------------------------------------------------ eventos
    def gestionar_evento(self, evento):
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = evento.pos
            if self._resumen:
                if self.boton_continuar.contiene(pos) and self._t_resumen > 0.4:
                    self.boton_continuar.pulsar()
                    self.continuar()
            elif self.boton_manos.contiene(pos):
                self.boton_manos.pulsar()
                self.juego.ayuda.abrir(MANOS)
            elif self.boton_jugar.contiene(pos):
                self.boton_jugar.pulsar()
                self.jugar()
            elif self.boton_descartar.contiene(pos):
                self.boton_descartar.pulsar()
                self.descartar()
            else:
                for i, cv in enumerate(self._lista):
                    if cv.contiene(pos):
                        self.alternar(i)
                        break
        elif evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                if self._resumen:
                    if self._t_resumen > 0.4:
                        self.continuar()
                else:
                    self.jugar()
            elif evento.key == pygame.K_d:
                self.descartar()
            elif evento.key == pygame.K_ESCAPE:
                self.juego.volver_al_menu()
            elif pygame.K_1 <= evento.key <= pygame.K_8:
                self.alternar(evento.key - pygame.K_1)

    def actualizar(self, dt):
        super().actualizar(dt)
        p = self.partida
        if p.ronda is None:
            return
        self._bloqueo = max(0.0, self._bloqueo - dt)
        if self._resumen:
            antes = self._t_resumen
            self._t_resumen += dt
            self._efectos_resumen(antes, self._t_resumen)
        raton = self.juego.raton()
        libre = self._puede_actuar()
        for i, cv in enumerate(self._lista):
            cv.seleccionada = i in p.seleccionadas
            cv.encima = libre and cv.zona.collidepoint(raton)
        self.cartas.update(dt)
        for cv in self._volando:
            cv.update(dt)
        self._volando = [cv for cv in self._volando if not cv.muerta]
        if self._ultima:
            self._ultima["base"].actualizar(dt)
            self._ultima["mult"].actualizar(dt)
        self._puntos.actualizar(dt)
        self._dinero.actualizar(dt)
        self._pulso_dinero = max(0.0, self._pulso_dinero - dt * 6)
        self.boton_jugar.habilitado = libre and bool(p.seleccionadas)
        self.boton_descartar.habilitado = libre and bool(p.seleccionadas) and p.ronda.descartes_restantes > 0

    # ------------------------------------------------------------ dibujo
    def dibujar(self, lienzo):
        p = self.partida
        if p.ronda is None:
            return
        raton = self.juego.raton()
        self._dibujar_panel_izquierdo(lienzo)
        encima = self._dibujar_arriba(lienzo, raton)
        if encima is not None and not self._resumen:
            self._info_comodin(lienzo, p.comodines[encima], PANEL_CENTRO)

        for cv in self._volando:
            cv.dibujar(lienzo)
        for cv in self._lista:
            if not cv.encima:
                cv.dibujar(lienzo)
        for cv in self._lista:   # la carta bajo el ratón se pinta la última para que quede encima
            if cv.encima:
                cv.dibujar(lienzo)
        self.boton_jugar.dibujar(lienzo, raton)
        self.boton_descartar.dibujar(lienzo, raton)
        self.boton_manos.dibujar(lienzo, raton)
        self.efectos.dibujar(lienzo)
        if self._resumen:
            self._dibujar_resumen(lienzo, raton)

    def _dibujar_arriba(self, lienzo, raton):
        """Fila de comodines y mazo. Devuelve el comodín bajo el ratón, si lo hay."""
        p = self.partida
        self._texto(lienzo, f"Comodines {len(p.comodines)}/{config.MAX_COMODINES}", (X_COMODINES, 154), 17,
                    estilo.BLANCO, "izq", sombra=estilo.SOMBRA)
        # con el resumen abierto no se reacciona al ratón
        encima = self._fila_comodines(lienzo, X_COMODINES, Y_COMODINES, ANCHO_COMODIN, config.MAX_COMODINES,
                                      (-9, -9) if self._resumen else raton, 14)
        # el mazo: unas cuantas cartas apiladas
        reverso = pygame.transform.smoothscale(Arte.sprite_reverso(), (round(ANCHO_CARTA * 0.72), round(ALTO_CARTA * 0.72)))
        restantes = len(p.baraja.cartas)
        for k in range(min(4, 1 + restantes // 14)):
            lienzo.blit(reverso, reverso.get_rect(center=(MAZO[0] - k * 2, MAZO[1] - k * 2)))
        self._texto(lienzo, f"Baraja {restantes}/52", (MAZO[0], 140), 17, estilo.BLANCO, "centro", sombra=estilo.SOMBRA)
        return encima

    def _dibujar_panel_izquierdo(self, lienzo):
        """Columna de la izquierda: prueba, mano que se va a jugar, objetivo, puntos, manos, descartes y anillos."""
        p = self.partida
        r = p.ronda
        prueba = p.prueba_actual
        self._panel(lienzo, (20, 20, 240, 680), radio=18)
        cx = 140
        self._texto(lienzo, config.ETAPAS[p.etapa - 1].upper(), (cx, 46), 15, estilo.TINTA_SUAVE, "centro", "rotulo")
        self._texto(lienzo, prueba.tipo.nombre.upper(), (cx, 72), 26, estilo.LACRE, "centro", "titulo")
        if r.jefe:
            self._texto(lienzo, r.jefe.nombre, (cx, 98), 18, estilo.TINTA, "centro", negrita=True)
            for k, linea in enumerate(estilo.envolver(r.jefe.descripcion, 14, 196)[:2]):
                self._texto(lienzo, linea, (cx, 118 + k * 16), 14, estilo.LACRE, "centro", negrita=True)

        self._dibujar_vista_previa(lienzo, cx)

        self._texto(lienzo, "OBJETIVO", (cx, 340), 14, estilo.TINTA_SUAVE, "centro", "rotulo")
        self._texto(lienzo, str(r.objetivo), (cx, 374), 44, estilo.TINTA, "centro", negrita=True)
        self._texto(lienzo, "PUNTOS", (cx, 418), 14, estilo.TINTA_SUAVE, "centro", "rotulo")
        logrado = self._puntos.entero >= r.objetivo
        self._texto(lienzo, str(self._puntos.entero), (cx, 452), 44, estilo.VERDE if logrado else estilo.AZUL, "centro",
                    negrita=True)

        # barra de progreso hacia el objetivo
        barra = pygame.Rect(40, 486, 200, 14)
        pygame.draw.rect(lienzo, estilo.PERGAMINO_OSCURO, barra, border_radius=7)
        llena = limitar(self._puntos.valor / r.objetivo)
        if llena > 0:
            relleno = pygame.Rect(barra.x, barra.y, max(12, round(barra.w * llena)), barra.h)
            pygame.draw.rect(lienzo, estilo.VERDE_CLARO if logrado else estilo.AZUL_CLARO, relleno, border_radius=7)
        pygame.draw.rect(lienzo, estilo.TINTA, barra, 2, border_radius=7)

        # manos y descartes que quedan
        for x, etiqueta, valor, color in ((36, "MANOS", r.manos_restantes, estilo.AZUL),
                                          (144, "DESCARTES", r.descartes_restantes, estilo.LACRE)):
            caja = pygame.Rect(x, 522, 100, 80)
            pygame.draw.rect(lienzo, estilo.PERGAMINO_CLARO, caja, border_radius=12)
            pygame.draw.rect(lienzo, estilo.TINTA, caja, 2, border_radius=12)
            self._texto(lienzo, etiqueta, (caja.centerx, caja.y + 18), 13, estilo.TINTA_SUAVE, "centro", "rotulo")
            self._texto(lienzo, str(valor), (caja.centerx, caja.y + 52), 40, color, "centro", negrita=True)

        # anillos (la moneda del juego)
        self._texto(lienzo, "ANILLOS", (cx, 628), 14, estilo.TINTA_SUAVE, "centro", "rotulo")
        moneda = Arte.sprite_moneda(round(36 + 8 * self._pulso_dinero), 0)
        lienzo.blit(moneda, moneda.get_rect(center=(92, 670)))
        self._texto(lienzo, str(self._dinero.entero), (122, 670), 38, estilo.ORO, "izq", negrita=True)

    def _dibujar_vista_previa(self, lienzo, cx):
        """La mano que se va a jugar (o la que se acaba de jugar): tipo, base × multiplicador y total."""
        p = self.partida
        y = 160
        if self._ultima:
            u = self._ultima
            self._ficha(lienzo, cx, y, u["r"].tipo.nombre, u["base"].entero, u["mult"].valor,
                        u["r"].total() if u["total"] else None, u.get("t_total"), u["r"].nivel)
            return
        r = p.evaluar_seleccion()
        if r is not None:
            self._ficha(lienzo, cx, y, r.tipo.nombre, r.puntos_base, r.multiplicador, r.total(), None, r.nivel)
            return
        # sin nada elegido: un recuadro vacío con la indicación
        marco = pygame.Rect(30, y, 220, 150)
        pygame.draw.rect(lienzo, estilo.TINTA_SUAVE, marco, 2, border_radius=12)
        self._texto(lienzo, f"Elige hasta {p.max_cartas_jugadas()} cartas", (cx, y + 44), 18, estilo.TINTA, "centro",
                    negrita=True)
        self._texto(lienzo, "para formar una mano", (cx, y + 70), 16, estilo.TINTA_SUAVE, "centro")
        self._texto(lienzo, "Enter: jugar · D: descartar", (cx, y + 108), 14, estilo.TINTA_SUAVE, "centro")

    def _ficha(self, lienzo, cx, y, nombre, base, mult, total, t_total, nivel=1):
        """Bloque de la izquierda con el tipo de mano, 'base × multiplicador' y el total."""
        self._texto(lienzo, nombre.upper(), (cx, y + 12), 22, estilo.LACRE, "centro", "titulo")
        if nivel > 1:   # la mano ha subido de nivel con los cantos
            self._texto(lienzo, f"NIVEL {nivel}", (cx, y + 33), 12, estilo.VIOLETA, "centro", "rotulo")
        self._caja(lienzo, pygame.Rect(36, y + 44, 88, 52), "BASE", str(base), estilo.AZUL)
        self._texto(lienzo, "×", (cx, y + 71), 30, estilo.TINTA, "centro", negrita=True)
        texto_mult = str(round(mult)) if abs(mult - round(mult)) < 0.01 else f"{round(mult, 2):g}".replace(".", ",")
        self._caja(lienzo, pygame.Rect(156, y + 44, 88, 52), "MULT.", texto_mult, estilo.LACRE)
        if total is not None:
            escala = 1.0
            if t_total is not None:
                escala = 1 + 0.35 * max(0.0, 1 - (self.tiempo - t_total) / 0.3)
            self._texto(lienzo, f"= {total}", (cx, y + 132), round(40 * escala), estilo.VERDE, "centro", negrita=True)

    def _caja(self, lienzo, rect, etiqueta, valor, color):
        pygame.draw.rect(lienzo, color, rect, border_radius=10)
        pygame.draw.rect(lienzo, estilo.TINTA, rect, 2, border_radius=10)
        self._texto(lienzo, etiqueta, (rect.x + 9, rect.y + 11), 11, estilo.BLANCO, "izq", "rotulo")
        self._texto(lienzo, valor, (rect.right - 10, rect.centery + 8), 28, estilo.BLANCO, "der", negrita=True)

    def _dibujar_resumen(self, lienzo, raton):
        self._oscurecer(lienzo, round(170 * limitar(self._t_resumen / 0.3)))
        vista_resumen.dibujar_resumen(lienzo, self._t_resumen, self.partida, self.partida.ronda)
        if self._t_resumen > 0.4:
            self.boton_continuar.rect.center = (640, vista_resumen.y_boton(self.partida))
            self.boton_continuar.dibujar(lienzo, raton)
        self.efectos.dibujar(lienzo)
