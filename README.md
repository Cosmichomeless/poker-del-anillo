# Póker del Anillo

Juego de cartas hecho en Python con pygame. Cada partida es un viaje por la Tierra Media en cuatro etapas (La Comarca, Moria, Minas Tirith y el Monte del Destino). En cada etapa hay tres pruebas en las que hay que juntar una cantidad de puntos jugando manos de póker antes de quedarse sin manos. Entre prueba y prueba hay una tienda para comprar comodines que mejoran la puntuación y cantos que suben de nivel las manos.

Todo el arte (cartas, comodines, paisajes y botones) está dibujado en código con aspecto de manuscrito iluminado (pergamino envejecido, cuero rojo y oro viejo), así que el juego no necesita ficheros de imagen.

## Cómo ejecutarlo

Hace falta Python 3.10, 3.11, 3.12 o 3.13. Con Python 3.14 no funciona todavía porque pygame no carga las fuentes.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python main.py
```

## Cómo se juega

- Se reparten 8 cartas. Elige hasta 5 y juégalas para formar una mano de póker (pareja, trío, escalera, color, full...).
- Puntos de una mano = (puntos base de la mano + valor de las cartas que puntúan) × multiplicador.
- Cada prueba tiene 4 manos y 3 descartes. Descartar cambia las cartas elegidas por otras nuevas sin gastar una mano.
- Cada etapa tiene tres pruebas: la **Senda** y la **Travesía** se pueden jugar o saltar, y el **Guardián** es obligatorio.
- Si saltas una prueba te llevas una ventaja para más adelante: anillos, una mano o descartes extra, un comodín gratis o una tienda a mitad de precio. Pero no cobras la recompensa de esa prueba, y los objetivos siguen subiendo.
- Cada Guardián tiene una regla especial: el Jinete Negro te quita un descarte, el Balrog anula las cartas de Enanos, el Rey Brujo solo te deja jugar 3 cartas y Gollum te quita una mano y un descarte.
- Al superar una prueba se cobran anillos (más si sobran manos) y se pasa a la tienda.
- En la tienda se compran comodines (máximo 5, de un catálogo de 22). Cada uno suma puntos o multiplicador según su efecto: por palo, por tipo de mano, por los anillos ahorrados, en la última mano, contra los Guardianes... Si uno ya no te sirve, haz clic en él y pulsa VENDER: te devuelven la mitad de su precio (mínimo 1 anillo).
- En cada tienda hay además un **canto**: sube de nivel un tipo de mano (más puntos y más multiplicador) para el resto de la partida. Se pueden aprender varios y los niveles se acumulan.
- El botón CÓMO JUGAR del menú (o la tecla `H` en cualquier momento) abre la ayuda, con las reglas y una tabla de las manos con sus puntos y su nivel actual. Mientras está abierta el juego queda en pausa.
- Se gana al superar el último Guardián. El récord guarda cuántas pruebas se llegaron a superar.

### Controles

| Acción | Ratón | Teclado |
| --- | --- | --- |
| Elegir o soltar una carta | clic en la carta | `1` a `8` |
| Jugar la mano | botón JUGAR | `Enter` o `Espacio` |
| Descartar | botón DESCARTAR | `D` |
| Jugar o saltar una prueba | botones JUGAR y SALTAR | `Enter` y `S` |
| Comprar un comodín | clic en el comodín | `1` a `3` |
| Aprender el canto | clic en el canto | `4` |
| Cambiar las ofertas de la tienda | botón CAMBIAR | `R` |
| Salir de la tienda | botón SIGUIENTE | `Enter` |
| Vender un comodín | clic en el comodín y botón VENDER | `Supr` |
| Ayuda y tabla de manos | botones CÓMO JUGAR y MANOS | `H` |
| Volver al menú | | `Esc` |

Los palos son los cuatro bandos de la Tierra Media: Elfos (hoja azul), Enanos (martillo rojo), Hobbits (puerta redonda verde) y Orcos de Sauron (Ojo de llama).

## Pruebas

```bash
.venv/bin/python -m unittest
```

## Estructura

- `main.py`: arranca el juego.
- `poker_anillo/`: el código, un módulo por clase.
  - Lógica: `carta`, `baraja`, `evaluador_manos`, `resultado_mano`, `tipo_mano`, `ronda`, `partida`, `prueba`, `tipo_prueba`, `estado_prueba`, `ventaja`, `jefe`, `tienda`, `comodin*`, `catalogo_comodines`, `canto`, `catalogo_cantos`, `gestor_record`.
  - Interfaz: `juego`, `pantalla*`, `ayuda`, `vista_resumen`, `boton`, `carta_visual`, `fondo`, `particulas`, `animacion`, `arte`, `ilustraciones`, `dibujo`, `estilo`.
  - Las reglas (número de manos, objetivos de cada prueba, precios...) están todas en `config.py`.
- `tests/`: pruebas automáticas de la lógica, del arte, de las animaciones y de partidas completas.
