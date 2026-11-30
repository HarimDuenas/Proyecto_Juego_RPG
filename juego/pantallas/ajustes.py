"""La pantalla de Ajustes: pantalla completa y el volumen de la música, el ambiente y los sonidos.

Se abre desde el menú principal y desde la pausa. Se maneja con las flechas
(arriba y abajo para moverse, izquierda y derecha para cambiar el valor), con
Enter o con el ratón. Cada cambio se oye al momento y se guarda en
guardado/ajustes.json.
"""

import pygame

from juego import audio, config, recursos
from juego.ui import efectos
from juego.ui.opciones import TECLAS_ACEPTAR, TECLAS_ARRIBA, TECLAS_ABAJO

PANTALLA_COMPLETA, MUSICA, AMBIENTE, EFECTOS, VOLVER = range(5)
VOLUMENES = {MUSICA: ("Música", "musica"), AMBIENTE: ("Ambiente", "ambiente"), EFECTOS: ("Sonidos", "efectos")}

TECLAS_IZQUIERDA = (pygame.K_LEFT, pygame.K_a)
TECLAS_DERECHA = (pygame.K_RIGHT, pygame.K_d)

PRIMERA_FILA = 270
ALTO_FILA = 62
X_NOMBRE = 290
X_BARRA = 690
SEGMENTOS = 10
ANCHO_SEGMENTO = 24


class PantallaAjustes:
    def __init__(self, app, desde_la_pausa=False):
        self.app = app
        self.desde_la_pausa = desde_la_pausa
        self.seleccion = PANTALLA_COMPLETA
        self.fuente = recursos.fuente_titulo(26)
        self.fuente_chica = recursos.fuente_titulo(14)
        if not desde_la_pausa:
            # La ciudad de la portada, desenfocada y oscura.
            self.fondo = efectos.desenfocar(recursos.imagen("cinematica", "intro_01", (config.ANCHO, config.ALTO)))
            velo = pygame.Surface((config.ANCHO, config.ALTO), pygame.SRCALPHA)
            velo.fill((*config.COLOR_FONDO, 200))
            self.fondo.blit(velo, (0, 0))
            self.fondo.blit(efectos.vineta(fuerza=160), (0, 0))

    # --- Teclado y ratón -------------------------------------------------

    def _fila(self, posicion):
        """La fila que está bajo el ratón, o None."""
        x, y = posicion
        if not X_NOMBRE - 60 <= x <= config.ANCHO - X_NOMBRE + 60:
            return None
        fila = (y - PRIMERA_FILA + ALTO_FILA // 2) // ALTO_FILA
        return fila if 0 <= fila <= VOLVER else None

    def manejar_evento(self, evento):
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                self._volver()
            elif evento.key in TECLAS_ARRIBA:
                self._mover(-1)
            elif evento.key in TECLAS_ABAJO:
                self._mover(1)
            elif evento.key in TECLAS_IZQUIERDA:
                self._cambiar(-1)
            elif evento.key in TECLAS_DERECHA:
                self._cambiar(1)
            elif evento.key in TECLAS_ACEPTAR:
                self._aceptar()
        elif evento.type == pygame.MOUSEMOTION:
            fila = self._fila(evento.pos)
            if fila is not None and fila != self.seleccion:
                self.seleccion = fila
                audio.tocar("clic")
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            fila = self._fila(evento.pos)
            if fila in VOLUMENES:
                # Un clic sobre la barra pone el volumen en ese punto.
                parte = (evento.pos[0] - X_BARRA) / (SEGMENTOS * ANCHO_SEGMENTO)
                self._poner(fila, round(max(0.0, min(1.0, parte)) * SEGMENTOS) / SEGMENTOS)
            elif fila is not None:
                self.seleccion = fila
                self._aceptar()

    def _mover(self, paso):
        self.seleccion = (self.seleccion + paso) % (VOLVER + 1)
        audio.tocar("clic")

    def _cambiar(self, paso):
        if self.seleccion in VOLUMENES:
            tipo = VOLUMENES[self.seleccion][1]
            self._poner(self.seleccion, audio.volumenes[tipo] + paso / SEGMENTOS)
        elif self.seleccion == PANTALLA_COMPLETA:
            self.app.cambiar_pantalla_completa()
            audio.tocar("elegir")

    def _poner(self, fila, valor):
        self.app.cambiar_volumen(VOLUMENES[fila][1], valor)
        # Con los sonidos de la interfaz se toca uno, para oír cómo quedó.
        audio.tocar("elegir" if fila == EFECTOS else "clic")

    def _aceptar(self):
        if self.seleccion == PANTALLA_COMPLETA:
            self.app.cambiar_pantalla_completa()
            audio.tocar("elegir")
        elif self.seleccion == VOLVER:
            audio.tocar("elegir")
            self._volver()

    def _volver(self):
        if self.desde_la_pausa:
            self.app.pausar()
        else:
            self.app.mostrar_menu()

    def actualizar(self, dt):
        pass

    # --- Dibujo --------------------------------------------------------------

    def dibujar(self, superficie):
        if self.desde_la_pausa:
            if self.app.partida:
                self.app.partida.dibujar(superficie)
            velo = pygame.Surface((config.ANCHO, config.ALTO), pygame.SRCALPHA)
            velo.fill((*config.COLOR_FONDO, 225))
            superficie.blit(velo, (0, 0))
        else:
            superficie.blit(self.fondo, (0, 0))

        efectos.encabezado(superficie, "Ajustes", 140)
        for fila in range(VOLVER + 1):
            self._dibujar_fila(superficie, fila, PRIMERA_FILA + fila * ALTO_FILA)

        ayuda = efectos.texto_espaciado(
            "FLECHAS PARA MOVERTE Y CAMBIAR   ·   ESC PARA VOLVER", self.fuente_chica, config.COLOR_TEXTO_SUAVE, 3
        )
        superficie.blit(ayuda, ayuda.get_rect(center=(config.ANCHO // 2, config.ALTO - 30)))

    def _dibujar_fila(self, superficie, fila, y):
        elegida = fila == self.seleccion
        color = config.COLOR_TEXTO if elegida else config.COLOR_TEXTO_SUAVE

        if fila == VOLVER:
            nombre = efectos.texto_espaciado("VOLVER", self.fuente, color, 4)
            lugar = nombre.get_rect(center=(config.ANCHO // 2, y + 20))
        else:
            texto = "PANTALLA COMPLETA" if fila == PANTALLA_COMPLETA else VOLUMENES[fila][0].upper()
            nombre = efectos.texto_espaciado(texto, self.fuente, color, 4)
            lugar = nombre.get_rect(midleft=(X_NOMBRE, y))
        if elegida:
            superficie.blit(efectos.halo(nombre, config.COLOR_ACENTO, 5, 110), lugar)
            self._rombo(superficie, lugar.left - 24, lugar.centery)
        superficie.blit(nombre, lugar)

        if fila == PANTALLA_COMPLETA:
            valor = "SÍ" if self.app.pantalla_completa else "NO"
            texto = efectos.texto_espaciado(valor, self.fuente, config.COLOR_ACENTO, 4)
            superficie.blit(texto, texto.get_rect(midleft=(X_BARRA, y)))
        elif fila in VOLUMENES:
            self._dibujar_barra(superficie, audio.volumenes[VOLUMENES[fila][1]], y, elegida)

    def _dibujar_barra(self, superficie, valor, y, elegida):
        llenos = round(valor * SEGMENTOS)
        for s in range(SEGMENTOS):
            color = config.COLOR_ACENTO if s < llenos else config.COLOR_LINEA
            pygame.draw.rect(superficie, color, (X_BARRA + s * ANCHO_SEGMENTO, y - 9, ANCHO_SEGMENTO - 6, 18))
        porcentaje = self.fuente_chica.render(f"{round(valor * 100)} %", True, config.COLOR_TEXTO_SUAVE)
        superficie.blit(porcentaje, porcentaje.get_rect(midleft=(X_BARRA + SEGMENTOS * ANCHO_SEGMENTO + 16, y)))
        if elegida:
            # Flechas a los lados para que se note que se cambia con izquierda y derecha.
            for x, lado in ((X_BARRA - 18, -1), (X_BARRA + SEGMENTOS * ANCHO_SEGMENTO + 70, 1)):
                pygame.draw.polygon(
                    superficie, config.COLOR_ACENTO, [(x + lado * 8, y), (x - lado * 4, y - 7), (x - lado * 4, y + 7)]
                )

    def _rombo(self, superficie, x, y):
        pygame.draw.polygon(superficie, config.COLOR_ACENTO, [(x, y - 7), (x + 7, y), (x, y + 7), (x - 7, y)])
