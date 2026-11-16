"""La ventana y el bucle principal del juego."""

import pygame

from juego import config, recursos
from juego.historia import ErrorDeHistoria, cargar_historia
from juego.pantallas.juego import PantallaJuego
from juego.ui.texto import partir_en_lineas


class Aplicacion:
    """Abre la ventana y repite el ciclo: leer eventos, actualizar y dibujar.

    Lo que se ve lo pone la pantalla activa. Por ahora solo existe la de juego;
    el menú y las demás llegan en la fase 2 (ver docs/04-pantallas.md).
    """

    def __init__(self):
        pygame.init()
        pygame.display.set_caption(config.TITULO)
        self.pantalla_completa = False
        self.ventana = self._abrir_ventana()
        self.reloj = pygame.time.Clock()
        self.corriendo = True

        # Si la historia tiene un error, en vez de cerrarse el juego lo muestra
        # en la ventana para que se pueda corregir.
        self.pantalla = None
        self.aviso = None
        try:
            self.pantalla = PantallaJuego(cargar_historia())
        except ErrorDeHistoria as error:
            self.aviso = str(error)

    def _abrir_ventana(self):
        """Abre la ventana en el modo que toca: ventana o pantalla completa.

        El juego siempre se dibuja a 1280 x 720. Con SCALED, Pygame estira esa
        imagen hasta llenar el monitor sin deformarla (si el monitor no es
        16:9 deja franjas negras) y convierte solo la posición del ratón. Por
        eso ninguna pantalla necesita saber en qué modo está.
        """
        banderas = pygame.SCALED
        if self.pantalla_completa:
            banderas |= pygame.FULLSCREEN
        return pygame.display.set_mode((config.ANCHO, config.ALTO), banderas)

    def cambiar_pantalla_completa(self):
        """Pasa de ventana a pantalla completa, o de regreso."""
        self.pantalla_completa = not self.pantalla_completa
        self.ventana = self._abrir_ventana()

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
            elif self._pide_pantalla_completa(evento):
                self.cambiar_pantalla_completa()
            elif self.pantalla:
                self.pantalla.manejar_evento(evento)

    def _pide_pantalla_completa(self, evento):
        """F11 o Alt + Enter, que es lo que usan casi todos los juegos."""
        if evento.type != pygame.KEYDOWN:
            return False
        if evento.key == pygame.K_F11:
            return True
        alt = getattr(evento, "mod", 0) & pygame.KMOD_ALT
        return bool(alt) and evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER)

    def _actualizar(self, dt):
        if self.pantalla:
            self.pantalla.actualizar(dt)

    def _dibujar(self):
        if self.pantalla:
            self.pantalla.dibujar(self.ventana)
        else:
            self._dibujar_aviso()

    def _dibujar_aviso(self):
        """Lo que se ve cuando no se pudo cargar la historia."""
        self.ventana.fill(config.COLOR_FONDO)
        centro_x = config.ANCHO // 2

        titulo = recursos.fuente(44, negrita=True).render(config.TITULO, True, config.COLOR_ACENTO)
        self.ventana.blit(titulo, titulo.get_rect(center=(centro_x, 240)))

        fuente = recursos.fuente(22)
        renglones = partir_en_lineas(self.aviso, fuente, config.ANCHO - 200)
        renglones.append("Esc para salir")
        y = 330
        for renglon in renglones:
            texto = fuente.render(renglon, True, config.COLOR_TEXTO_SUAVE)
            self.ventana.blit(texto, texto.get_rect(center=(centro_x, y)))
            y += 34
