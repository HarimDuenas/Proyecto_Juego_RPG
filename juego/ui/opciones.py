"""Los botones de las opciones de una decisión.

Se manejan con el ratón, con las flechas y Enter, o con los números 1 a 4.
"""

import pygame

from juego import config, recursos
from juego.ui.texto import partir_en_lineas

ANCHO = 760
MARGEN = 22
ALTO_RENGLON = 30
SEPARACION = 14

TECLAS_ARRIBA = (pygame.K_UP, pygame.K_w)
TECLAS_ABAJO = (pygame.K_DOWN, pygame.K_s)
TECLAS_ACEPTAR = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)
TECLAS_NUMERO = (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4)


class ListaOpciones:
    def __init__(self, zona):
        """zona es el rectángulo de la pantalla donde se centran los botones."""
        self.zona = pygame.Rect(zona)
        self.fuente = recursos.fuente(23)
        self.botones = []      # pares (rectángulo, renglones de texto)
        self.seleccion = 0

    @property
    def visible(self):
        return bool(self.botones)

    def poner(self, textos):
        """Arma un botón por cada texto, uno debajo del otro."""
        renglones = [
            partir_en_lineas(f"{numero}. {texto}", self.fuente, ANCHO - 2 * MARGEN)
            for numero, texto in enumerate(textos, start=1)
        ]
        altos = [24 + len(r) * ALTO_RENGLON for r in renglones]
        alto_total = sum(altos) + SEPARACION * (len(altos) - 1)

        self.botones = []
        y = self.zona.centery - alto_total // 2
        for lineas, alto in zip(renglones, altos):
            rect = pygame.Rect(0, y, ANCHO, alto)
            rect.centerx = self.zona.centerx
            self.botones.append((rect, lineas))
            y += alto + SEPARACION
        self.seleccion = 0

    def quitar(self):
        self.botones = []

    def manejar_evento(self, evento):
        """Devuelve el número de la opción elegida (desde 0) o None."""
        if not self.visible:
            return None

        if evento.type == pygame.MOUSEMOTION:
            sobre = self._boton_en(evento.pos)
            if sobre is not None:
                self.seleccion = sobre
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            return self._boton_en(evento.pos)
        elif evento.type == pygame.KEYDOWN:
            if evento.key in TECLAS_ARRIBA:
                self.seleccion = (self.seleccion - 1) % len(self.botones)
            elif evento.key in TECLAS_ABAJO:
                self.seleccion = (self.seleccion + 1) % len(self.botones)
            elif evento.key in TECLAS_ACEPTAR:
                return self.seleccion
            elif evento.key in TECLAS_NUMERO:
                numero = TECLAS_NUMERO.index(evento.key)
                if numero < len(self.botones):
                    return numero
        return None

    def _boton_en(self, posicion):
        for indice, (rect, _) in enumerate(self.botones):
            if rect.collidepoint(posicion):
                return indice
        return None

    def dibujar(self, superficie):
        for indice, (rect, lineas) in enumerate(self.botones):
            elegido = indice == self.seleccion
            fondo = pygame.Surface(rect.size, pygame.SRCALPHA)
            fondo.fill((34, 52, 63, 240) if elegido else (*config.COLOR_FONDO, 225))
            superficie.blit(fondo, rect)
            borde = config.COLOR_ACENTO if elegido else config.COLOR_TEXTO_SUAVE
            pygame.draw.rect(superficie, borde, rect, width=2 if elegido else 1)

            y = rect.y + 12
            for linea in lineas:
                renglon = self.fuente.render(linea, True, config.COLOR_TEXTO)
                superficie.blit(renglon, (rect.x + MARGEN, y))
                y += ALTO_RENGLON
