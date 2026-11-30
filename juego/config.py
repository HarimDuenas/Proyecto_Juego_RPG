"""Valores que usa todo el juego: ventana, rutas y colores.

Si hay que cambiar el tamaño de la ventana o mover una carpeta, se cambia aquí
y en ningún otro lado.
"""

import sys
from pathlib import Path

# Ventana. Todos los assets se piden a este tamaño (ver docs/05-assets.md).
ANCHO = 1280
ALTO = 720
FPS = 60

# El título definitivo está por confirmar (ver docs/01-historia.md).
TITULO = "Blade Runner 2049 · RPG"
# Cómo se reparte el título en la pantalla de inicio.
TITULO_ARRIBA = "Blade Runner"
TITULO_GRANDE = "2049"
SUBTITULO = "Un juego de decisiones"
SUBTITULO_CINEMATICA = "Que comience..."

# Carpetas del proyecto, calculadas desde la ubicación de este archivo para que
# el juego funcione sin importar desde dónde se ejecute.
RAIZ = Path(__file__).resolve().parent.parent
CARPETA_HISTORIA = RAIZ / "historia"
CARPETA_ASSETS = RAIZ / "assets"
# En el .exe, RAIZ es una carpeta temporal que se borra al cerrar el juego, así
# que las partidas y los logros se guardan junto al .exe.
if getattr(sys, "frozen", False):
    CARPETA_GUARDADO = Path(sys.executable).resolve().parent / "guardado"
else:
    CARPETA_GUARDADO = RAIZ / "guardado"

# Estadísticas de la partida y el valor con el que empiezan. Todas van de
# ESTADISTICA_MIN a ESTADISTICA_MAX (ver docs/02-arbol-de-decisiones.md).
ESTADISTICAS = {
    "humanidad": 50,
    "lealtad": 50,
    "desviacion": 0,
    "pistas": 0,
    "rastro": 0,
}
ESTADISTICA_MIN = 0
ESTADISTICA_MAX = 100

# Archivos de historia en el orden en que se juegan. Los que todavía no
# existen se saltan, así se puede jugar aunque falten capítulos.
ORDEN_CAPITULOS = [
    "prologo",
    "capitulo_1",
    "capitulo_2",
    "capitulo_3",
    "capitulo_4",
    "capitulo_5",
    "capitulo_6",
    "capitulo_7",
]

# Con qué empieza el id de las escenas de cada capítulo. Así los ids de un
# capítulo nunca chocan con los de otro, aunque los escriban dos personas.
PREFIJOS = {
    "prologo": "p_",
    "capitulo_1": "c1_",
    "capitulo_2": "c2_",
    "capitulo_3": "c3_",
    "capitulo_4": "c4_",
    "capitulo_5": "c5_",
    "capitulo_6": "c6_",
    "capitulo_7": "c7_",
}

# Decisiones planeadas por capítulo (ver docs/01-historia.md). El validador
# las usa para decir cuánto falta. El profesor pide 300 como mínimo en total.
DECISIONES_PLANEADAS = {
    "prologo": 10,
    "capitulo_1": 40,
    "capitulo_2": 50,
    "capitulo_3": 50,
    "capitulo_4": 50,
    "capitulo_5": 30,
    "capitulo_6": 50,
    "capitulo_7": 55,
}
MINIMO_DE_DECISIONES = 300

# Cuántas letras caben en pantalla. Un texto de escena más largo se sale de la
# caja de texto (son 3 renglones) y una opción más larga no cabe en su
# botón (son 2 renglones). El validador lo revisa.
MAX_LETRAS_TEXTO = 300
MAX_LETRAS_OPCION = 110

# Colores base de la interfaz, en RGB.
COLOR_FONDO = (15, 26, 33)
COLOR_TEXTO = (221, 231, 234)
COLOR_TEXTO_SUAVE = (147, 165, 174)
COLOR_ACENTO = (64, 228, 255)     # cian neón, como los anuncios de la ciudad
COLOR_ACENTO_2 = (255, 64, 170)   # magenta neón, para detalles y el glitch
COLOR_LINEA = (52, 68, 77)

# Más colores, cada uno con su uso, para que la interfaz no sea de un solo tono.
AMBAR = (255, 176, 72)
AZUL = (96, 150, 255)
MAGENTA = (255, 64, 170)
VERDE = (90, 228, 170)
ROJO = (255, 86, 86)
VIOLETA = (176, 132, 255)
DORADO = (232, 196, 92)
GRIS_CLARO = (196, 210, 216)

# Cada estadística tiene su color en la barra de arriba.
COLORES_ESTADISTICAS = {
    "humanidad": AMBAR,
    "lealtad": AZUL,
    "desviacion": MAGENTA,
    "pistas": VERDE,
    "rastro": ROJO,
}

# La pestaña del nombre lleva el color de quien habla. Los demás van en gris claro.
COLORES_PERSONAJES = {
    "L": COLOR_ACENTO,
    "Luv": ROJO,
    "Joshi": AZUL,
    "Joi": MAGENTA,
    "Wallace": DORADO,
    "Deckard": AMBAR,
    "Ana": VIOLETA,
    "Freysa": VERDE,
    "Sapper Morton": VERDE,
    "Mariette": MAGENTA,
    "Mister Cotton": AMBAR,
}
