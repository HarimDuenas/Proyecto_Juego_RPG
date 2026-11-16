"""La caja de abajo donde sale el texto de la escena, letra por letra."""

import pygame

from juego import config, recursos
from juego.ui.texto import partir_en_lineas

LETRAS_POR_SEGUNDO = 55
MARGEN = 28
ALTO_RENGLON = 32


class CajaTexto:
    def __init__(self):
        # Mismo tamaño que el asset caja_texto de docs/05-assets.md.
        self.rect = pygame.Rect(40, config.ALTO - 240, 1200, 220)
        self.fuente = recursos.fuente(24)
        self.fuente_nombre = recursos.fuente(24, negrita=True)
        self.habla = None
        self.lineas = []
        self._total = 0       # letras que tiene el texto completo
        self._letras = 0.0    # letras que ya se ven

        self._panel = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        self._panel.fill((*config.COLOR_FONDO, 228))
        pygame.draw.rect(self._panel, config.COLOR_TEXTO_SUAVE, self._panel.get_rect(), width=1)
        pygame.draw.line(self._panel, config.COLOR_ACENTO, (0, 0), (self.rect.width, 0), width=3)

    def mostrar(self, texto, habla=None):
        """Empieza a escribir un texto nuevo. habla es el nombre de quien lo dice."""
        self.habla = habla
        self.lineas = partir_en_lineas(texto, self.fuente, self.rect.width - 2 * MARGEN)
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
        x = self.rect.x + MARGEN
        y = self.rect.y + 18

        if self.habla:
            nombre = self.fuente_nombre.render(self.habla, True, config.COLOR_ACENTO)
            superficie.blit(nombre, (x, y))
        y += 38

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
            punta_x = self.rect.right - MARGEN
            punta_y = self.rect.bottom - 22
            pygame.draw.polygon(
                superficie,
                config.COLOR_ACENTO,
                [(punta_x - 16, punta_y - 10), (punta_x, punta_y - 10), (punta_x - 8, punta_y)],
            )
