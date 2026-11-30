"""Preferencias que el juego recuerda entre una vez y otra.

Se guardan en guardado/ajustes.json, aparte de las partidas. Si el archivo no
existe o está dañado se usan los valores por defecto, sin avisar: no vale la
pena detener el juego por esto.
"""

import json

from juego import config

# Los volúmenes van de 0 a 1: música, ambiente de cada lugar y sonidos de la interfaz.
POR_DEFECTO = {"pantalla_completa": False, "musica": 0.6, "ambiente": 0.5, "efectos": 1.0}


def _ruta():
    return config.CARPETA_GUARDADO / "ajustes.json"


def leer():
    ajustes = dict(POR_DEFECTO)
    try:
        guardados = json.loads(_ruta().read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return ajustes
    if isinstance(guardados, dict):
        for nombre in POR_DEFECTO:
            if isinstance(guardados.get(nombre), type(POR_DEFECTO[nombre])):
                ajustes[nombre] = guardados[nombre]
    return ajustes


def guardar(ajustes):
    config.CARPETA_GUARDADO.mkdir(parents=True, exist_ok=True)
    _ruta().write_text(json.dumps(ajustes, indent=2), encoding="utf-8")
