"""Quita el fondo verde de un personaje y lo guarda listo para el juego.

Los personajes se generan sobre un fondo verde liso, que es fácil de quitar
porque nada del personaje es verde. Esto lo recorta a 2:3, lo reduce a
600 x 900 y deja el fondo transparente (ver docs/05-assets.md).

Uso, desde la carpeta del proyecto:
    .venv\\Scripts\\python herramientas\\quitar_fondo_verde.py imagen.jpg sapper_neutral
"""

import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame

ANCHO, ALTO = 600, 900
CARPETA = Path(__file__).resolve().parent.parent / "assets" / "personajes"


def quitar_fondo(entrada, nombre):
    pygame.init()
    pygame.display.set_mode((1, 1))
    imagen = pygame.image.load(str(entrada)).convert()

    # Si sobra ancho se recorta por los lados; si sobra alto, por abajo.
    w, h = imagen.get_size()
    if w / h > ANCHO / ALTO:
        nuevo_w = round(h * ANCHO / ALTO)
        imagen = imagen.subsurface(((w - nuevo_w) // 2, 0, nuevo_w, h))
    else:
        imagen = imagen.subsurface((0, 0, w, round(w * ALTO / ANCHO)))
    imagen = pygame.transform.smoothscale(imagen, (ANCHO, ALTO))

    salida = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    for y in range(ALTO):
        for x in range(ANCHO):
            r, g, b, _ = imagen.get_at((x, y))
            verde = g - max(r, b)   # qué tanto más verde que los otros dos colores
            if verde > 90:
                continue            # es fondo: se queda transparente
            alfa = 255 if verde < 30 else round(255 * (90 - verde) / 60)
            # En la orilla se cuela algo de verde; se baja al nivel de los otros dos.
            if verde > 0:
                g = max(r, b)
            salida.set_at((x, y), (r, g, b, alfa))

    destino = CARPETA / f"{nombre}.png"
    pygame.image.save(salida, str(destino))
    return destino


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Uso: python herramientas/quitar_fondo_verde.py imagen.jpg nombre_del_personaje")
        sys.exit(1)
    print("Guardado en", quitar_fondo(sys.argv[1], sys.argv[2]))
