"""La barra de arriba con las cinco estadísticas de la partida."""

import pygame

from juego import config, recursos

ALTO = 46

# Cómo se le muestra cada estadística al jugador.
ETIQUETAS = {
    "humanidad": "Humanidad",
    "lealtad": "Lealtad",
    "desviacion": "Desviación",
    "pistas": "Pistas",
    "rastro": "Rastro",
}


SEGMENTOS = 20   # la barrita de cada estadística va en cuadritos, de 5 en 5


class BarraEstadisticas:
    def __init__(self):
        self.fuente = recursos.fuente_titulo(14)
        self.fuente_valor = recursos.fuente_titulo(17)
        # Fondo que se desvanece hacia abajo, para no cortar la imagen.
        self._fondo = pygame.Surface((config.ANCHO, ALTO + 14), pygame.SRCALPHA)
        for y in range(ALTO + 14):
            alfa = int(235 * (1 - y / (ALTO + 14)) ** 0.6)
            pygame.draw.line(self._fondo, (*config.COLOR_FONDO, alfa), (0, y), (config.ANCHO, y))

    def dibujar(self, superficie, estadisticas):
        """estadisticas es el diccionario de EstadoPartida."""
        superficie.blit(self._fondo, (0, 0))
        ancho_tramo = config.ANCHO // len(ETIQUETAS)

        for indice, (nombre, etiqueta) in enumerate(ETIQUETAS.items()):
            valor = estadisticas[nombre]
            x = indice * ancho_tramo + 24
            ancho_barra = ancho_tramo - 48

            texto = self.fuente.render(etiqueta.upper(), True, config.COLOR_TEXTO_SUAVE)
            superficie.blit(texto, (x, 8))
            color_propio = config.COLORES_ESTADISTICAS[nombre]
            numero = self.fuente_valor.render(str(valor), True, color_propio)
            superficie.blit(numero, (x + ancho_barra - numero.get_width(), 5))

            llenos = round(valor * SEGMENTOS / config.ESTADISTICA_MAX)
            paso = ancho_barra / SEGMENTOS
            for s in range(SEGMENTOS):
                color = color_propio if s < llenos else config.COLOR_LINEA
                pygame.draw.rect(superficie, color, (round(x + s * paso), 30, round(paso) - 2, 6))
