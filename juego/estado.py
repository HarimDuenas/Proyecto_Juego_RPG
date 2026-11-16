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

    def a_datos(self):
        """Lo que hay que escribir en el archivo para guardar la partida."""
        return {
            "escena": self.escena_id,
            "estadisticas": dict(self.estadisticas),
            "marcas": sorted(self.marcas),
            "decisiones": self.decisiones_tomadas,
        }

    @classmethod
    def desde_datos(cls, historia, datos):
        """Arma una partida con lo que se leyó de un archivo de guardado.

        Lanza KeyError o ValueError si a los datos les falta algo o no cuadran
        con la historia. De eso se encarga guardado.py.
        """
        estado = cls(historia)
        # Si la partida se quedó esperando un capítulo que ya se escribió,
        # resolver la manda a su primera escena.
        estado.escena_id = historia.resolver(datos["escena"])
        if estado.escena_id not in historia.escenas and not estado.capitulo_pendiente:
            raise ValueError(f"no existe la escena '{estado.escena_id}'")
        for nombre in estado.estadisticas:
            estado.estadisticas[nombre] = int(datos["estadisticas"][nombre])
        estado.marcas = set(datos["marcas"])
        estado.decisiones_tomadas = int(datos["decisiones"])
        return estado

    @property
    def capitulo_actual(self):
        """Nombre del capítulo en el que va la partida ("prologo", "capitulo_1"...)."""
        return self.capitulo_pendiente or self.escena_actual.capitulo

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
        """Pasa a la siguiente escena cuando la actual no tiene opciones.

        Si la escena tiene 'si', el camino lo escoge el juego: toma el primero
        cuyo requisito se cumpla y deja su marca. El último nunca pide nada,
        así que siempre hay por dónde seguir.
        """
        escena = self.escena_actual
        siguiente = escena.ir_a
        for salto in escena.saltos:
            if self.cumple(salto.requiere):
                if salto.marca:
                    self.marcas.add(salto.marca)
                siguiente = salto.ir_a
                break
        if siguiente is None:
            raise ValueError("Esta escena no avanza sola: tiene opciones o es un final.")
        self.escena_id = self.historia.resolver(siguiente)

    def _sumar(self, nombre, cambio):
        # Las estadísticas nunca se salen del rango de 0 a 100.
        valor = self.estadisticas[nombre] + cambio
        valor = max(config.ESTADISTICA_MIN, min(config.ESTADISTICA_MAX, valor))
        self.estadisticas[nombre] = valor
