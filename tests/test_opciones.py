import pygame
import pytest

from juego.ui.opciones import ListaOpciones


def _tecla(tecla):
    return pygame.event.Event(pygame.KEYDOWN, key=tecla)


def _clic(posicion):
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=posicion)


@pytest.fixture
def lista(ventana):
    lista = ListaOpciones((0, 0, 1280, 720), numerar=False)
    lista.poner(["Jugar", "Cargar partida", "Finales", "Salir"], apagadas={1, 2})
    return lista


def test_las_flechas_se_saltan_los_botones_apagados(lista):
    assert lista.seleccion == 0
    lista.manejar_evento(_tecla(pygame.K_DOWN))
    assert lista.seleccion == 3
    lista.manejar_evento(_tecla(pygame.K_DOWN))
    assert lista.seleccion == 0
    lista.manejar_evento(_tecla(pygame.K_UP))
    assert lista.seleccion == 3


def test_un_boton_apagado_no_se_elige_con_el_raton(lista):
    apagado, _ = lista.botones[1]
    assert lista.manejar_evento(_clic(apagado.center)) is None
    prendido, _ = lista.botones[3]
    assert lista.manejar_evento(_clic(prendido.center)) == 3


def test_si_el_primero_esta_apagado_empieza_en_el_siguiente(ventana):
    lista = ListaOpciones((0, 0, 1280, 720), numerar=False)
    lista.poner(["Ranura 1", "Ranura 2", "Volver"], apagadas={0})
    assert lista.seleccion == 1


def test_sin_numerar_las_teclas_de_numero_no_eligen(lista):
    assert lista.manejar_evento(_tecla(pygame.K_1)) is None
    assert lista.botones[0][1] == ["Jugar"]


def test_numerada_pone_el_numero_y_se_elige_con_la_tecla(ventana):
    lista = ListaOpciones((0, 0, 1280, 720))
    lista.poner(["Escucharlo", "Cumplir la orden"])
    assert lista.botones[0][1] == ["1. Escucharlo"]
    assert lista.manejar_evento(_tecla(pygame.K_2)) == 1
