import copy

import pygame
import pytest

from juego.historia import cargar_historia
from juego.pantallas.juego import PantallaJuego
from tests.conftest import CAPITULO_DE_PRUEBA, escribir_capitulo, prologo_que_continua

ENTER = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)


def _tecla(tecla):
    return pygame.event.Event(pygame.KEYDOWN, key=tecla)


def _clic(posicion):
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=posicion)


@pytest.fixture
def pantalla(ventana, historia):
    return PantallaJuego(historia)


def test_el_texto_sale_letra_por_letra(pantalla):
    assert not pantalla.caja.completa
    pantalla.actualizar(0.1)
    assert not pantalla.caja.completa
    pantalla.actualizar(10)
    assert pantalla.caja.completa


def test_enter_primero_completa_el_texto_y_luego_avanza(pantalla):
    pantalla.manejar_evento(ENTER)
    assert pantalla.caja.completa
    assert pantalla.estado.escena_id == "p_01"
    pantalla.manejar_evento(ENTER)
    assert pantalla.estado.escena_id == "p_02"


def test_las_opciones_salen_al_terminar_el_texto(pantalla):
    pantalla.manejar_evento(ENTER)
    pantalla.manejar_evento(ENTER)
    assert not pantalla.opciones.visible
    pantalla.actualizar(10)
    # La tercera opción pide humanidad de 90 y no debe salir.
    assert len(pantalla.opciones.botones) == 2


def _llegar_a_la_primera_decision(pantalla):
    pantalla.manejar_evento(ENTER)
    pantalla.manejar_evento(ENTER)
    pantalla.manejar_evento(ENTER)
    assert pantalla.opciones.visible


def test_elegir_con_el_numero(pantalla):
    _llegar_a_la_primera_decision(pantalla)
    pantalla.manejar_evento(_tecla(pygame.K_2))
    assert pantalla.estado.escena_id == "p_03"
    assert pantalla.estado.estadisticas["lealtad"] == 60


def test_elegir_con_flechas_y_enter(pantalla):
    _llegar_a_la_primera_decision(pantalla)
    pantalla.manejar_evento(_tecla(pygame.K_DOWN))
    pantalla.manejar_evento(ENTER)
    assert pantalla.estado.estadisticas["lealtad"] == 60


def test_elegir_con_el_raton(pantalla):
    _llegar_a_la_primera_decision(pantalla)
    primer_boton, _ = pantalla.opciones.botones[0]
    pantalla.manejar_evento(_clic(primer_boton.center))
    assert "lo_escucho" in pantalla.estado.marcas


def test_un_clic_fuera_de_los_botones_no_elige(pantalla):
    _llegar_a_la_primera_decision(pantalla)
    pantalla.manejar_evento(_clic((5, 5)))
    assert pantalla.estado.escena_id == "p_02"


def test_al_llegar_al_final_sale_el_cierre_y_enter_reinicia(pantalla):
    _llegar_a_la_primera_decision(pantalla)
    pantalla.manejar_evento(_tecla(pygame.K_1))
    pantalla.manejar_evento(ENTER)
    pantalla.manejar_evento(_tecla(pygame.K_1))
    assert pantalla.estado.terminado
    pantalla.manejar_evento(ENTER)
    assert pantalla.cierre is None
    pantalla.manejar_evento(ENTER)
    assert pantalla.cierre == "Fin"
    pantalla.manejar_evento(ENTER)
    assert pantalla.cierre is None
    assert pantalla.estado.escena_id == "p_01"
    assert pantalla.estado.decisiones_tomadas == 0


def test_si_falta_el_siguiente_capitulo_sale_continuara(ventana, tmp_path):
    escribir_capitulo(tmp_path, "prologo", prologo_que_continua())
    pantalla = PantallaJuego(cargar_historia(tmp_path))
    _llegar_a_la_primera_decision(pantalla)
    pantalla.manejar_evento(_tecla(pygame.K_1))
    pantalla.manejar_evento(ENTER)
    pantalla.manejar_evento(_tecla(pygame.K_1))
    pantalla.manejar_evento(ENTER)
    pantalla.manejar_evento(ENTER)
    assert pantalla.cierre == "Continuará"
    pantalla.dibujar(ventana)


def test_se_dibuja_aunque_falten_las_imagenes(ventana, tmp_path):
    datos = copy.deepcopy(CAPITULO_DE_PRUEBA)
    datos["escenas"][1].update({"fondo": "fondo_que_no_existe", "personaje": "nadie_neutral"})
    escribir_capitulo(tmp_path, "prologo", datos)
    pantalla = PantallaJuego(cargar_historia(tmp_path))
    pantalla.dibujar(ventana)
    _llegar_a_la_primera_decision(pantalla)
    pantalla.dibujar(ventana)
