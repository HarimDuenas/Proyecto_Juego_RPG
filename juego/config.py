"""Valores que usa todo el juego: ventana, rutas y colores.

Si hay que cambiar el tamaño de la ventana o mover una carpeta, se cambia aquí
y en ningún otro lado.
"""

from pathlib import Path

# Ventana. Todos los assets se piden a este tamaño (ver docs/05-assets.md).
ANCHO = 1280
ALTO = 720
FPS = 60

# El título definitivo está por confirmar (ver docs/01-historia.md).
TITULO = "Blade Runner 2049 · RPG"

# Carpetas del proyecto, calculadas desde la ubicación de este archivo para que
# el juego funcione sin importar desde dónde se ejecute.
RAIZ = Path(__file__).resolve().parent.parent
CARPETA_HISTORIA = RAIZ / "historia"
CARPETA_ASSETS = RAIZ / "assets"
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

# Colores base de la interfaz, en RGB.
COLOR_FONDO = (15, 26, 33)
COLOR_TEXTO = (221, 231, 234)
COLOR_TEXTO_SUAVE = (147, 165, 174)
COLOR_ACENTO = (241, 154, 76)
