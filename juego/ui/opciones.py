"""Una lista de botones, uno debajo del otro.

La usan las decisiones de la historia y también los menús. Se maneja con el
ratón, con las flechas y Enter, o con los números 1 a 4.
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
    def __init__(self, zona, ancho=ANCHO, numerar=True):
        """zona es el rectángulo de la pantalla donde se centran los botones.

        Con numerar=True cada botón lleva su número adelante ("1. ...") y se
        puede elegir con esa tecla. Los menús lo usan en False.
        """
        self.zona = pygame.Rect(zona)
        self.ancho = ancho
        self.numerar = numerar
        self.fuente = recursos.fuente(23)
        self.botones = []      # pares (rectángulo, renglones de texto)
        self.apagadas = set()  # posiciones de los botones que no se pueden elegir
        self.seleccion = 0

    @property
    def visible(self):
        return bool(self.botones)

    def poner(self, textos, apagadas=()):
        """Arma un botón por cada texto.

        apagadas son las posiciones (desde 0) de los botones que se ven pero
        no se pueden elegir, como «Cargar partida» cuando no hay ninguna.
        """
        if self.numerar:
            textos = [f"{numero}. {texto}" for numero, texto in enumerate(textos, start=1)]
        renglones = [
            partir_en_lineas(texto, self.fuente, self.ancho - 2 * MARGEN) for texto in textos
        ]
        altos = [24 + len(r) * ALTO_RENGLON for r in renglones]
        alto_total = sum(altos) + SEPARACION * (len(altos) - 1)

        self.botones = []
        y = self.zona.centery - alto_total // 2
        for lineas, alto in zip(renglones, altos):
            rect = pygame.Rect(0, y, self.ancho, alto)
            rect.centerx = self.zona.centerx
            self.botones.append((rect, lineas))
            y += alto + SEPARACION

        self.apagadas = set(apagadas)
        self.seleccion = 0
        if self.seleccion in self.apagadas:
            self._mover(1)

    def quitar(self):
        self.botones = []
        self.apagadas = set()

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
                self._mover(-1)
            elif evento.key in TECLAS_ABAJO:
                self._mover(1)
            elif evento.key in TECLAS_ACEPTAR:
                return self.seleccion if self.seleccion not in self.apagadas else None
            elif self.numerar and evento.key in TECLAS_NUMERO:
                numero = TECLAS_NUMERO.index(evento.key)
                if numero < len(self.botones) and numero not in self.apagadas:
                    return numero
        return None

    def _mover(self, paso):
        """Mueve la selección saltándose los botones apagados."""
        for _ in self.botones:
            self.seleccion = (self.seleccion + paso) % len(self.botones)
            if self.seleccion not in self.apagadas:
                return

    def _boton_en(self, posicion):
        for indice, (rect, _) in enumerate(self.botones):
            if rect.collidepoint(posicion) and indice not in self.apagadas:
                return indice
        return None

    def dibujar(self, superficie):
        for indice, (rect, lineas) in enumerate(self.botones):
            apagado = indice in self.apagadas
            elegido = indice == self.seleccion and not apagado

            fondo = pygame.Surface(rect.size, pygame.SRCALPHA)
            fondo.fill((34, 52, 63, 240) if elegido else (*config.COLOR_FONDO, 225))
            superficie.blit(fondo, rect)
            if apagado:
                borde, color = (52, 68, 77), (88, 102, 110)
            else:
                borde = config.COLOR_ACENTO if elegido else config.COLOR_TEXTO_SUAVE
                color = config.COLOR_TEXTO
            pygame.draw.rect(superficie, borde, rect, width=2 if elegido else 1)

            y = rect.y + 12
            for linea in lineas:
                renglon = self.fuente.render(linea, True, color)
                superficie.blit(renglon, (rect.x + MARGEN, y))
                y += ALTO_RENGLON
