"""El aviso que sale cuando se desbloquea un logro.

Es un panel oscuro con las esquinas cortadas, como el resto de la interfaz:
una insignia, el nombre del logro, su frase y cuántos lleva el jugador, todo
en morado neón. Mientras está en pantalla el juego se detiene. Se cierra con Enter,
con clic o solo.
"""

import pygame

from juego import audio, config, recursos
from juego.ui import efectos
from juego.ui.opciones import TECLAS_ACEPTAR
from juego.ui.texto import partir_en_lineas

DURACION = 4.0        # segundos que dura si el jugador no la cierra
ESPERA = 0.6          # segundos antes de poder cerrarla, para no cerrarla sin verla
ENTRADA = 0.35        # lo que tarda en aparecer

TAMANO = (620, 230)
MARGEN = 32
COLOR_AVISO = (190, 110, 255)   # morado neón


class FichaLogro:
    def __init__(self, logro, numero, total):
        """numero es cuántos logros lleva el jugador contando este; total, cuántos hay."""
        self.logro = logro
        self.tiempo = 0.0
        self.cerrada = False
        # Morado neón, como los anuncios de la ciudad.
        self.color = COLOR_AVISO
        self._tarjeta = self._armar_tarjeta(logro, numero, total)
        audio.tocar("logro")
        self._fuente_pie = recursos.fuente_titulo(14)

    # --- Lo que se dibuja una sola vez ------------------------------------

    def _armar_tarjeta(self, logro, numero, total):
        ancho, alto = TAMANO
        tarjeta = pygame.Surface(TAMANO, pygame.SRCALPHA)
        efectos.panel(tarjeta, (0, 0, ancho, alto), (20, 34, 42), 245, self.color, 2, corte=18)
        pygame.draw.rect(tarjeta, self.color, (0, 0, ancho - 18, 4))

        # Insignia: un rombo con otro dentro.
        cx, cy = MARGEN + 22, 62
        pygame.draw.polygon(tarjeta, self.color, [(cx, cy - 22), (cx + 22, cy), (cx, cy + 22), (cx - 22, cy)])
        pygame.draw.polygon(tarjeta, (20, 34, 42), [(cx, cy - 12), (cx + 12, cy), (cx, cy + 12), (cx - 12, cy)])
        pygame.draw.polygon(tarjeta, self.color, [(cx, cy - 6), (cx + 6, cy), (cx, cy + 6), (cx - 6, cy)])

        x = MARGEN + 62
        tipo = "FINAL DESBLOQUEADO" if logro.es_de_final else "LOGRO DESBLOQUEADO"
        etiqueta = efectos.texto_espaciado(tipo, recursos.fuente_titulo(14), self.color, 4)
        tarjeta.blit(etiqueta, (x, 30))
        nombre = recursos.fuente_titulo(36).render(logro.nombre, True, config.COLOR_TEXTO)
        tarjeta.blit(nombre, (x, 50))

        fuente = recursos.fuente(19)
        y = 112
        for renglon in partir_en_lineas(logro.descripcion, fuente, ancho - 2 * MARGEN)[:2]:
            tarjeta.blit(fuente.render(renglon, True, config.COLOR_TEXTO_SUAVE), (MARGEN, y))
            y += 26

        # Cuántos lleva, con una barrita de cuadritos como la de Logros.
        cuenta = recursos.fuente_titulo(15).render(f"{numero} / {total}", True, config.COLOR_TEXTO_SUAVE)
        tarjeta.blit(cuenta, (MARGEN, alto - 36))
        x0 = MARGEN + cuenta.get_width() + 14
        paso = min(14, (ancho - x0 - MARGEN) // max(1, total))
        for indice in range(total):
            color = self.color if indice < numero else config.COLOR_LINEA
            pygame.draw.rect(tarjeta, color, (x0 + indice * paso, alto - 31, paso - 4, 8))
        return tarjeta

    # --- Teclado, ratón y tiempo ------------------------------------------

    def manejar_evento(self, evento):
        if self.tiempo < ESPERA:
            return
        tecla = evento.type == pygame.KEYDOWN and evento.key in (*TECLAS_ACEPTAR, pygame.K_ESCAPE)
        clic = evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1
        if tecla or clic:
            self.cerrada = True

    def actualizar(self, dt):
        self.tiempo += dt
        if self.tiempo >= DURACION:
            self.cerrada = True

    def dibujar(self, superficie):
        avance = efectos.suavizar(self.tiempo / ENTRADA)

        velo = pygame.Surface((config.ANCHO, config.ALTO), pygame.SRCALPHA)
        velo.fill((*config.COLOR_FONDO, int(170 * avance)))
        superficie.blit(velo, (0, 0))

        # Entra subiendo un poco mientras aparece.
        centro = (config.ANCHO // 2, config.ALTO // 2 - 20 + int(24 * (1 - avance)))
        rect = self._tarjeta.get_rect(center=centro)
        self._tarjeta.set_alpha(int(255 * avance))
        superficie.blit(self._tarjeta, rect)

        if self.tiempo >= ESPERA:
            pie = efectos.texto_espaciado("ENTER PARA CONTINUAR", self._fuente_pie, config.COLOR_TEXTO_SUAVE, 3)
            superficie.blit(pie, pie.get_rect(center=(config.ANCHO // 2, rect.bottom + 30)))
