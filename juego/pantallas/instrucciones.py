"""La pantalla de Instrucciones: qué significa cada barra de arriba y cómo se juega.

Se abre desde el menú principal y desde la pausa, y regresa a donde se abrió
con Esc, Enter o un clic.
"""

import pygame

from juego import config, recursos
from juego.ui import efectos
from juego.ui.barra_estadisticas import ETIQUETAS
from juego.ui.opciones import TECLAS_ACEPTAR
from juego.ui.texto import partir_en_lineas

INTRO = (
    "Cada decisión mueve las cinco barras de arriba. Van de 0 a 100 y entre todas "
    "deciden a cuál de los 12 finales llegas."
)
DESCRIPCIONES = {
    "humanidad": "Qué tanto L se ve a sí mismo y a los demás replicantes como personas.",
    "lealtad": "Qué tanto obedece a Joshi y a la policía. Va en contra de la humanidad: "
               "lo que sube una suele bajar la otra.",
    "desviacion": "Qué tan lejos está L de su línea base. Si sube demasiado, la policía lo nota.",
    "pistas": "Cuánto ha averiguado L sobre el caso.",
    "rastro": "Cuánto sabe Wallace de lo que L va encontrando. Mientras más bajo, más "
              "opciones tendrá L al final.",
}
MARCAS = "Algunas decisiones también dejan una marca que no se ve y que se recuerda capítulos después."
CONTROLES = (
    "1 a 4, o las flechas y Enter, para elegir. Enter, Espacio o clic para seguir leyendo. "
    "Esc para la pausa y guardar. F11 para pantalla completa. "
    "La partida se guarda sola al empezar cada capítulo."
)

X_NOMBRE = 170
X_TEXTO = 400
ANCHO_TEXTO = 720
ALTO_RENGLON = 24


class PantallaInstrucciones:
    def __init__(self, app, desde_la_pausa=False):
        self.app = app
        self.desde_la_pausa = desde_la_pausa
        self.fuente = recursos.fuente(19)
        self.fuente_nombre = recursos.fuente_titulo(20)
        self.fuente_chica = recursos.fuente_titulo(14)
        if not desde_la_pausa:
            # La ciudad de la portada, desenfocada y oscura, como en Ajustes.
            self.fondo = efectos.desenfocar(recursos.imagen("cinematica", "intro_01", (config.ANCHO, config.ALTO)))
            velo = pygame.Surface((config.ANCHO, config.ALTO), pygame.SRCALPHA)
            velo.fill((*config.COLOR_FONDO, 200))
            self.fondo.blit(velo, (0, 0))
            self.fondo.blit(efectos.vineta(fuerza=160), (0, 0))

        # Cada fila: el nombre con su color y la explicación a la derecha.
        self.filas = [(ETIQUETAS[nombre], config.COLORES_ESTADISTICAS[nombre], texto)
                      for nombre, texto in DESCRIPCIONES.items()]
        self.filas.append(("Controles", config.COLOR_ACENTO, CONTROLES))

    def manejar_evento(self, evento):
        if evento.type == pygame.KEYDOWN and (evento.key == pygame.K_ESCAPE or evento.key in TECLAS_ACEPTAR):
            self._volver()
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            self._volver()

    def _volver(self):
        if self.desde_la_pausa:
            self.app.pausar()
        else:
            self.app.mostrar_menu()

    def actualizar(self, dt):
        pass

    def dibujar(self, superficie):
        if self.desde_la_pausa:
            if self.app.partida:
                self.app.partida.dibujar(superficie)
            velo = pygame.Surface((config.ANCHO, config.ALTO), pygame.SRCALPHA)
            velo.fill((*config.COLOR_FONDO, 250))
            superficie.blit(velo, (0, 0))
        else:
            superficie.blit(self.fondo, (0, 0))

        efectos.encabezado(superficie, "Instrucciones", 70)
        y = self._parrafo(superficie, INTRO, config.ANCHO // 2, 140, config.COLOR_TEXTO, centrado=True)

        y += 22
        for nombre, color, texto in self.filas:
            letras = efectos.texto_espaciado(nombre.upper(), self.fuente_nombre, color, 3)
            superficie.blit(letras, letras.get_rect(midleft=(X_NOMBRE, y + ALTO_RENGLON // 2 + 3)))
            y = self._parrafo(superficie, texto, X_TEXTO, y, config.COLOR_TEXTO) + 16
            if nombre == ETIQUETAS["rastro"]:
                y = self._parrafo(superficie, MARCAS, X_TEXTO, y, config.COLOR_TEXTO_SUAVE) + 22

        ayuda = efectos.texto_espaciado("ESC, ENTER O CLIC PARA VOLVER", self.fuente_chica, config.COLOR_TEXTO_SUAVE, 3)
        superficie.blit(ayuda, ayuda.get_rect(center=(config.ANCHO // 2, config.ALTO - 30)))

    def _parrafo(self, superficie, texto, x, y, color, centrado=False):
        """Dibuja el texto partido en renglones y devuelve dónde terminó."""
        for linea in partir_en_lineas(texto, self.fuente, ANCHO_TEXTO):
            renglon = self.fuente.render(linea, True, color)
            lugar = renglon.get_rect(midtop=(x, y)) if centrado else renglon.get_rect(topleft=(x, y))
            superficie.blit(renglon, lugar)
            y += ALTO_RENGLON
        return y
