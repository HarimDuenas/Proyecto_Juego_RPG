"""Guarda y carga partidas. Cada ranura es un archivo JSON en guardado/.

No usa Pygame. La carpeta guardado/ no se sube a GitHub: las partidas son de
cada quien.
"""

import json
from dataclasses import dataclass
from datetime import datetime

from juego import config
from juego.estado import EstadoPartida

RANURAS = (1, 2, 3)

MESES = ("ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic")


class ErrorDeGuardado(Exception):
    """El archivo de una ranura no se pudo leer o ya no cuadra con la historia."""


@dataclass
class Resumen:
    """Lo que se muestra de una ranura en la pantalla de Cargar partida."""

    capitulo: str        # nombre del archivo del capítulo: "prologo", "capitulo_1"...
    fecha: datetime      # cuándo se guardó

    @property
    def fecha_escrita(self):
        """La fecha como se le enseña al jugador: 15 nov 2026, 18:40."""
        f = self.fecha
        return f"{f.day} {MESES[f.month - 1]} {f.year}, {f.hour:02d}:{f.minute:02d}"


def ruta(ranura):
    return config.CARPETA_GUARDADO / f"ranura_{ranura}.json"


def guardar(ranura, estado):
    """Escribe la partida en la ranura. Si ya había una, la reemplaza."""
    datos = estado.a_datos()
    datos["capitulo"] = estado.capitulo_actual
    datos["fecha"] = datetime.now().isoformat(timespec="seconds")
    config.CARPETA_GUARDADO.mkdir(parents=True, exist_ok=True)
    ruta(ranura).write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


def cargar(ranura, historia):
    """Devuelve la partida guardada en la ranura, lista para seguir jugando."""
    datos = _leer(ranura)
    try:
        return EstadoPartida.desde_datos(historia, datos)
    except (KeyError, TypeError, ValueError) as error:
        raise ErrorDeGuardado(
            f"La partida de la ranura {ranura} no cuadra con la historia actual ({error})."
        ) from None


def resumen(ranura):
    """Devuelve el Resumen de la ranura, o None si está vacía."""
    if not ruta(ranura).exists():
        return None
    datos = _leer(ranura)
    try:
        return Resumen(capitulo=datos["capitulo"], fecha=datetime.fromisoformat(datos["fecha"]))
    except (KeyError, TypeError, ValueError):
        raise ErrorDeGuardado(f"A la partida de la ranura {ranura} le faltan datos.") from None


def hay_partidas():
    """True si al menos una ranura tiene algo guardado."""
    return any(ruta(ranura).exists() for ranura in RANURAS)


def borrar(ranura):
    ruta(ranura).unlink(missing_ok=True)


def _leer(ranura):
    try:
        datos = json.loads(ruta(ranura).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ErrorDeGuardado(f"La ranura {ranura} está vacía.") from None
    except (OSError, json.JSONDecodeError):
        raise ErrorDeGuardado(f"El archivo de la ranura {ranura} está dañado.") from None
    if not isinstance(datos, dict):
        raise ErrorDeGuardado(f"El archivo de la ranura {ranura} está dañado.")
    return datos
