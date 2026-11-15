"""Piezas que comparten todas las pruebas."""

import json

import pytest

from juego.historia import cargar_historia

# Una historia mínima para probar el motor sin depender de los capítulos reales.
CAPITULO_DE_PRUEBA = {
    "titulo": "Capítulo de prueba",
    "inicio": "t_01",
    "escenas": [
        {"id": "t_01", "texto": "Llegas a la granja.", "ir_a": "t_02"},
        {
            "id": "t_02",
            "texto": "Sapper te mira desde la puerta.",
            "habla": "Sapper",
            "opciones": [
                {
                    "texto": "Escucharlo",
                    "efectos": {"humanidad": 10, "lealtad": -5},
                    "marca": "lo_escucho",
                    "ir_a": "t_03",
                },
                {"texto": "Cumplir la orden", "efectos": {"lealtad": 10}, "ir_a": "t_03"},
                {
                    "texto": "Opción que pide mucha humanidad",
                    "requiere": {"min": {"humanidad": 90}},
                    "ir_a": "t_03",
                },
            ],
        },
        {
            "id": "t_03",
            "texto": "Encuentras la caja bajo el árbol.",
            "opciones": [
                {
                    "texto": "Reportarla",
                    "requiere": {"sin_marcas": ["lo_escucho"]},
                    "ir_a": "t_fin",
                },
                {
                    "texto": "Guardarte una prueba",
                    "requiere": {"marcas": ["lo_escucho"], "max": {"lealtad": 50}},
                    "ir_a": "t_fin",
                },
                {"texto": "Irte sin decir nada", "ir_a": "t_fin"},
            ],
        },
        {"id": "t_fin", "texto": "Fin de la prueba.", "final": "final_de_prueba"},
    ],
}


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
