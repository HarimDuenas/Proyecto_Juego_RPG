"""La ficha que sale al centro de la pantalla cuando se desbloquea un logro.

Parece una ficha de expediente de la policía: encabezado, número de registro,
el nombre del logro y un sello de «DESBLOQUEADO» que cae encima. Mientras
está en pantalla el juego se detiene. Se cierra con Enter, con clic o sola.
"""

import pygame

from juego import config, recursos
from juego.ui.opciones import TECLAS_ACEPTAR
from juego.ui.texto import partir_en_lineas

DURACION = 4.0        # segundos que dura si el jugador no la cierra
ESPERA = 0.6          # segundos antes de poder cerrarla, para no cerrarla sin verla
ENTRADA = 0.25        # lo que tarda en aparecer
MOMENTO_SELLO = 0.45  # cuándo cae el sello

TAMANO = (640, 330)
COLOR_PAPEL = (228, 224, 212)
COLOR_TINTA = (34, 44, 52)
COLOR_TINTA_SUAVE = (104, 112, 116)
COLOR_SELLO = (196, 84, 40)


class FichaLogro:
    def __init__(self, logro, numero, total):
        """numero es cuántos logros lleva el jugador contando este; total, cuántos hay."""
        self.logro = logro
        self.tiempo = 0.0
        self.cerrada = False
        self._tarjeta = self._armar_tarjeta(logro, numero, total)
        self._sello = self._armar_sello()
        self._fuente_pie = recursos.fuente(18)

    # --- Lo que se dibuja una sola vez ------------------------------------

    def _armar_tarjeta(self, logro, numero, total):
        ancho, alto = TAMANO
        tarjeta = pygame.Surface(TAMANO, pygame.SRCALPHA)
        tarjeta.fill(COLOR_PAPEL)

        # Encabezado oscuro, como el membrete de un formato oficial.
        pygame.draw.rect(tarjeta, COLOR_TINTA, (0, 0, ancho, 46))
        chica = recursos.fuente(17, negrita=True)
        tarjeta.blit(chica.render("POLICÍA DE LOS ÁNGELES  ·  LS4-7.2", True, COLOR_PAPEL), (24, 13))
        registro = chica.render(f"REGISTRO {numero:02d} / {total:02d}", True, config.COLOR_ACENTO)
        tarjeta.blit(registro, registro.get_rect(topright=(ancho - 24, 13)))

        etiqueta = recursos.fuente(17).render("LOGRO DESBLOQUEADO", True, COLOR_TINTA_SUAVE)
        tarjeta.blit(etiqueta, (32, 72))
        nombre = recursos.fuente(40, negrita=True).render(logro.nombre, True, COLOR_TINTA)
        tarjeta.blit(nombre, (32, 98))
        pygame.draw.line(tarjeta, COLOR_TINTA_SUAVE, (32, 158), (ancho - 32, 158))

        fuente = recursos.fuente(21)
        y = 174
        for renglon in partir_en_lineas(logro.descripcion, fuente, ancho - 64)[:3]:
            tarjeta.blit(fuente.render(renglon, True, COLOR_TINTA), (32, y))
            y += 28

        pygame.draw.rect(tarjeta, COLOR_TINTA, tarjeta.get_rect(), width=2)
        return tarjeta

    def _armar_sello(self):
        texto = recursos.fuente(30, negrita=True).render("DESBLOQUEADO", True, COLOR_SELLO)
        sello = pygame.Surface((texto.get_width() + 36, texto.get_height() + 20), pygame.SRCALPHA)
        pygame.draw.rect(sello, COLOR_SELLO, sello.get_rect(), width=4, border_radius=6)
        sello.blit(texto, texto.get_rect(center=sello.get_rect().center))
        return sello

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
        avance = min(1.0, self.tiempo / ENTRADA)

        velo = pygame.Surface((config.ANCHO, config.ALTO), pygame.SRCALPHA)
        velo.fill((*config.COLOR_FONDO, int(170 * avance)))
        superficie.blit(velo, (0, 0))

        # La tarjeta baja un poco mientras aparece.
        centro = (config.ANCHO // 2, config.ALTO // 2 - 20 - int(30 * (1 - avance)))
        self._tarjeta.set_alpha(int(255 * avance))
        rect = self._tarjeta.get_rect(center=centro)
        superficie.blit(self._tarjeta, rect)

        if self.tiempo >= MOMENTO_SELLO:
            # El sello llega grande y se encoge, como si cayera sobre el papel.
            caida = min(1.0, (self.tiempo - MOMENTO_SELLO) / 0.15)
            sello = pygame.transform.rotozoom(self._sello, 9, 1.7 - 0.7 * caida)
            superficie.blit(sello, sello.get_rect(center=(rect.right - 150, rect.bottom - 46)))

        if self.tiempo >= ESPERA:
            pie = self._fuente_pie.render("Enter para continuar", True, config.COLOR_TEXTO_SUAVE)
            superficie.blit(pie, pie.get_rect(center=(config.ANCHO // 2, rect.bottom + 34)))
