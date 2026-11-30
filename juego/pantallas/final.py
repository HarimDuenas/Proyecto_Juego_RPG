"""La pantalla del final: la imagen, el nombre y el texto de cierre.

Sale al llegar a una escena con 'final' (ver docs/04-pantallas.md). La pantalla
de juego avisa antes a la aplicación para que, si es la primera vez, la ficha
del logro del final salga encima. Se cierra con Enter, Esc o un clic, y
regresa al menú.

No calcula nada: el nombre sale del logro que tiene ese 'final' en
historia/logros.json y el texto es el de la escena final. Si todavía no hay
imagen, recursos.imagen() devuelve un recuadro gris y el juego no se cae.
"""

import math

import pygame

from juego import config, recursos
from juego.ui import efectos
from juego.pantallas.logros import IMAGENES_DE_FINAL
from juego.ui.opciones import TECLAS_ACEPTAR
from juego.ui.texto import partir_en_lineas

ALTO_BANDA = 300       # la franja de abajo, donde va el nombre y el texto
MARGEN = 72            # a los lados de la franja
COLOR_VELO = (8, 15, 20)
COLOR_FINAL = config.AMBAR   # el mismo de los finales en la pantalla de Logros
TAMANO_IMAGEN = (1344, 756)  # un poco más grande que la ventana, para que flote


class PantallaFinal:
    def __init__(self, app, estado):
        """estado es la partida; se usa la escena final en la que se quedó."""
        self.app = app
        escena = estado.escena_actual
        self.final = escena.final
        self.texto = escena.texto
        self.nombre_imagen = IMAGENES_DE_FINAL.get(self.final, "final_bloqueado")
        self.nombre = _nombre_del_final(app, self.final)

        self.fuente_chica = recursos.fuente_titulo(14)
        self.tiempo = 0.0
        self._banda = self._armar_banda()

    # --- Lo que se dibuja una sola vez ------------------------------------

    def _armar_banda(self):
        """La franja oscura de abajo, con el nombre y el texto ya puestos."""
        banda = pygame.Surface((config.ANCHO, ALTO_BANDA), pygame.SRCALPHA)
        # Un degradado: arriba se ve la imagen y abajo el texto se lee bien.
        for renglon in range(ALTO_BANDA):
            cuanto = (renglon / (ALTO_BANDA - 1)) ** 0.7
            color = (*COLOR_VELO, round(240 * cuanto))
            pygame.draw.line(banda, color, (0, renglon), (config.ANCHO, renglon))

        nombre = recursos.fuente_titulo(60).render(self.nombre, True, COLOR_FINAL)
        banda.blit(nombre, (MARGEN, 42))

        linea_y = 42 + nombre.get_height() + 8
        pygame.draw.line(
            banda, COLOR_FINAL, (MARGEN, linea_y), (MARGEN + 130, linea_y), 3
        )

        fuente_texto = recursos.fuente(24)
        y = linea_y + 16
        for renglon in partir_en_lineas(self.texto, fuente_texto, config.ANCHO - 2 * MARGEN):
            banda.blit(fuente_texto.render(renglon, True, config.COLOR_TEXTO), (MARGEN, y))
            y += 32
        return banda

    # --- Teclado y ratón --------------------------------------------------

    def manejar_evento(self, evento):
        if evento.type == pygame.KEYDOWN and (
            evento.key == pygame.K_ESCAPE or evento.key in TECLAS_ACEPTAR
        ):
            self.app.mostrar_menu()
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            self.app.mostrar_menu()

    def actualizar(self, dt):
        self.tiempo += dt

    def dibujar(self, superficie):
        superficie.fill(config.COLOR_FONDO)
        # La imagen flota despacio y el texto aparece después, con un fundido.
        imagen = recursos.imagen("finales", self.nombre_imagen, TAMANO_IMAGEN)
        superficie.blit(imagen, (-32 + 24 * math.sin(self.tiempo * 0.1), -36))

        velo = pygame.Surface((config.ANCHO, config.ALTO), pygame.SRCALPHA)
        velo.fill((*COLOR_VELO, 70))
        superficie.blit(velo, (0, 0))

        self._banda.set_alpha(round(255 * efectos.suavizar((self.tiempo - 0.4) / 1.0)))
        superficie.blit(self._banda, (0, config.ALTO - ALTO_BANDA))

        ayuda = efectos.texto_espaciado("ENTER O CLIC PARA VOLVER AL MENÚ", self.fuente_chica, config.COLOR_TEXTO_SUAVE, 3)
        superficie.blit(ayuda, ayuda.get_rect(topright=(config.ANCHO - 24, 20)))


def _nombre_del_final(app, final):
    """El nombre que se ve. Sale del logro de ese final; si no hay, del id."""
    for logro in app.logros:
        if logro.final == final:
            return logro.nombre
    return final.replace("_", " ").capitalize()
