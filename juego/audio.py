"""Los sonidos del juego: efectos de la interfaz, música y ambiente de cada lugar.

Los efectos (el clic de los botones, el de elegir y el del logro) y algunos
ambientes se generan aquí mismo, sin archivos. La música y los demás ambientes
son archivos de assets/audio/. Cada uno de los tres tiene su volumen, que el
jugador cambia en Ajustes. Si la computadora no tiene sonido o falta un
archivo, el juego sigue en silencio en vez de fallar.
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

# Volumen de cada tipo de sonido, de 0 a 1. Lo cambia la pantalla de Ajustes.
volumenes = {"musica": 0.6, "ambiente": 0.5, "efectos": 1.0}

# El máximo de cada música, como parte del volumen de Música de Ajustes. La del
# juego va tenue para no tapar el ambiente ni distraer del texto.
TOPE_MUSICA = {"musica_juego": 0.4}

# Algunos ambientes son otro con distinto volumen: (archivo o generado, qué tan fuerte).
VARIANTES = {"viento_suave": ("ambiente_viento", 0.4)}

_efectos = {}
_activo = False


def iniciar(guardados=None):
    """Abre el sonido y arma los efectos. Si no hay tarjeta de sonido, no pasa nada.

    guardados son los volúmenes que el jugador dejó la última vez.
    """
    global _activo
    for tipo in volumenes:
        if guardados and tipo in guardados:
            volumenes[tipo] = guardados[tipo]
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(44100, -16, 2, 512)
        pygame.mixer.set_num_channels(16)   # que sobren canales mientras un ambiente se desvanece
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
    """Toca un efecto corto de la interfaz."""
    if _activo and nombre in _efectos:
        _efectos[nombre].set_volume(volumenes["efectos"])
        _efectos[nombre].play()


def poner_volumen(tipo, valor):
    """Cambia el volumen de "musica", "ambiente" o "efectos" y se oye al momento."""
    volumenes[tipo] = max(0.0, min(1.0, round(valor, 1)))
    if not _activo:
        return
    if tipo == "musica":
        pygame.mixer.music.set_volume(volumenes["musica"] * TOPE_MUSICA.get(_musica, 1.0))
    elif tipo == "ambiente" and _ambiente:
        _ambiente[2].set_volume(volumenes["ambiente"] * _factor(_ambiente[0]))


# --- Música y ambiente -------------------------------------------------------

FUNDIDO_MS = 1200          # cuánto tarda en entrar o salir la música y el ambiente

_musica = None             # el nombre de la que suena ahora
_ambiente = None           # (nombre, canal, sonido) del fondo que suena ahora
_sonidos = {}              # los ambientes ya cargados, para no leerlos otra vez


def _ruta(nombre):
    ruta = config.CARPETA_ASSETS / "audio" / f"{nombre}.ogg"
    return ruta if ruta.exists() else None


def musica(nombre):
    """Pone una música en bucle. Si ya está sonando esa misma, no la reinicia."""
    global _musica
    if not _activo or nombre == _musica:
        return
    ruta = _ruta(nombre)
    if ruta is None:
        return
    _musica = nombre
    pygame.mixer.music.load(str(ruta))
    pygame.mixer.music.set_volume(volumenes["musica"] * TOPE_MUSICA.get(nombre, 1.0))
    pygame.mixer.music.play(-1, fade_ms=FUNDIDO_MS)


def detener_musica():
    global _musica
    if _activo and _musica:
        pygame.mixer.music.fadeout(FUNDIDO_MS)
    _musica = None


def _factor(nombre):
    return VARIANTES[nombre][1] if nombre in VARIANTES else 1.0


def _sonido_de_ambiente(nombre):
    nombre = VARIANTES[nombre][0] if nombre in VARIANTES else nombre
    if nombre not in _sonidos:
        if nombre == "zumbido":
            _sonidos[nombre] = _zumbido()
        elif nombre == "casa":
            _sonidos[nombre] = _casa()
        elif nombre == "cupula":
            _sonidos[nombre] = _cupula()
        else:
            ruta = _ruta(nombre)
            _sonidos[nombre] = pygame.mixer.Sound(str(ruta)) if ruta else None
    return _sonidos[nombre]


def ambiente(nombre):
    """Cambia el sonido de fondo; el anterior se desvanece. None lo apaga."""
    global _ambiente
    if not _activo:
        return
    if _ambiente and _ambiente[0] == nombre:
        return
    if _ambiente:
        _ambiente[1].fadeout(FUNDIDO_MS)
        _ambiente = None
    sonido = _sonido_de_ambiente(nombre) if nombre else None
    if sonido is None:
        return
    # El volumen va en el sonido y no en el canal: el fundido de entrada lleva el
    # canal al máximo y borraría el volumen que eligió el jugador.
    sonido.set_volume(volumenes["ambiente"] * _factor(nombre))
    canal = sonido.play(-1, fade_ms=FUNDIDO_MS)
    if canal:
        _ambiente = (nombre, canal, sonido)


def _zumbido():
    """El zumbido eléctrico de los cuartos blancos: 4 segundos que se repiten sin corte."""
    frecuencia, _, canales = pygame.mixer.get_init()
    muestras = array.array("h")
    for i in range(frecuencia * 4):
        t = i / frecuencia
        # 60 Hz y sus armónicos dan vueltas completas en 4 s, así que el bucle no truena.
        onda = 0.6 * math.sin(math.tau * 60 * t) + 0.3 * math.sin(math.tau * 120 * t) + 0.1 * math.sin(math.tau * 180 * t)
        onda *= 0.85 + 0.15 * math.sin(math.tau * 0.5 * t)
        muestras.extend([int(32767 * 0.16 * onda)] * canales)
    return pygame.mixer.Sound(buffer=muestras.tobytes())


def _casa():
    """La cocina de Sapper: una olla que hierve despacio, un reloj de pared y el cuarto en calma.

    Son 8 segundos; el final se funde con el principio para que el bucle no se note.
    """
    import random

    frecuencia, _, canales = pygame.mixer.get_init()
    azar = random.Random(7)
    largo, cruce = frecuencia * 8, frecuencia // 2
    total = largo + cruce
    sonido = [0.0] * total

    # El cuarto: ruido muy bajo y opaco.
    grave = 0.0
    for i in range(total):
        grave = 0.985 * grave + 0.015 * azar.uniform(-1, 1)
        sonido[i] += 2.5 * grave

    # El reloj: tic y tac, uno por segundo.
    for segundo in range(9):
        inicio = segundo * frecuencia
        tono = 2600 if segundo % 2 else 2100
        for i in range(int(frecuencia * 0.012)):
            if inicio + i < total:
                t = i / frecuencia
                sonido[inicio + i] += 0.12 * math.exp(-t / 0.002) * math.sin(math.tau * tono * t)

    # La olla: burbujas que suben de tono y se apagan rápido.
    for _ in range(70):
        inicio = azar.randrange(total)
        base = azar.uniform(250, 600)
        dura = azar.uniform(0.02, 0.05)
        for i in range(int(frecuencia * dura)):
            if inicio + i < total:
                t = i / frecuencia
                tono = base * (1 + 2 * t / dura)
                sonido[inicio + i] += 0.08 * math.exp(-t / (dura / 3)) * math.sin(math.tau * tono * t)

    muestras = array.array("h")
    for i in range(largo):
        valor = sonido[i]
        if i < cruce:
            mezcla = i / cruce
            valor = valor * mezcla + sonido[largo + i] * (1 - mezcla)
        muestras.extend([max(-32767, min(32767, int(32767 * 0.5 * valor)))] * canales)
    return pygame.mixer.Sound(buffer=muestras.tobytes())


def _cupula():
    """La cúpula de Ana: un acorde suave que respira despacio, como la nieve que flota.

    Son 8 segundos y todas las notas dan vueltas completas en ese tiempo, así que el bucle no se nota.
    """
    frecuencia, _, canales = pygame.mixer.get_init()
    notas = (220, 277.5, 330, 440)   # un acorde mayor, con las frecuencias ajustadas a 8 s exactos
    muestras = array.array("h")
    for i in range(frecuencia * 8):
        t = i / frecuencia
        onda = sum(math.sin(math.tau * n * t) * (0.6 + 0.4 * math.sin(math.tau * (k + 1) / 8 * t))
                   for k, n in enumerate(notas)) / len(notas)
        muestras.extend([int(32767 * 0.12 * onda)] * canales)
    return pygame.mixer.Sound(buffer=muestras.tobytes())
