"""El botón redondo de las instrucciones, arriba a la derecha del menú y de la pausa.

Es una esfera de vidrio con un signo de interrogación. De vez en cuando da un
salto con un rebote chico, se aplasta al caer y suelta dos ondas, para que se
note que se puede presionar. Se abre con un clic o con la I.
"""

import math

import pygame

from juego import audio, config, recursos

CENTRO = (config.ANCHO - 60, 50)
RADIO = 22
CICLO = 1.8                 # segundos entre un salto y el siguiente
SALTOS = ((0.0, 0.55, 11), (0.55, 0.8, 3))   # (empieza, termina, altura): el salto y el rebote
APLASTE = 0.12              # lo que dura aplastado al caer
ONDAS = (0.55, 0.8)         # cuándo nace cada onda: al caer de cada salto
VIDA_ONDA = 1.0
RADIO_ONDA = 54
TAMANO = RADIO_ONDA * 2 + 4

_esferas = {}   # las dos esferas ya dibujadas (normal y con el ratón encima)


def _esfera(encima):
    """Dibuja la esfera una sola vez, con luz arriba a la izquierda.

    Se calcula al triple de tamaño y se reduce, para que el borde salga suave.
    """
    if encima in _esferas:
        return _esferas[encima]
    escala = 3
    lado = RADIO * 2 * escala
    grande = pygame.Surface((lado, lado), pygame.SRCALPHA)
    luz = (-0.45, -0.6, 0.66)
    base = config.COLOR_ACENTO if encima else config.COLOR_FONDO
    for py in range(lado):
        for px in range(lado):
            nx = (px + 0.5) / (lado / 2) - 1
            ny = (py + 0.5) / (lado / 2) - 1
            d = nx * nx + ny * ny
            if d > 1:
                continue
            nz = math.sqrt(1 - d)
            difusa = max(0.0, nx * luz[0] + ny * luz[1] + nz * luz[2])
            borde = (1 - nz) ** 2.2      # el borde se enciende en cian, como vidrio con neón detrás
            brillo = max(0.0, difusa) ** 40   # el reflejo blanco
            color = []
            for b, a in zip(base, config.COLOR_ACENTO):
                valor = b * (0.45 + 0.75 * difusa) + a * borde * (0.3 if encima else 1.1) + 255 * brillo
                color.append(min(255, round(valor)))
            grande.set_at((px, py), (*color, 255))
    _esferas[encima] = pygame.transform.smoothscale(grande, (RADIO * 2, RADIO * 2))
    return _esferas[encima]


class BotonAyuda:
    def __init__(self):
        self.tiempo = 0.0
        self.encima = False
        fuente = recursos.fuente_titulo(28)
        self.signo = fuente.render("?", True, config.COLOR_ACENTO)
        self.signo_encima = fuente.render("?", True, config.COLOR_FONDO)

    def manejar_evento(self, evento):
        """Devuelve True si el jugador lo presionó."""
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_i:
            audio.tocar("elegir")
            return True
        if evento.type == pygame.MOUSEMOTION:
            encima = math.dist(evento.pos, CENTRO) <= RADIO + 4
            if encima and not self.encima:
                audio.tocar("clic")
            self.encima = encima
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if math.dist(evento.pos, CENTRO) <= RADIO + 4:
                audio.tocar("elegir")
                return True
        return False

    def actualizar(self, dt):
        self.tiempo += dt

    def _altura_y_forma(self, dentro):
        """Qué tan arriba va la esfera y cuánto se estira (+) o se aplasta (-)."""
        for empieza, termina, altura in SALTOS:
            if empieza <= dentro < termina:
                parte = (dentro - empieza) / (termina - empieza)
                # Se estira más mientras más rápido va: al despegar y al caer, no en la punta.
                return altura * 4 * parte * (1 - parte), 0.08 * altura / SALTOS[0][2] * abs(1 - 2 * parte)
        for _, termina, altura in SALTOS:
            if 0 <= dentro - termina < APLASTE:
                return 0, -0.16 * altura / SALTOS[0][2] * (1 - (dentro - termina) / APLASTE)
        return 0, 0

    def dibujar(self, superficie, avance=1.0):
        """avance va de 0 a 1, para que aparezca junto con el resto de la pantalla."""
        if avance <= 0:
            return
        capa = pygame.Surface((TAMANO, TAMANO), pygame.SRCALPHA)
        centro = (TAMANO // 2, TAMANO // 2)
        dentro = self.tiempo % CICLO

        for nace in ONDAS:
            edad = (dentro - nace) % CICLO
            if edad < VIDA_ONDA:
                parte = edad / VIDA_ONDA
                radio = round(RADIO + (RADIO_ONDA - RADIO) * parte)
                alfa = round(190 * (1 - parte) ** 1.5)
                pygame.draw.circle(capa, (*config.COLOR_ACENTO, alfa), centro, radio, 2)

        altura, forma = self._altura_y_forma(dentro)

        # La sombra en el piso: más chica y más clara mientras la esfera va arriba.
        lejos = altura / SALTOS[0][2]
        ancho_sombra = round(RADIO * 2 * (1 - 0.35 * lejos))
        sombra = pygame.Rect(0, 0, ancho_sombra, 8)
        sombra.center = (centro[0], centro[1] + RADIO + 3)
        pygame.draw.ellipse(capa, (0, 0, 0, round(150 * (1 - 0.6 * lejos))), sombra)

        # Se estira en el aire y se aplasta al caer, sin despegarse del piso al aplastarse.
        ancho = round(RADIO * 2 * (1 - forma))
        alto = round(RADIO * 2 * (1 + forma))
        esfera = pygame.transform.smoothscale(_esfera(self.encima), (ancho, alto))
        lugar = esfera.get_rect(midbottom=(centro[0], centro[1] + RADIO - round(altura)))
        capa.blit(esfera, lugar)

        signo = self.signo_encima if self.encima else self.signo
        capa.blit(signo, signo.get_rect(center=(lugar.centerx, lugar.centery + 2)))

        capa.set_alpha(round(255 * avance))
        superficie.blit(capa, capa.get_rect(center=CENTRO))
