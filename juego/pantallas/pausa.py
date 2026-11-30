"""La pausa. Se abre con Esc durante la partida y se dibuja encima del juego."""

import pygame

from juego import config, recursos
from juego.ui import efectos
from juego.ui.opciones import ListaOpciones

CONTINUAR, GUARDAR, PANTALLA_COMPLETA, SALIR_AL_MENU = range(4)


class PantallaPausa:
    def __init__(self, app):
        self.app = app
        self.fuente_titulo = recursos.fuente_titulo(44)
        self.fuente_chica = recursos.fuente(20)
        self.opciones = ListaOpciones((0, 220, config.ANCHO, 380), ancho=460, numerar=False)
        self.mensaje = ""
        self._poner_opciones()

    def _poner_opciones(self, seleccion=CONTINUAR):
        modo = "sí" if self.app.pantalla_completa else "no"
        self.opciones.poner(
            ["Continuar", "Guardar", f"Pantalla completa: {modo}", "Salir al menú"]
        )
        self.opciones.seleccion = seleccion

    def manejar_evento(self, evento):
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
            self.app.continuar()
            return
        elegida = self.opciones.manejar_evento(evento)
        if elegida == CONTINUAR:
            self.app.continuar()
        elif elegida == GUARDAR:
            self.app.guardar_partida()
            self.mensaje = f"Partida guardada en la ranura {self.app.ranura}."
        elif elegida == PANTALLA_COMPLETA:
            self.app.cambiar_pantalla_completa()
            self._poner_opciones(seleccion=PANTALLA_COMPLETA)
        elif elegida == SALIR_AL_MENU:
            self.app.mostrar_menu()

    def actualizar(self, dt):
        pass

    def dibujar(self, superficie):
        # Debajo se ve la partida, oscurecida.
        if self.app.partida:
            self.app.partida.dibujar(superficie)
        velo = pygame.Surface((config.ANCHO, config.ALTO), pygame.SRCALPHA)
        velo.fill((*config.COLOR_FONDO, 225))
        superficie.blit(velo, (0, 0))

        titulo = efectos.texto_espaciado("PAUSA", self.fuente_titulo, config.COLOR_TEXTO, 14)
        superficie.blit(titulo, titulo.get_rect(center=(config.ANCHO // 2, 150)))
        self.opciones.dibujar(superficie)

        pie = self.mensaje or "Lo que no se guarde se pierde al salir al menú."
        texto = self.fuente_chica.render(pie, True, config.COLOR_TEXTO_SUAVE)
        superficie.blit(texto, texto.get_rect(center=(config.ANCHO // 2, config.ALTO - 60)))
