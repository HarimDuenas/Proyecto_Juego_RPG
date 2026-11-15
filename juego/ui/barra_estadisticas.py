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


class BarraEstadisticas:
    def __init__(self):
        self.fuente = recursos.fuente(17)
        self._fondo = pygame.Surface((config.ANCHO, ALTO), pygame.SRCALPHA)
        self._fondo.fill((*config.COLOR_FONDO, 215))

    def dibujar(self, superficie, estadisticas):
        """estadisticas es el diccionario de EstadoPartida."""
        superficie.blit(self._fondo, (0, 0))
        ancho_tramo = config.ANCHO // len(ETIQUETAS)

        for indice, (nombre, etiqueta) in enumerate(ETIQUETAS.items()):
            valor = estadisticas[nombre]
            x = indice * ancho_tramo + 24

            texto = self.fuente.render(f"{etiqueta}  {valor}", True, config.COLOR_TEXTO)
            superficie.blit(texto, (x, 6))

            # Barrita de 0 a 100 debajo del nombre.
            ancho_barra = ancho_tramo - 48
            pista = pygame.Rect(x, 32, ancho_barra, 5)
            pygame.draw.rect(superficie, (52, 68, 77), pista)
            lleno = pista.copy()
            lleno.width = round(ancho_barra * valor / config.ESTADISTICA_MAX)
            pygame.draw.rect(superficie, config.COLOR_ACENTO, lleno)
