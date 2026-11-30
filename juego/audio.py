"""Los sonidos del juego: efectos cortos, música y lluvia de fondo.

Los efectos (el clic de los botones, el de elegir y el del logro) se generan
aquí mismo con senos, sin archivos. La música y la lluvia son archivos de
assets/audio/ (ver docs/05-assets.md). Si la computadora no tiene sonido o
falta un archivo, el juego sigue en silencio en vez de fallar.
"""

import array
import math

import pygame

from juego import config

# Cada efecto es una lista de notas (frecuencia en Hz, duración en segundos) y su volumen.
EFECTOS = {
    "clic": ([(1800, 0.025)], 0.12),
    "elegir": ([(660, 0.05), (990, 0.09)], 0.2),
    "logro": ([(523, 0.09), (659, 0.09), (784, 0.09), (1047, 0.4)], 0.22),
}

_efectos = {}
_activo = False
silencio = False


def iniciar(en_silencio=False):
    """Abre el sonido y arma los efectos. Si no hay tarjeta de sonido, no pasa nada."""
    global _activo, silencio
    silencio = en_silencio
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(44100, -16, 2, 512)
    except pygame.error:
        _activo = False
        return
    _activo = True
    for nombre, (notas, volumen) in EFECTOS.items():
        _efectos[nombre] = _armar(notas, volumen)


def _armar(notas, volumen):
    """Convierte las notas en un sonido: cada una sube rápido y se apaga despacio."""
    frecuencia, _, canales = pygame.mixer.get_init()
    muestras = array.array("h")
    for tono, duracion in notas:
        total = int(frecuencia * duracion)
        for i in range(total):
            t = i / frecuencia
            envolvente = min(1.0, t / 0.004) * math.exp(-5 * t / duracion)
            onda = math.sin(math.tau * tono * t) + 0.3 * math.sin(math.tau * tono * 2 * t)
            valor = int(32767 * volumen * envolvente * onda / 1.3)
            muestras.extend([valor] * canales)
    return pygame.mixer.Sound(buffer=muestras.tobytes())


def tocar(nombre):
    """Toca un efecto corto, si el sonido está prendido."""
    if _activo and not silencio and nombre in _efectos:
        _efectos[nombre].play()
