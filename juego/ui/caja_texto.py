"""La caja de abajo donde sale el texto de la escena, letra por letra.

El nombre de quien habla va en una pestaña encima de la caja, para que no le
quite renglones al texto. Si la escena es narración, la pestaña no sale.
"""

import math

import pygame

from juego import config, recursos
from juego.ui import efectos
from juego.ui.texto import partir_en_lineas

LETRAS_POR_SEGUNDO = 55
MARGEN = 28

# De estos números sale cuánto texto cabe en una escena. Si se cambian, hay
# que revisar MAX_LETRAS_TEXTO en config.py y correr las pruebas: una de ellas
# comprueba que todos los textos de la historia siguen cabiendo.
RENGLONES = 3
ALTO_RENGLON = 30
TAMANO_LETRA = 23
ALTO = 132
ALTO_PESTANA = 38


class CajaTexto:
    def __init__(self):
        self.rect = pygame.Rect(40, config.ALTO - ALTO - 20, 1200, ALTO)
        self.fuente = recursos.fuente(TAMANO_LETRA)
        self.fuente_nombre = recursos.fuente(TAMANO_LETRA, negrita=True)
        self.habla = None
        self.lineas = []
        self._total = 0       # letras que tiene el texto completo
        self._letras = 0.0    # letras que ya se ven

        # Panel con las esquinas cortadas y una línea de neón arriba.
        self._panel = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        efectos.panel(self._panel, self._panel.get_rect(), alfa=230, borde=(88, 106, 116), corte=16)
        pygame.draw.line(self._panel, config.COLOR_ACENTO, (0, 0), (self.rect.width - 17, 0), width=3)

    @property
    def tope(self):
        """Hasta dónde llega la caja hacia arriba, contando la pestaña del nombre."""
        return self.rect.top - ALTO_PESTANA

    def partir(self, texto):
        """Devuelve el texto partido en los renglones que ocuparía en la caja."""
        return partir_en_lineas(texto, self.fuente, self.rect.width - 2 * MARGEN)

    def mostrar(self, texto, habla=None):
        """Empieza a escribir un texto nuevo. habla es el nombre de quien lo dice."""
        self.habla = habla
        self.lineas = self.partir(texto)
        self._total = sum(len(linea) for linea in self.lineas)
        self._letras = 0.0

    @property
    def completa(self):
        """True cuando ya se ve todo el texto."""
        return self._letras >= self._total

    def completar(self):
        """Muestra de golpe lo que falta. Es lo que pasa si el jugador se adelanta."""
        self._letras = float(self._total)

    def actualizar(self, dt):
        if not self.completa:
            self._letras = min(self._total, self._letras + LETRAS_POR_SEGUNDO * dt)

    def dibujar(self, superficie, flecha=False):
        """Dibuja la caja. flecha=True pinta la señal de 'presiona para seguir'."""
        superficie.blit(self._panel, self.rect)
        if self.habla:
            self._dibujar_pestana(superficie)

        x = self.rect.x + MARGEN
        y = self.rect.y + 16
        faltan = int(self._letras)
        for linea in self.lineas:
            if faltan <= 0:
                break
            visible = linea[:faltan]
            faltan -= len(linea)
            renglon = self.fuente.render(visible, True, config.COLOR_TEXTO)
            superficie.blit(renglon, (x, y))
            y += ALTO_RENGLON

        if flecha and self.completa:
            # La flecha sube y baja para invitar a seguir.
            punta_x = self.rect.right - MARGEN
            punta_y = self.rect.bottom - 16 + round(3 * math.sin(pygame.time.get_ticks() / 180))
            pygame.draw.polygon(
                superficie,
                config.COLOR_ACENTO,
                [(punta_x - 16, punta_y - 10), (punta_x, punta_y - 10), (punta_x - 8, punta_y)],
            )

    def _dibujar_pestana(self, superficie):
        """La pestaña con el nombre de quien habla, pegada arriba de la caja."""
        nombre = self.fuente_nombre.render(self.habla, True, config.COLOR_FONDO)
        ancho = nombre.get_width() + 2 * MARGEN
        x, y = self.rect.x, self.tope + 2
        # Pestaña del color del personaje, con el lado derecho en diagonal.
        color = config.COLORES_PERSONAJES.get(self.habla, config.GRIS_CLARO)
        pygame.draw.polygon(
            superficie, color,
            [(x, y), (x + ancho, y), (x + ancho + 18, y + ALTO_PESTANA - 2), (x, y + ALTO_PESTANA - 2)],
        )
        superficie.blit(nombre, (x + MARGEN, y + 5))
