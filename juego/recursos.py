"""Carga imágenes y fuentes, y las guarda para no leerlas del disco en cada cuadro.

Si una imagen no existe el juego no se cae: devuelve un recuadro gris con el
nombre del archivo que esperaba (ver docs/05-assets.md).
"""

import pygame

from juego import config

EXTENSIONES = (".png", ".jpg", ".jpeg")

# Fuentes que se prueban, en orden. Si la computadora no tiene ninguna, Pygame
# usa la suya. Tahoma viene en todo Windows. No se usa Segoe UI ni Arial porque
# Pygame, al pedirlas por nombre, agarra sus variantes delgadas.
FUENTES = "tahoma,verdana,dejavusans,freesans"
# Para títulos y etiquetas. Bahnschrift viene en Windows 10 y 11.
FUENTES_TITULO = "bahnschrift,tahoma,dejavusans"

_imagenes = {}
_fuentes = {}


def fuente(tamano, negrita=False):
    """Devuelve la fuente del juego en el tamaño pedido."""
    clave = (tamano, negrita)
    if clave not in _fuentes:
        if not pygame.font.get_init():
            pygame.font.init()
        _fuentes[clave] = pygame.font.SysFont(FUENTES, tamano, bold=negrita)
    return _fuentes[clave]


def fuente_titulo(tamano):
    """La fuente de los títulos, los menús y las etiquetas."""
    clave = ("titulo", tamano)
    if clave not in _fuentes:
        if not pygame.font.get_init():
            pygame.font.init()
        _fuentes[clave] = pygame.font.SysFont(FUENTES_TITULO, tamano)
    return _fuentes[clave]


def imagen(carpeta, nombre, tamano):
    """Devuelve una imagen de assets/ ya ajustada al tamaño pedido.

    carpeta es la subcarpeta de assets ("fondos", "personajes"...) y nombre va
    sin extensión ("granja_exterior").
    """
    clave = (carpeta, nombre, tamano)
    if clave not in _imagenes:
        _imagenes[clave] = _cargar(carpeta, nombre, tamano)
    return _imagenes[clave]


def existe(carpeta, nombre):
    """True si la imagen ya está en assets/, con cualquiera de las extensiones."""
    return _buscar(carpeta, nombre) is not None


def _cargar(carpeta, nombre, tamano):
    ruta = _buscar(carpeta, nombre)
    if ruta is None:
        return _recuadro_gris(f"falta: {carpeta}/{nombre}", tamano)
    try:
        cargada = pygame.image.load(str(ruta)).convert_alpha()
    except pygame.error:
        return _recuadro_gris(f"no se pudo abrir: {carpeta}/{ruta.name}", tamano)
    return pygame.transform.smoothscale(cargada, tamano)


def _buscar(carpeta, nombre):
    for extension in EXTENSIONES:
        ruta = config.CARPETA_ASSETS / carpeta / f"{nombre}{extension}"
        if ruta.exists():
            return ruta
    return None


def _recuadro_gris(mensaje, tamano):
    """El recuadro que se dibuja en lugar de una imagen que falta."""
    superficie = pygame.Surface(tamano, pygame.SRCALPHA)
    superficie.fill((72, 80, 86, 235))
    pygame.draw.rect(superficie, (130, 140, 146), superficie.get_rect(), width=3)
    texto = fuente(22).render(mensaje, True, (215, 220, 224))
    superficie.blit(texto, texto.get_rect(center=superficie.get_rect().center))
    return superficie
