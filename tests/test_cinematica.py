import json

import pygame
import pytest

from juego.historia import ErrorDeHistoria
from juego.pantallas import cinematica
from juego.pantallas.cinematica import PantallaCinematica, cargar_cinematica
from juego.ui import caja_texto

ENTER = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
ESC = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)

IMAGENES_DE_PRUEBA = [
    {"imagen": "intro_01", "lineas": [{"habla": "Wallace", "texto": "Esta ciudad no duerme."}]},
    {
        "imagen": "intro_02",
        "lineas": [
            {"habla": "Joi", "texto": "Vuelve temprano."},
            {"habla": "L", "texto": "Siempre vuelvo."},
        ],
    },
]


@pytest.fixture
def pantalla(ventana, app_de_prueba):
    return PantallaCinematica(app_de_prueba, IMAGENES_DE_PRUEBA)


def _avanzar(pantalla, segundos):
    # De a medio segundo, como si pasaran cuadros.
    for _ in range(int(segundos * 2)):
        pantalla.actualizar(0.5)


def test_sin_archivo_no_hay_cinematica(tmp_path):
    assert cargar_cinematica(tmp_path) == []


def test_un_json_mal_escrito_avisa_en_que_linea(tmp_path):
    (tmp_path / "cinematica.json").write_text("{\n  \"imagenes\": [\n", encoding="utf-8")
    with pytest.raises(ErrorDeHistoria, match="línea"):
        cargar_cinematica(tmp_path)


def test_una_imagen_sin_lineas_es_un_error(tmp_path):
    datos = {"imagenes": [{"imagen": "intro_01", "lineas": []}]}
    (tmp_path / "cinematica.json").write_text(json.dumps(datos), encoding="utf-8")
    with pytest.raises(ErrorDeHistoria, match="imagen 1"):
        cargar_cinematica(tmp_path)


def test_la_cinematica_real_tiene_seis_imagenes_y_dura_cerca_de_un_minuto(ventana, app_de_prueba):
    imagenes = cargar_cinematica()
    assert [i["imagen"] for i in imagenes] == [f"intro_0{n}" for n in range(1, 7)]
    assert 50 <= PantallaCinematica(app_de_prueba, imagenes).duracion <= 70


def test_las_lineas_reales_caben_en_la_caja(ventana):
    caja = caja_texto.CajaTexto()
    largas = [
        linea["texto"]
        for imagen in cargar_cinematica()
        for linea in imagen["lineas"]
        if len(caja.partir(linea["texto"])) > caja_texto.RENGLONES
    ]
    assert largas == []


def test_empieza_en_la_primera_imagen_con_su_linea(pantalla):
    assert pantalla.indice_imagen == 0
    assert pantalla.caja.habla == "Wallace"


def test_las_dos_lineas_de_una_imagen_se_reparten_el_tiempo(pantalla):
    _avanzar(pantalla, cinematica.SEGUNDOS_POR_IMAGEN + 1)
    assert pantalla.indice_imagen == 1
    assert pantalla.caja.habla == "Joi"
    _avanzar(pantalla, cinematica.SEGUNDOS_POR_IMAGEN / 2)
    assert pantalla.caja.habla == "L"


def test_despues_de_las_imagenes_sale_el_titulo_y_luego_termina(pantalla, app_de_prueba):
    _avanzar(pantalla, 2 * cinematica.SEGUNDOS_POR_IMAGEN + 1)
    assert pantalla.indice_imagen is None
    assert app_de_prueba.llamadas == []
    _avanzar(pantalla, cinematica.SEGUNDOS_TITULO)
    assert app_de_prueba.llamadas == [("terminar_cinematica",)]


def test_enter_y_esc_la_saltan_una_sola_vez(pantalla, app_de_prueba):
    pantalla.manejar_evento(ENTER)
    pantalla.manejar_evento(ESC)
    _avanzar(pantalla, pantalla.duracion)
    assert app_de_prueba.llamadas == [("terminar_cinematica",)]


def test_dibuja_cada_momento_aunque_falten_las_imagenes(pantalla, ventana):
    # Sin assets salen los recuadros grises; lo que importa es que no se caiga.
    for _ in range(int(pantalla.duracion)):
        pantalla.dibujar(ventana)
        pantalla.actualizar(1)
