"""Piezas que comparten todas las pruebas."""

import copy
import json
import os

import pytest

from juego.historia import cargar_historia

# Las pruebas no abren una ventana de verdad ni usan la bocina. Esto va antes
# de que cualquier prueba inicie Pygame.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

# Una historia mínima para probar el motor sin depender de los capítulos reales.
CAPITULO_DE_PRUEBA = {
    "titulo": "Capítulo de prueba",
    "inicio": "p_01",
    "escenas": [
        {"id": "p_01", "texto": "Llegas a la granja.", "ir_a": "p_02"},
        {
            "id": "p_02",
            "texto": "Sapper te mira desde la puerta.",
            "habla": "Sapper",
            "opciones": [
                {
                    "texto": "Escucharlo",
                    "efectos": {"humanidad": 10, "lealtad": -5},
                    "marca": "lo_escucho",
                    "ir_a": "p_03",
                },
                {"texto": "Cumplir la orden", "efectos": {"lealtad": 10}, "ir_a": "p_03"},
                {
                    "texto": "Opción que pide mucha humanidad",
                    "requiere": {"min": {"humanidad": 90}},
                    "ir_a": "p_03",
                },
            ],
        },
        {
            "id": "p_03",
            "texto": "Encuentras la caja bajo el árbol.",
            "opciones": [
                {
                    "texto": "Reportarla",
                    "requiere": {"sin_marcas": ["lo_escucho"]},
                    "ir_a": "p_fin",
                },
                {
                    "texto": "Guardarte una prueba",
                    "requiere": {"marcas": ["lo_escucho"], "max": {"lealtad": 50}},
                    "ir_a": "p_fin",
                },
                {"texto": "Irte sin decir nada", "ir_a": "p_fin"},
            ],
        },
        {"id": "p_fin", "texto": "Fin de la prueba.", "final": "final_de_prueba"},
    ],
}


# Un capítulo 1 de una sola escena, para probar el paso de un capítulo a otro.
CAPITULO_UNO_DE_PRUEBA = {
    "titulo": "Capítulo 1 de prueba",
    "inicio": "c1_01",
    "escenas": [
        {"id": "c1_01", "texto": "Vuelves a la comisaría.", "final": "final_de_prueba"},
    ],
}


def prologo_que_continua():
    """El capítulo de prueba, pero al terminar pasa al capítulo 1."""
    datos = copy.deepcopy(CAPITULO_DE_PRUEBA)
    datos["escenas"][-1] = {"id": "p_fin", "texto": "Subes al vehículo.", "ir_a": "capitulo_1"}
    return datos


def escribir_capitulo(carpeta, nombre, datos):
    ruta = carpeta / f"{nombre}.json"
    ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    return ruta


@pytest.fixture
def carpeta_historia(tmp_path):
    escribir_capitulo(tmp_path, "prologo", CAPITULO_DE_PRUEBA)
    return tmp_path


@pytest.fixture
def historia(carpeta_historia):
    return cargar_historia(carpeta_historia)


@pytest.fixture(scope="session")
def _pygame():
    import pygame

    pygame.init()
    yield pygame
    pygame.quit()


@pytest.fixture
def ventana(_pygame):
    """Una ventana invisible, para probar lo que dibuja con Pygame."""
    return _pygame.display.set_mode((1280, 720))
