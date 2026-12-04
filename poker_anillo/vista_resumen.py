"""Panel que se abre al terminar una prueba: cinta con el título, estrellas de valoración, puntos y recompensa."""
from functools import lru_cache
from math import cos, pi, sin

import pygame

from . import config, estilo
from .animacion import limitar, rebote, salida
from .arte import Arte
from .dibujo import Pincel, aclarar, oscurecer

ANCHO = 760
ALTO_CON_RECOMPENSA, ALTO_SIN_RECOMPENSA = 560, 440
ORIGEN = (640 - ANCHO // 2, 66)                       # esquina superior izquierda del panel en la pantalla
DESTINO_MONEDAS = (92, 670)                           # el contador de anillos del panel izquierdo
LADO_MONEDA = 26
VUELO = 0.6
ANILLOS_X = (ANCHO // 2 - 90, ANCHO // 2, ANCHO // 2 + 90)
ANILLOS_Y = 196
T_ANILLO = 0.55          # segundo en que aparece el primer anillo; los demás van cada 0.28 s
FRASES = ("Por los pelos", "Buen paso", "¡Magistral!")


def alto_panel(partida):
    """Con recompensa el panel es más alto (lleva el desglose y las monedas)."""
    return ALTO_SIN_RECOMPENSA if partida.ha_perdido() or partida.ha_ganado() else ALTO_CON_RECOMPENSA


def y_boton(partida):
    return ORIGEN[1] + alto_panel(partida) - 10 + 46


def filas_recompensa(partida, ronda):
    """Renglones del desglose: (texto, monedas)."""
    filas = [("Prueba superada", partida.prueba_actual.recompensa)]
    if ronda.manos_restantes:
        filas.append((f"{ronda.manos_restantes} manos sin usar", ronda.manos_restantes * config.RECOMPENSA_POR_MANO))
    return filas


def monedas_visibles(total):
    return max(1, min(total, 14))


def valor_moneda(total, k):
    """Cuántas monedas del total representa la k-ésima moneda dibujada (se reparte exacto)."""
    n = monedas_visibles(total)
    return total // n + (1 if k < total % n else 0)


def t_total(partida, ronda):
    """Instante en que aparece la línea del total."""
    return 1.2 + 0.3 * len(filas_recompensa(partida, ronda))


def t_caida(k, partida, ronda):
    return t_total(partida, ronda) + 0.2 + 0.07 * k


def t_vuelo(k, partida, ronda):
    n = monedas_visibles(partida.recompensa_ronda())
    return t_total(partida, ronda) + 0.2 + 0.07 * n + 0.7 + 0.07 * k


def t_llegada(k, partida, ronda):
    return t_vuelo(k, partida, ronda) + VUELO


def valoracion(puntos, objetivo):
    """Estrellas ganadas (1 a 3) según lo que se pasa del objetivo."""
    razon = puntos / max(1, objetivo)
    return 3 if razon >= 2 else 2 if razon >= 1.35 else 1


def instante_anillo(i):
    return T_ANILLO + 0.28 * i


def posicion_anillo(i):
    """Dónde cae el anillo i en la pantalla (para lanzar chispas)."""
    return (ORIGEN[0] + ANILLOS_X[i], ORIGEN[1] + ANILLOS_Y)


@lru_cache(maxsize=2)
def _estrella(encendida):
    """Estrella de ocho puntas con una gema azul en el centro; apagada es de plomo."""
    lado = 64
    p = Pincel(lado, lado)
    c = lado / 2
    puntos = []
    for k in range(16):
        radio = 30 if k % 2 == 0 else 13
        puntos.append((c + radio * cos(pi * k / 8 - pi / 2), c + radio * sin(pi * k / 8 - pi / 2)))
    cuerpo = estilo.ORO_CLARO if encendida else (126, 116, 104)
    p.poligono(puntos, cuerpo, estilo.CUERO_OSCURO, 2.4)
    p.poligono([puntos[0], puntos[1], (c, c)], aclarar(cuerpo, 0.3))   # una cara iluminada
    p.circulo((c, c), 8, estilo.AZUL_CLARO if encendida else (96, 90, 84), estilo.CUERO_OSCURO, 2)
    if encendida:
        p.circulo((c - 2.5, c - 2.5), 2.2, (235, 245, 255))
    return p.resultado()


@lru_cache(maxsize=4)
def _cinta(ancho, color, borde):
    """Cinta con colas en forma de pico, hecha de cuero cosido."""
    alto = 96
    p = Pincel(ancho, alto)
    for lado in (0, 1):   # colas, un poco más oscuras y por detrás
        x0, x1 = (4, 96) if lado == 0 else (ancho - 96, ancho - 4)
        pico = x0 + 30 if lado == 0 else x1 - 30
        p.poligono([(x0, 26), (x1, 26), (x1, 92), (x0, 92), (pico, 59)], oscurecer(color, 0.35), borde, 2.4)
    p.poligono([(50, 8), (ancho - 50, 8), (ancho - 50, 78), (50, 78)], color, borde, 2.6)
    p.linea((58, 16), (ancho - 58, 16), (*aclarar(color, 0.35), 200), 1.4)
    p.linea((58, 70), (ancho - 58, 70), (*aclarar(color, 0.35), 200), 1.4)
    s = p.resultado()
    return s


def dibujar_resumen(lienzo, t, partida, ronda):
    """Dibuja el panel completo sobre `lienzo` en el instante `t` desde que se abrió."""
    p = partida
    perdida, ganada = p.ha_perdido(), p.ha_ganado()
    alto = alto_panel(p)
    base = pygame.Surface((ANCHO, alto), pygame.SRCALPHA)
    cx = ANCHO // 2
    base.blit(estilo.papel(ANCHO - 40, alto - 50, 20, estilo.PERGAMINO_CLARO), (20 - estilo.MARGEN_SOMBRA, 40 - estilo.MARGEN_SOMBRA))

    # cinta del título
    if perdida:
        color, borde, titulo, color_titulo = estilo.LACRE, estilo.CUERO_OSCURO, "SIN MANOS", estilo.BLANCO
    elif ganada:
        color, borde, titulo, color_titulo = (176, 128, 40), estilo.CUERO_OSCURO, "¡VICTORIA!", estilo.CUERO_OSCURO
    else:
        color, borde, titulo, color_titulo = estilo.CUERO, estilo.CUERO_OSCURO, "¡PRUEBA SUPERADA!", estilo.ORO_CLARO
    cinta = _cinta(ANCHO - 60, color, borde)
    caida = rebote(limitar((t - 0.1) / 0.5))
    base.blit(cinta, (30, 4 - round((1 - caida) * 60)))
    estilo.texto(base, titulo, (cx, 44 - round((1 - caida) * 60)), 40, color_titulo, "titulo", "centro",
                 sombra=None if ganada else estilo.SOMBRA)
    prueba = p.prueba_actual if not p.ha_ganado() and not p.ha_perdido() else None
    etapa = config.ETAPAS[min(p.etapa, len(config.ETAPAS)) - 1] if hasattr(p, "etapa") else ""
    estilo.texto(base, etapa.upper(), (cx, 124), 15, estilo.TINTA_SUAVE, "rotulo", "centro")

    # estrellas de valoración
    ganados = 0 if perdida else 3 if ganada else valoracion(ronda.puntos, ronda.objetivo)
    for i, x in enumerate(ANILLOS_X):
        encendido = i < ganados
        aparece = rebote(limitar((t - instante_anillo(i)) / 0.45))
        if aparece <= 0:
            continue
        img = _estrella(encendido)
        tam = max(4, round(64 * aparece * (1.15 if encendido else 0.85)))
        img = pygame.transform.rotozoom(img, (1 - aparece) * 120, tam / 64)
        if encendido:   # halo dorado detrás
            halo = pygame.Surface((120, 120), pygame.SRCALPHA)
            for k in range(8, 0, -1):
                pygame.draw.circle(halo, (*estilo.ORO_CLARO, 9), (60, 60), 7 * k)
            base.blit(halo, halo.get_rect(center=(x, ANILLOS_Y)))
        base.blit(img, img.get_rect(center=(x, ANILLOS_Y)))
    if ganados and not perdida and not ganada and t > instante_anillo(2) + 0.2:
        estilo.texto(base, FRASES[ganados - 1], (cx, 250), 20, estilo.LACRE, "titulo", "centro")
    elif perdida:
        estilo.texto(base, f"Te han faltado {ronda.objetivo - ronda.puntos} puntos", (cx, 250), 20, estilo.LACRE, "titulo", "centro")
    elif ganada:
        estilo.texto(base, "El Anillo llega al Monte del Destino", (cx, 250), 20, estilo.LACRE, "titulo", "centro")

    # puntos con contador y barra con la marca del objetivo
    avance = salida(limitar((t - 0.5) / 1.0))
    mostrados = round(ronda.puntos * avance)
    estilo.texto(base, "PUNTOS", (cx, 282), 14, estilo.TINTA_SUAVE, "rotulo", "centro")
    cifra = estilo.texto(base, str(mostrados), (cx - 28, 322), 54, estilo.TINTA if perdida else estilo.VERDE, "titulo", "centro")
    estilo.texto(base, f"de {ronda.objetivo}", (cifra.right + 10, 330), 24, estilo.TINTA_SUAVE, "cuerpo", "izq")
    barra = pygame.Rect(cx - 230, 358, 460, 16)
    escala = max(ronda.puntos, ronda.objetivo) * 1.05
    pygame.draw.rect(base, oscurecer(estilo.PERGAMINO_OSCURO, 0.2), barra, border_radius=8)
    relleno = barra.copy()
    relleno.w = round(barra.w * (ronda.puntos * avance) / escala)
    if relleno.w > 4:
        pygame.draw.rect(base, estilo.LACRE_CLARO if perdida else estilo.VERDE_CLARO, relleno, border_radius=8)
        pygame.draw.rect(base, (*aclarar(estilo.VERDE_CLARO, 0.4),), relleno.inflate(-6, -10).move(0, -3), border_radius=4) if not perdida else None
    pygame.draw.rect(base, estilo.TINTA, barra, 2, border_radius=8)
    x_obj = barra.x + round(barra.w * ronda.objetivo / escala)
    pygame.draw.line(base, estilo.ORO, (x_obj, barra.y - 6), (x_obj, barra.bottom + 6), 3)
    pygame.draw.polygon(base, estilo.ORO, [(x_obj - 6, barra.y - 12), (x_obj + 6, barra.y - 12), (x_obj, barra.y - 5)])

    # recompensa: renglones que entran uno a uno y el total
    if not perdida and not ganada:
        filas = filas_recompensa(p, ronda)
        for i, (etiqueta, valor) in enumerate(filas):
            a = limitar((t - 1.2 - 0.3 * i + 0.3) / 0.3)
            if a <= 0:
                continue
            desplazamiento = round((1 - salida(a)) * 24)
            y = 410 + 24 * i
            estilo.texto(base, etiqueta, (cx - 150 - desplazamiento, y), 18, estilo.TINTA_SUAVE, "cuerpo", "izq")
            estilo.texto(base, f"+{valor}", (cx + 150 + desplazamiento, y), 18, estilo.TINTA, "cuerpo", "der", negrita=True)
        y_total = 410 + 24 * len(filas) + 28
        tt = t_total(p, ronda)
        if t > tt:
            a = rebote(limitar((t - tt) / 0.4))
            pygame.draw.line(base, estilo.TINTA_SUAVE, (cx - 160, y_total - 26), (cx + 160, y_total - 26), 1)
            estilo.texto(base, f"+{p.recompensa_ronda()} anillos", (cx, y_total), max(10, round(32 * a)), estilo.ORO,
                         "titulo", "centro", negrita=True, sombra=oscurecer(estilo.PERGAMINO, 0.1))

    # el panel entra con un pequeño rebote
    escala = rebote(limitar(t / 0.45))
    if abs(escala - 1) > 0.005:
        base = pygame.transform.smoothscale(base, (max(8, round(ANCHO * escala)), max(8, round(alto * escala))))
    lienzo.blit(base, base.get_rect(center=(ORIGEN[0] + ANCHO // 2, ORIGEN[1] + alto // 2)))
    if not perdida and not ganada:
        _monedas(lienzo, t, p, ronda, ORIGEN[1] + 410 + 24 * len(filas_recompensa(p, ronda)) + 28 + 38)


def _monedas(lienzo, t, partida, ronda, y_fila):
    """Anillos de oro giratorios que caen sobre el total y después vuelan, una a una, al contador del panel izquierdo."""
    total = partida.recompensa_ronda()
    n = monedas_visibles(total)
    ancho_fila = n * LADO_MONEDA
    for k in range(n):
        caida = limitar((t - t_caida(k, partida, ronda)) / 0.35)
        if caida <= 0:
            continue
        reposo = (ORIGEN[0] + ANCHO // 2 - ancho_fila // 2 + LADO_MONEDA // 2 + k * LADO_MONEDA, y_fila)
        vuelo = limitar((t - t_vuelo(k, partida, ronda)) / VUELO)
        if vuelo >= 1:
            continue   # ya está en el contador
        fase = int(t * 14 + k * 3) % Arte.FASES_MONEDA
        if vuelo > 0:   # sale en arco hacia el contador, encogiéndose
            e = vuelo * vuelo * (3 - 2 * vuelo)
            x = reposo[0] + (DESTINO_MONEDAS[0] - reposo[0]) * e
            y = reposo[1] + (DESTINO_MONEDAS[1] - reposo[1]) * e - 90 * (1 - (2 * e - 1) ** 2)
            tam = max(14, round(30 * (1 - 0.45 * e)))
        else:           # cae desde arriba con un rebote, ya girando
            x = reposo[0]
            y = reposo[1] - (1 - rebote(caida)) * 70
            tam = 30
            if caida >= 1:
                fase = (k * 2) % Arte.FASES_MONEDA if int(t * 3 + k) % 4 else fase
        sombra = pygame.Surface((24, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(sombra, (0, 0, 0, 60), sombra.get_rect())
        if vuelo <= 0 and caida >= 1:
            lienzo.blit(sombra, sombra.get_rect(center=(x, reposo[1] + 17)))
        img = Arte.sprite_moneda(tam, fase)
        lienzo.blit(img, img.get_rect(center=(round(x), round(y))))
