"""El menú principal: Jugar, Cargar partida, Logros y Salir.

Es la portada del juego: la ciudad de la cinemática con lluvia, partículas de
neón y el título con glitch. Al abrirse, todo aparece desde negro.
"""

import math

import pygame

from juego import config, guardado, recursos
from juego.ui import efectos
from juego.ui.opciones import ListaOpciones

JUGAR, CARGAR, LOGROS, SALIR = range(4)
TEXTOS = ["Jugar", "Cargar partida", "Logros", "Salir"]

# Segundos en que aparece cada parte al abrir el menú.
APARECE_FONDO = (0.0, 1.0)
APARECE_TITULO = (0.5, 1.4)
APARECE_MENU = 1.1


class PantallaMenu:
    def __init__(self, app):
        self.app = app
        self.fuente_chica = recursos.fuente_titulo(14)
        self.opciones = ListaOpciones((0, 400, config.ANCHO, 230), ancho=420, numerar=False, estilo="texto")

        apagadas = set()
        if not guardado.hay_partidas():
            apagadas.add(CARGAR)
        self.opciones.poner(TEXTOS, apagadas, retraso=APARECE_MENU)

        self.tiempo = 0.0
        self.lluvia = efectos.Lluvia()
        self.particulas = efectos.Particulas()
        self.glitch = efectos.Glitch()
        self._armar_fondo()
        self._armar_titulo()

    def _armar_fondo(self):
        # Un poco más grande que la pantalla, para que pueda moverse despacio.
        self.fondo = recursos.imagen("cinematica", "intro_01", (1408, 792)).copy()
        oscuro = pygame.Surface(self.fondo.get_size(), pygame.SRCALPHA)
        for y in range(self.fondo.get_height()):
            # Más oscuro en medio, donde van el título y el menú.
            alfa = int(120 + 90 * math.exp(-((y - 370) / 240) ** 2))
            pygame.draw.line(oscuro, (*config.COLOR_FONDO, alfa), (0, y), (self.fondo.get_width(), y))
        self.fondo.blit(oscuro, (0, 0))
        self.vineta = efectos.vineta()

    def _armar_titulo(self):
        centro = config.ANCHO // 2
        self.arriba = efectos.texto_espaciado(
            config.TITULO_ARRIBA.upper(), recursos.fuente_titulo(30), config.COLOR_TEXTO_SUAVE, 18
        )
        self.grande = efectos.texto_espaciado(
            config.TITULO_GRANDE, recursos.fuente_titulo(150), config.COLOR_TEXTO, 10
        )
        self.brillo = efectos.halo(self.grande, config.COLOR_ACENTO)
        self.sub = efectos.texto_espaciado(
            config.SUBTITULO.upper(), recursos.fuente_titulo(17), config.COLOR_ACENTO_2, 6
        )
        self.lugar_arriba = self.arriba.get_rect(center=(centro, 150))
        self.lugar_grande = self.grande.get_rect(center=(centro, 245))
        self.lugar_sub = self.sub.get_rect(center=(centro, 362))

    def manejar_evento(self, evento):
        antes = self.opciones.seleccion
        elegida = self.opciones.manejar_evento(evento)
        if self.opciones.seleccion != antes:
            self.glitch.disparar()
        if elegida == JUGAR:
            self.app.mostrar_ranuras()
        elif elegida == CARGAR:
            self.app.mostrar_cargar()
        elif elegida == LOGROS:
            self.app.mostrar_logros()
        elif elegida == SALIR:
            self.app.salir()

    def actualizar(self, dt):
        self.tiempo += dt
        self.lluvia.actualizar(dt)
        self.particulas.actualizar(dt)
        self.glitch.actualizar(dt)

    def _aparicion(self, desde_hasta):
        desde, hasta = desde_hasta
        return efectos.suavizar((self.tiempo - desde) / (hasta - desde))

    def dibujar(self, superficie):
        superficie.fill((0, 0, 0))
        # El fondo flota despacio, como una cámara que no se queda quieta.
        x = -64 + 40 * math.sin(self.tiempo * 0.08)
        y = -36 + 20 * math.sin(self.tiempo * 0.05)
        self.fondo.set_alpha(round(255 * self._aparicion(APARECE_FONDO)))
        superficie.blit(self.fondo, (x, y))
        self.lluvia.dibujar(superficie)
        self.particulas.dibujar(superficie)
        superficie.blit(self.vineta, (0, 0))

        self._dibujar_titulo(superficie, self._aparicion(APARECE_TITULO))
        self.opciones.dibujar(superficie)

        ayuda = efectos.texto_espaciado(
            "FLECHAS Y ENTER, O EL RATÓN   ·   F11 PANTALLA COMPLETA",
            self.fuente_chica, config.COLOR_TEXTO_SUAVE, 2,
        )
        superficie.blit(ayuda, ayuda.get_rect(center=(config.ANCHO // 2, config.ALTO - 30)))

    def _dibujar_titulo(self, superficie, avance):
        if avance <= 0:
            return
        alfa = round(255 * avance)
        for pieza in (self.arriba, self.grande, self.sub):
            pieza.set_alpha(alfa)
        # El brillo late despacio.
        self.brillo.set_alpha(round(alfa * (0.7 + 0.3 * math.sin(self.tiempo * 2))))

        superficie.blit(self.arriba, self.lugar_arriba)
        superficie.blit(self.brillo, self.lugar_grande)
        self.glitch.dibujar(superficie, self.grande, self.lugar_grande)
        superficie.blit(self.sub, self.lugar_sub)

        # Línea bajo el título que se desvanece hacia los lados, con un rombo al centro.
        centro, y = config.ANCHO // 2, 333
        for paso in range(0, 240, 2):
            fuerza = (1 - paso / 240) ** 1.4 * avance
            color = [round(c * fuerza + f * (1 - fuerza)) for c, f in zip(config.COLOR_ACENTO, config.COLOR_FONDO)]
            for lado in (-1, 1):
                superficie.fill(color, (centro + lado * (paso + 12), y, 2, 1))
        pygame.draw.polygon(
            superficie, config.COLOR_ACENTO,
            [(centro, y - 7), (centro + 7, y), (centro, y + 7), (centro - 7, y)],
        )
