"""Lo que el jugador ha conseguido entre todas sus partidas.

Se guarda en guardado/progreso.json, aparte de las ranuras: empezar una
partida nueva o reemplazar una ranura no borra los logros.
"""

import json

from juego import config


def _ruta():
    return config.CARPETA_GUARDADO / "progreso.json"


def leer():
    """Devuelve el progreso. Si no hay archivo o está dañado, empieza en cero."""
    progreso = {"logros": [], "cinematica_vista": False}
    try:
        guardado = json.loads(_ruta().read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return progreso
    if not isinstance(guardado, dict):
        return progreso
    if isinstance(guardado.get("logros"), list):
        progreso["logros"] = [l for l in guardado["logros"] if isinstance(l, str)]
    if isinstance(guardado.get("cinematica_vista"), bool):
        progreso["cinematica_vista"] = guardado["cinematica_vista"]
    return progreso


def guardar(progreso):
    config.CARPETA_GUARDADO.mkdir(parents=True, exist_ok=True)
    _ruta().write_text(json.dumps(progreso, ensure_ascii=False, indent=2), encoding="utf-8")
