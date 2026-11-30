"""La pausa. Se abre con Esc durante la partida y se dibuja encima del juego.

Tiene el estilo de la portada, más sencillo: el título con su línea y las
opciones en letras, sin cajas.
"""

import pygame

from juego import config, recursos
from juego.ui import efectos
from juego.ui.boton_ayuda import BotonAyuda
from juego.ui.opciones import ListaOpciones

CONTINUAR, GUARDAR, AJUSTES, SALIR_AL_MENU = range(4)


class PantallaPausa:
    def __init__(self, app):
        self.app = app
        self.fuente_chica = recursos.fuente_titulo(15)
        self.opciones = ListaOpciones((0, 250, config.ANCHO, 280), ancho=460, numerar=False, estilo="texto")
        self.opciones.poner(["Continuar", "Guardar", "Ajustes", "Salir al menú"])
        self.mensaje = ""
        self.boton_ayuda = BotonAyuda()

    def manejar_evento(self, evento):
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
            self.app.continuar()
            return
        if self.boton_ayuda.manejar_evento(evento):
            self.app.mostrar_instrucciones(True)   # True: al volver, regresa a la pausa
            return
        elegida = self.opciones.manejar_evento(evento)
        if elegida == CONTINUAR:
            self.app.continuar()
        elif elegida == GUARDAR:
            self.app.guardar_partida()
            self.mensaje = f"Partida guardada en la ranura {self.app.ranura}."
        elif elegida == AJUSTES:
            self.app.mostrar_ajustes(True)   # True: al volver, regresa a la pausa
        elif elegida == SALIR_AL_MENU:
            self.app.mostrar_menu()

    def actualizar(self, dt):
        self.boton_ayuda.actualizar(dt)

    def dibujar(self, superficie):
        # Debajo se ve la partida, oscurecida.
        if self.app.partida:
            self.app.partida.dibujar(superficie)
        velo = pygame.Surface((config.ANCHO, config.ALTO), pygame.SRCALPHA)
        velo.fill((*config.COLOR_FONDO, 225))
        superficie.blit(velo, (0, 0))

        efectos.encabezado(superficie, "Pausa", 150)
        self.opciones.dibujar(superficie)
        self.boton_ayuda.dibujar(superficie)

        pie = (self.mensaje or "Lo que no se guarde se pierde al salir al menú.").upper()
        texto = efectos.texto_espaciado(pie, self.fuente_chica, config.COLOR_TEXTO_SUAVE, 2)
        superficie.blit(texto, texto.get_rect(center=(config.ANCHO // 2, config.ALTO - 60)))
