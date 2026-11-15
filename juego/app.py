"""La ventana y el bucle principal del juego."""

import pygame

from juego import config


class Aplicacion:
    """Abre la ventana y repite el ciclo: leer eventos, actualizar y dibujar."""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption(config.TITULO)
        self.ventana = pygame.display.set_mode((config.ANCHO, config.ALTO))
        self.reloj = pygame.time.Clock()
        self.corriendo = True
        self.fuente_titulo = pygame.font.Font(None, 64)
        self.fuente_texto = pygame.font.Font(None, 28)

    def ejecutar(self, max_cuadros=None):
        """Corre el juego hasta que se cierra la ventana.

        max_cuadros sirve para las pruebas: corta el bucle después de dibujar
        esa cantidad de cuadros. En el juego normal se deja en None.
        """
        cuadros = 0
        while self.corriendo:
            # Segundos desde el cuadro anterior. Las animaciones se multiplican
            # por dt para que vayan igual de rápido en cualquier computadora.
            dt = self.reloj.tick(config.FPS) / 1000
            self._manejar_eventos()
            self._actualizar(dt)
            self._dibujar()
            pygame.display.flip()

            cuadros += 1
            if max_cuadros is not None and cuadros >= max_cuadros:
                self.corriendo = False
        pygame.quit()

    def _manejar_eventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.corriendo = False
            elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                self.corriendo = False

    def _actualizar(self, dt):
        # Todavía no hay nada que se mueva. Aquí se actualizará la pantalla activa.
        pass

    def _dibujar(self):
        self.ventana.fill(config.COLOR_FONDO)
        centro_x = config.ANCHO // 2

        titulo = self.fuente_titulo.render(config.TITULO, True, config.COLOR_ACENTO)
        self.ventana.blit(titulo, titulo.get_rect(center=(centro_x, config.ALTO // 2 - 30)))

        aviso = self.fuente_texto.render("Esc para salir", True, config.COLOR_TEXTO_SUAVE)
        self.ventana.blit(aviso, aviso.get_rect(center=(centro_x, config.ALTO // 2 + 30)))
