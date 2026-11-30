"""Piezas de dibujo que comparten las pantallas: paneles, lluvia, partículas y glitch.

Nada de esto cambia la partida; solo es cómo se ve.
"""

import math
import random

import pygame

from juego import config


def suavizar(t):
    """De 0 a 1 con arranque y frenado suaves. Sirve para las animaciones."""
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# --- Paneles con esquinas cortadas ---------------------------------------

def puntos_cortados(rect, corte=12):
    """Las esquinas de arriba a la derecha y de abajo a la izquierda van en diagonal."""
    x, y, w, h = rect
    return [
        (x, y), (x + w - corte, y), (x + w, y + corte),
        (x + w, y + h), (x + corte, y + h), (x, y + h - corte),
    ]


def panel(superficie, rect, relleno=None, alfa=225, borde=None, grueso=1, corte=12):
    """Dibuja un panel semitransparente con las esquinas cortadas."""
    rect = pygame.Rect(rect)
    capa = pygame.Surface(rect.size, pygame.SRCALPHA)
    local = puntos_cortados((0, 0, rect.w, rect.h), corte)
    pygame.draw.polygon(capa, (*(relleno or config.COLOR_FONDO), alfa), local)
    superficie.blit(capa, rect)
    if borde:
        pygame.draw.polygon(superficie, borde, puntos_cortados((rect.x, rect.y, rect.w - 1, rect.h - 1), corte), grueso)


# --- Texto ------------------------------------------------------------------

def texto_espaciado(texto, fuente, color, separacion):
    """Renderiza el texto con espacio extra entre letras, como en los títulos."""
    letras = [fuente.render(letra, True, color) for letra in texto]
    ancho = sum(l.get_width() for l in letras) + separacion * (len(letras) - 1)
    sup = pygame.Surface((max(1, ancho), fuente.get_height()), pygame.SRCALPHA)
    x = 0
    for letra in letras:
        sup.blit(letra, (x, 0))
        x += letra.get_width() + separacion
    return sup


def halo(sup, color, radio=6, fuerza=140):
    """Una copia borrosa y teñida de sup, para ponerla detrás y que brille."""
    w, h = sup.get_size()
    chica = pygame.transform.smoothscale(sup, (max(1, w // radio), max(1, h // radio)))
    borrosa = pygame.transform.smoothscale(chica, (w, h))
    borrosa.fill((*color, 0), special_flags=pygame.BLEND_RGBA_MAX)
    borrosa.fill((255, 255, 255, fuerza), special_flags=pygame.BLEND_RGBA_MULT)
    return borrosa


def colorear(sup, color, alfa=150):
    copia = sup.copy()
    copia.fill((*color, 0), special_flags=pygame.BLEND_RGBA_MAX)
    copia.fill((255, 255, 255, alfa), special_flags=pygame.BLEND_RGBA_MULT)
    return copia


def vineta(tamano=(config.ANCHO, config.ALTO), fuerza=200):
    """Oscurece las orillas de la pantalla en forma de óvalo."""
    chica = pygame.Surface((64, 36), pygame.SRCALPHA)
    for y in range(36):
        for x in range(64):
            d = math.hypot((x - 31.5) / 32, (y - 17.5) / 18)
            alfa = int(fuerza * min(1, max(0, (d - 0.55) / 0.6)) ** 1.6)
            chica.set_at((x, y), (5, 10, 14, alfa))
    return pygame.transform.smoothscale(chica, tamano)


def desenfocar(sup, factor=10):
    w, h = sup.get_size()
    chica = pygame.transform.smoothscale(sup, (max(1, w // factor), max(1, h // factor)))
    return pygame.transform.smoothscale(chica, (w, h))


# --- Lluvia y partículas ----------------------------------------------------

class Lluvia:
    """Gotas que caen en diagonal y vuelven a empezar arriba."""

    def __init__(self, cantidad=220, alfa=(25, 80)):
        self.gotas = [self._nueva(arriba=False) for _ in range(cantidad)]
        self.alfa = alfa

    def _nueva(self, arriba=True):
        return [
            random.uniform(-150, config.ANCHO),
            random.uniform(-60, 0) if arriba else random.uniform(0, config.ALTO),
            random.uniform(14, 34),                 # largo
            random.uniform(700, 1100),              # velocidad
            random.randint(25, 80),                 # transparencia
        ]

    def actualizar(self, dt):
        for gota in self.gotas:
            gota[1] += gota[3] * dt
            gota[0] -= gota[3] * 0.25 * dt
            if gota[1] > config.ALTO:
                gota[:] = self._nueva()

    def dibujar(self, superficie):
        capa = pygame.Surface((config.ANCHO, config.ALTO), pygame.SRCALPHA)
        for x, y, largo, _, alfa in self.gotas:
            pygame.draw.line(capa, (190, 210, 225, alfa), (x, y), (x - largo * 0.25, y + largo))
        superficie.blit(capa, (0, 0))


class Particulas:
    """Puntos de luz de neón que suben despacio y parpadean."""

    def __init__(self, cantidad=40):
        self.puntos = [self._nueva(abajo=False) for _ in range(cantidad)]
        self._brillos = {}

    def _nueva(self, abajo=True):
        return [
            random.uniform(0, config.ANCHO),
            config.ALTO + 10 if abajo else random.uniform(0, config.ALTO),
            random.uniform(8, 26),                  # velocidad hacia arriba
            random.choice([1, 1, 2, 2, 3]),         # tamaño
            random.choice([config.COLOR_ACENTO, config.COLOR_ACENTO, config.COLOR_ACENTO_2]),
            random.uniform(0, math.tau),            # fase del parpadeo
        ]

    def actualizar(self, dt):
        for p in self.puntos:
            p[1] -= p[2] * dt
            p[0] += math.sin(p[5] + p[1] / 60) * 6 * dt
            p[5] += dt * 2
            if p[1] < -10:
                p[:] = self._nueva()

    def _brillo(self, tam, color):
        clave = (tam, color)
        if clave not in self._brillos:
            r = tam * 4
            sup = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            for k in range(r, 0, -1):
                pygame.draw.circle(sup, (*color, int(60 * (1 - k / r)) + 6), (r, r), k)
            self._brillos[clave] = sup
        return self._brillos[clave]

    def dibujar(self, superficie):
        for x, y, _, tam, color, fase in self.puntos:
            if math.sin(fase) < -0.6:
                continue   # parpadeo: a ratos se apaga
            brillo = self._brillo(tam, color)
            superficie.blit(brillo, brillo.get_rect(center=(x, y)))
            pygame.draw.circle(superficie, color, (x, y), max(1, tam // 2))


# --- Glitch -----------------------------------------------------------------

class Glitch:
    """Cada tantos segundos el texto se descompone un instante, como una señal que falla."""

    def __init__(self, cada=(3.0, 5.0), dura=0.22):
        self.cada = cada
        self.dura = dura
        self._espera = random.uniform(*cada)
        self._activo = 0.0

    def disparar(self):
        self._activo = self.dura

    def actualizar(self, dt):
        if self._activo > 0:
            self._activo -= dt
            return
        self._espera -= dt
        if self._espera <= 0:
            self._espera = random.uniform(*self.cada)
            self._activo = self.dura

    @property
    def activo(self):
        return self._activo > 0

    def dibujar(self, superficie, sup, rect):
        """Dibuja sup en rect; si el glitch está activo, con copias y franjas corridas."""
        if not self.activo:
            superficie.blit(sup, rect)
            return
        fuerza = random.randint(3, 8)
        superficie.blit(colorear(sup, config.COLOR_ACENTO_2), rect.move(-fuerza, 0))
        superficie.blit(colorear(sup, config.COLOR_ACENTO), rect.move(fuerza, 0))
        superficie.blit(sup, rect)
        w, h = sup.get_size()
        for _ in range(3):
            alto = random.randint(3, max(4, h // 10))
            y = random.randint(0, h - alto)
            franja = sup.subsurface((0, y, w, alto))
            superficie.blit(franja, (rect.x + random.randint(-14, 14), rect.y + y))
