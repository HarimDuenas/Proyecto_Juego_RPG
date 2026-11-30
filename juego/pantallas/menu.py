"""El menú principal: Jugar, Cargar partida, Logros, Ajustes y Salir.

Es la portada del juego: la ciudad de la cinemática con lluvia, partículas de
neón y el título con glitch. Al abrirse, todo aparece desde negro.
"""

import math

import pygame

from juego import config, guardado, recursos
from juego.ui import efectos
from juego.ui.boton_ayuda import BotonAyuda
from juego.ui.opciones import ListaOpciones

JUGAR, CARGAR, LOGROS, AJUSTES, SALIR = range(5)
TEXTOS = ["Jugar", "Cargar partida", "Logros", "Ajustes", "Salir"]

# Segundos en que aparece cada parte al abrir el menú.
APARECE_FONDO = (0.0, 1.0)
APARECE_TITULO = (0.5, 1.4)
APARECE_MENU = 1.1


class PantallaMenu:
    def __init__(self, app, entrada=True):
        """Con entrada=False no se repite la aparición desde negro (al volver de otra pantalla)."""
        self.app = app
        self.fuente_chica = recursos.fuente_titulo(14)
        self.opciones = ListaOpciones((0, 392, config.ANCHO, 270), ancho=420, numerar=False, estilo="texto")

        apagadas = set()
        if not guardado.hay_partidas():
            apagadas.add(CARGAR)
        self.opciones.poner(TEXTOS, apagadas, retraso=APARECE_MENU if entrada else 0)

        self.tiempo = 0.0 if entrada else APARECE_TITULO[1]
        self.lluvia = efectos.Lluvia()
        self.particulas = efectos.Particulas()
        self.titulo = efectos.Titulo()
        self.boton_ayuda = BotonAyuda()
        self._armar_fondo()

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

    def manejar_evento(self, evento):
        if self.boton_ayuda.manejar_evento(evento):
            self.app.mostrar_instrucciones()
            return
        elegida = self.opciones.manejar_evento(evento)
        if elegida == JUGAR:
            self.app.mostrar_ranuras()
        elif elegida == CARGAR:
            self.app.mostrar_cargar()
        elif elegida == LOGROS:
            self.app.mostrar_logros()
        elif elegida == AJUSTES:
            self.app.mostrar_ajustes()
        elif elegida == SALIR:
            self.app.salir()

    def actualizar(self, dt):
        self.tiempo += dt
        self.lluvia.actualizar(dt)
        self.particulas.actualizar(dt)
        self.titulo.actualizar(dt)
        self.boton_ayuda.actualizar(dt)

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

        self.titulo.dibujar(superficie, self._aparicion(APARECE_TITULO))
        self.opciones.dibujar(superficie)
        self.boton_ayuda.dibujar(superficie, self._aparicion(APARECE_TITULO))

        ayuda = efectos.texto_espaciado(
            "FLECHAS Y ENTER, O EL RATÓN   ·   F11 PANTALLA COMPLETA",
            self.fuente_chica, config.COLOR_TEXTO_SUAVE, 2,
        )
        superficie.blit(ayuda, ayuda.get_rect(center=(config.ANCHO // 2, config.ALTO - 30)))
