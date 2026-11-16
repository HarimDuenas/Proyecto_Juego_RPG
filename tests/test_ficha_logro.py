import pygame
import pytest

from juego.logros import Logro
from juego.ui import ficha_logro
from juego.ui.ficha_logro import FichaLogro

ENTER = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
CLIC = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(10, 10))


@pytest.fixture
def ficha(ventana):
    logro = Logro(
        id="hay_para_dos",
        nombre="Hay para dos",
        descripcion="Lo trataste como a una persona hasta el final.",
    )
    return FichaLogro(logro, numero=3, total=22)


def test_no_se_cierra_con_un_enter_de_mas(ficha):
    # El Enter con el que se eligió la opción no debe cerrar el aviso sin verlo.
    ficha.manejar_evento(ENTER)
    assert not ficha.cerrada


def test_despues_de_un_momento_se_cierra_con_enter_o_clic(ficha, ventana):
    ficha.actualizar(ficha_logro.ESPERA + 0.1)
    ficha.manejar_evento(ENTER)
    assert ficha.cerrada

    otra = FichaLogro(ficha.logro, 3, 22)
    otra.actualizar(ficha_logro.ESPERA + 0.1)
    otra.manejar_evento(CLIC)
    assert otra.cerrada


def test_se_cierra_sola_al_pasar_el_tiempo(ficha):
    ficha.actualizar(ficha_logro.DURACION - 0.5)
    assert not ficha.cerrada
    ficha.actualizar(1)
    assert ficha.cerrada


def test_se_dibuja_en_todos_sus_momentos(ficha, ventana):
    for dt in (0.0, 0.1, 0.4, 0.2, 2.0):
        ficha.actualizar(dt)
        ficha.dibujar(ventana)
