"""El estado de una partida: en qué escena va y qué ha hecho el jugador.

Tampoco usa Pygame. La pantalla de juego le pregunta a esta clase qué mostrar
y le avisa qué eligió el jugador.
"""

from juego import config


class EstadoPartida:
    def __init__(self, historia):
        self.historia = historia
        self.estadisticas = dict(config.ESTADISTICAS)
        self.marcas = set()
        self.escena_id = historia.inicio
        self.decisiones_tomadas = 0

    @property
    def escena_actual(self):
        return self.historia.escena(self.escena_id)

    @property
    def capitulo_pendiente(self):
        """El capítulo al que toca pasar pero que todavía no está escrito.

        Devuelve su nombre ("capitulo_1") o None si la partida puede seguir.
        Mientras falten capítulos, la pantalla usa esto para mostrar
        "Continuará" en vez de tronar.
        """
        if self.escena_id in self.historia.escenas:
            return None
        if self.escena_id in config.ORDEN_CAPITULOS:
            return self.escena_id
        return None

    @property
    def terminado(self):
        """True cuando la escena actual es un final."""
        if self.capitulo_pendiente:
            return False
        return self.escena_actual.final is not None

    def cumple(self, requisito):
        """Dice si el jugador cumple lo que pide una opción."""
        for nombre, minimo in requisito.minimos.items():
            if self.estadisticas[nombre] < minimo:
                return False
        for nombre, maximo in requisito.maximos.items():
            if self.estadisticas[nombre] > maximo:
                return False
        if any(marca not in self.marcas for marca in requisito.marcas):
            return False
        if any(marca in self.marcas for marca in requisito.sin_marcas):
            return False
        return True

    def opciones_disponibles(self):
        """Las opciones de la escena actual que el jugador sí puede elegir."""
        return [o for o in self.escena_actual.opciones if self.cumple(o.requiere)]

    def elegir(self, opcion):
        """Aplica una opción: mueve estadísticas, marca la bandera y avanza."""
        if opcion not in self.opciones_disponibles():
            raise ValueError("Esa opción no está disponible en esta escena.")

        if self.escena_actual.es_decision:
            self.decisiones_tomadas += 1
        for nombre, cambio in opcion.efectos.items():
            self._sumar(nombre, cambio)
        if opcion.marca:
            self.marcas.add(opcion.marca)
        self.escena_id = self.historia.resolver(opcion.ir_a)

    def avanzar(self):
        """Pasa a la siguiente escena cuando la actual no tiene opciones."""
        siguiente = self.escena_actual.ir_a
        if siguiente is None:
            raise ValueError("Esta escena no avanza sola: tiene opciones o es un final.")
        self.escena_id = self.historia.resolver(siguiente)

    def _sumar(self, nombre, cambio):
        # Las estadísticas nunca se salen del rango de 0 a 100.
        valor = self.estadisticas[nombre] + cambio
        valor = max(config.ESTADISTICA_MIN, min(config.ESTADISTICA_MAX, valor))
        self.estadisticas[nombre] = valor
