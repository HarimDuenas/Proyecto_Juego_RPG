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


@pytest.fixture(autouse=True)
def carpeta_guardado(tmp_path, monkeypatch):
    """Ninguna prueba escribe en la carpeta guardado/ de verdad."""
    from juego import config

    carpeta = tmp_path / "guardado"
    monkeypatch.setattr(config, "CARPETA_GUARDADO", carpeta)
    return carpeta


class AppDePrueba:
    """Hace el papel de la Aplicacion en las pruebas de las pantallas.

    No abre nada: solo anota en 'llamadas' qué le pidió la pantalla, por
    ejemplo ("empezar_partida", 2).
    """

    def __init__(self, historia=None):
        self.historia = historia
        self.llamadas = []
        self.pantalla_completa = False
        self.partida = None
        self.ranura = 1
        self.revisiones = []    # una entrada por cada vez que se revisaron los logros

    def revisar_logros(self, estado, al_terminar=False):
        self.revisiones.append("al terminar" if al_terminar else estado.escena_id)

    def cambiar_pantalla_completa(self):
        self.pantalla_completa = not self.pantalla_completa
        self.llamadas.append(("cambiar_pantalla_completa",))

    def __getattr__(self, nombre):
        def anotar(*argumentos):
            self.llamadas.append((nombre, *argumentos))

        return anotar


@pytest.fixture
def app_de_prueba(historia):
    return AppDePrueba(historia)


# Una historia con una escena de 'si', para probar los saltos automáticos.
CAPITULO_CON_SALTOS = {
    "titulo": "Capítulo con saltos",
    "inicio": "p_01",
    "escenas": [
        {
            "id": "p_01",
            "texto": "Joshi te pregunta qué encontraste.",
            "opciones": [
                {"texto": "Decirle la verdad", "marca": "joshi_sabe", "ir_a": "p_02"},
                {"texto": "Mentirle", "efectos": {"rastro": 60}, "marca": "joshi_sabe", "ir_a": "p_02"},
                {"texto": "No presentarte", "ir_a": "p_02"},
            ],
        },
        {
            "id": "p_02",
            "texto": "Se oyen pasos en el pasillo.",
            "si": [
                {
                    "requiere": {"marcas": ["joshi_sabe"], "max": {"rastro": 49}},
                    "marca": "joshi_viva",
                    "ir_a": "p_03a",
                },
                {"requiere": {"marcas": ["joshi_sabe"]}, "ir_a": "p_03b"},
                {"ir_a": "p_03c"},
            ],
        },
        {"id": "p_03a", "texto": "Joshi alcanza a esconderse.", "final": "final_de_prueba"},
        {"id": "p_03b", "texto": "Luv llega primero.", "final": "final_de_prueba"},
        {"id": "p_03c", "texto": "No hay nadie en la oficina.", "final": "final_de_prueba"},
    ],
}


@pytest.fixture
def historia_con_saltos(tmp_path):
    carpeta = tmp_path / "con_saltos"
    carpeta.mkdir()
    escribir_capitulo(carpeta, "prologo", CAPITULO_CON_SALTOS)
    return cargar_historia(carpeta)
