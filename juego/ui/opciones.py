"""Una lista de botones, uno debajo del otro.

La usan las decisiones de la historia y también los menús. Se maneja con el
ratón, con las flechas y Enter, o con los números 1 a 4.

Hay dos estilos: "panel" (botones con esquinas cortadas, para las decisiones)
y "texto" (solo letras con adornos a los lados, para el menú principal). Las
animaciones se calculan con el reloj de Pygame, así que la lista no necesita
que nadie le llame actualizar().
"""

import pygame

from juego import audio, config, recursos
from juego.ui import efectos
from juego.ui.texto import partir_en_lineas

ANCHO = 760
MARGEN = 22
ALTO_RENGLON = 30
SEPARACION = 14
ALTO_TEXTO = 52        # alto de cada opción en el estilo "texto"
ENTRADA = 0.28         # segundos que tarda cada botón en aparecer
RETRASO = 0.07         # cuánto espera cada botón después del anterior

TECLAS_ARRIBA = (pygame.K_UP, pygame.K_w)
TECLAS_ABAJO = (pygame.K_DOWN, pygame.K_s)
TECLAS_ACEPTAR = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)
TECLAS_NUMERO = (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4)


class ListaOpciones:
    def __init__(self, zona, ancho=ANCHO, numerar=True, estilo="panel", abajo=False):
        """zona es el rectángulo de la pantalla donde se acomodan los botones.

        Con numerar=True cada botón lleva su número adelante ("1. ...") y se
        puede elegir con esa tecla. Los menús lo usan en False. Con abajo=True
        los botones se pegan al borde de abajo de la zona en vez de centrarse.
        """
        self.zona = pygame.Rect(zona)
        self.ancho = ancho
        self.numerar = numerar
        self.estilo = estilo
        self.abajo = abajo
        self.fuente = recursos.fuente(23)
        self.fuente_texto = recursos.fuente_titulo(28)
        self.botones = []      # pares (rectángulo, renglones de texto)
        self.apagadas = set()  # posiciones de los botones que no se pueden elegir
        self.seleccion = 0
        self._inicio = 0       # cuándo aparecieron, en milisegundos
        self._marca_y = None   # dónde van los adornos del estilo "texto"

    @property
    def visible(self):
        return bool(self.botones)

    def poner(self, textos, apagadas=(), retraso=0.0):
        """Arma un botón por cada texto.

        apagadas son las posiciones (desde 0) de los botones que se ven pero
        no se pueden elegir, como «Cargar partida» cuando no hay ninguna.
        retraso son los segundos que esperan antes de empezar a aparecer.
        """
        if self.numerar:
            textos = [f"{numero}. {texto}" for numero, texto in enumerate(textos, start=1)]
        if self.estilo == "texto":
            renglones = [[texto] for texto in textos]
            altos = [ALTO_TEXTO] * len(textos)
            separacion = 0
        else:
            renglones = [
                partir_en_lineas(texto, self.fuente, self.ancho - 2 * MARGEN) for texto in textos
            ]
            altos = [24 + len(r) * ALTO_RENGLON for r in renglones]
            separacion = SEPARACION
        alto_total = sum(altos) + separacion * (len(altos) - 1)

        self.botones = []
        if self.abajo:
            y = self.zona.bottom - alto_total - SEPARACION
        else:
            y = self.zona.centery - alto_total // 2
        for lineas, alto in zip(renglones, altos):
            rect = pygame.Rect(0, y, self.ancho, alto)
            rect.centerx = self.zona.centerx
            self.botones.append((rect, lineas))
            y += alto + separacion

        self.apagadas = set(apagadas)
        self.seleccion = 0
        if self.seleccion in self.apagadas:
            self._mover(1)
        self._inicio = pygame.time.get_ticks() + round(retraso * 1000)
        self._marca_y = None

    def quitar(self):
        self.botones = []
        self.apagadas = set()

    def manejar_evento(self, evento):
        """Devuelve el número de la opción elegida (desde 0) o None."""
        if not self.visible:
            return None
        antes = self.seleccion
        elegida = self._leer_evento(evento)
        if elegida is not None:
            audio.tocar("elegir")
        elif self.seleccion != antes:
            audio.tocar("clic")
        return elegida

    def _leer_evento(self, evento):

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

    # --- Dibujo ---------------------------------------------------------------

    def _avance(self, indice):
        """De 0 a 1: qué tanto ha entrado ya el botón."""
        segundos = (pygame.time.get_ticks() - self._inicio) / 1000
        return efectos.suavizar((segundos - indice * RETRASO) / ENTRADA)

    def dibujar(self, superficie):
        if self.estilo == "texto":
            self._dibujar_texto(superficie)
        else:
            self._dibujar_paneles(superficie)

    def _dibujar_paneles(self, superficie):
        for indice, (rect, lineas) in enumerate(self.botones):
            avance = self._avance(indice)
            if avance <= 0:
                continue
            apagado = indice in self.apagadas
            elegido = indice == self.seleccion and not apagado
            # El botón se arma aparte para que el borde y el texto aparezcan juntos.
            boton = pygame.Surface(rect.size, pygame.SRCALPHA)
            caja = boton.get_rect()
            if elegido:
                efectos.panel(boton, caja, (30, 48, 58), 240, config.COLOR_ACENTO, 2)
                pygame.draw.rect(boton, config.COLOR_ACENTO, (8, 10, 4, caja.h - 20))
            else:
                borde = config.COLOR_LINEA if apagado else (88, 106, 116)
                efectos.panel(boton, caja, None, 215, borde, 1)
            color = (88, 102, 110) if apagado else config.COLOR_TEXTO

            y = 12
            for linea in lineas:
                boton.blit(self.fuente.render(linea, True, color), (MARGEN + 4, y))
                y += ALTO_RENGLON

            # Entra desde la izquierda mientras se hace visible.
            boton.set_alpha(round(255 * avance))
            superficie.blit(boton, rect.move(round(-30 * (1 - avance)), 0))

    def _dibujar_texto(self, superficie):
        if not self.botones:
            return
        destino = self.botones[self.seleccion][0].centery
        # Los adornos se deslizan hacia la opción elegida.
        if self._marca_y is None:
            self._marca_y = destino
        self._marca_y += (destino - self._marca_y) * 0.25

        for indice, (rect, lineas) in enumerate(self.botones):
            avance = self._avance(indice)
            if avance <= 0:
                continue
            apagado = indice in self.apagadas
            elegido = indice == self.seleccion and not apagado
            if apagado:
                color = (70, 84, 92)
            else:
                color = config.COLOR_TEXTO if elegido else config.COLOR_TEXTO_SUAVE
            letras = efectos.texto_espaciado(lineas[0].upper(), self.fuente_texto, color, 4)
            letras.set_alpha(round(255 * avance))
            lugar = letras.get_rect(center=(rect.centerx, rect.centery + round(12 * (1 - avance))))
            if elegido:
                superficie.blit(efectos.halo(letras, config.COLOR_ACENTO, 5, round(130 * avance)), lugar)
            superficie.blit(letras, lugar)
            if elegido:
                self._dibujar_adornos(superficie, lugar, avance)

    def _dibujar_adornos(self, superficie, letras, avance):
        y = round(self._marca_y)
        largo = round(46 * avance)
        for lado in (-1, 1):
            x = letras.left - 22 if lado < 0 else letras.right + 22
            pygame.draw.line(superficie, config.COLOR_ACENTO, (x, y), (x + lado * largo, y), 2)
            pygame.draw.polygon(
                superficie,
                config.COLOR_ACENTO,
                [(x, y - 6), (x - lado * 7, y), (x, y + 6), (x + lado * 7, y)],
            )
