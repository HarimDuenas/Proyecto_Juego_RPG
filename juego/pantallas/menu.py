"""El menú principal: Jugar, Cargar partida, Logros y Salir."""

from juego import config, guardado, recursos
from juego.ui.opciones import ListaOpciones

JUGAR, CARGAR, LOGROS, SALIR = range(4)
TEXTOS = ["Jugar", "Cargar partida", "Logros", "Salir"]


class PantallaMenu:
    def __init__(self, app):
        self.app = app
        self.fuente_titulo = recursos.fuente(54, negrita=True)
        self.fuente_chica = recursos.fuente(18)
        self.opciones = ListaOpciones((0, 260, config.ANCHO, 380), ancho=420, numerar=False)

        apagadas = set()
        if not guardado.hay_partidas():
            apagadas.add(CARGAR)
        self.opciones.poner(TEXTOS, apagadas)

    def manejar_evento(self, evento):
        elegida = self.opciones.manejar_evento(evento)
        if elegida == JUGAR:
            self.app.mostrar_ranuras()
        elif elegida == CARGAR:
            self.app.mostrar_cargar()
        elif elegida == LOGROS:
            self.app.mostrar_logros()
        elif elegida == SALIR:
            self.app.salir()

    def actualizar(self, dt):
        pass

    def dibujar(self, superficie):
        superficie.fill(config.COLOR_FONDO)
        titulo = self.fuente_titulo.render(config.TITULO, True, config.COLOR_ACENTO)
        superficie.blit(titulo, titulo.get_rect(center=(config.ANCHO // 2, 170)))
        self.opciones.dibujar(superficie)

        ayuda = self.fuente_chica.render(
            "Flechas y Enter, o el ratón  ·  F11 pantalla completa", True, config.COLOR_TEXTO_SUAVE
        )
        superficie.blit(ayuda, ayuda.get_rect(center=(config.ANCHO // 2, config.ALTO - 36)))
