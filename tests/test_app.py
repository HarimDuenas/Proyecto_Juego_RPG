import pygame
import pytest

from juego import config
from juego.app import Aplicacion

# Sin ventana de verdad Pygame avisa que no puede escalar rápido. No importa aquí.
pytestmark = pytest.mark.filterwarnings("ignore:no fast renderer available")


def _tecla(tecla, mod=0):
    return pygame.event.Event(pygame.KEYDOWN, key=tecla, mod=mod)


@pytest.fixture
def app(_pygame):
    aplicacion = Aplicacion()
    pygame.event.clear()
    return aplicacion


def test_empieza_en_ventana(app):
    assert not app.pantalla_completa
    assert app.ventana.get_size() == (config.ANCHO, config.ALTO)


def test_f11_cambia_a_pantalla_completa_y_de_regreso(app):
    pygame.event.post(_tecla(pygame.K_F11))
    app._manejar_eventos()
    assert app.pantalla_completa
    # El juego se sigue dibujando al mismo tamaño; Pygame lo estira.
    assert app.ventana.get_size() == (config.ANCHO, config.ALTO)

    pygame.event.post(_tecla(pygame.K_F11))
    app._manejar_eventos()
    assert not app.pantalla_completa


def test_alt_enter_cambia_el_modo_sin_avanzar_el_texto(app):
    escena_antes = app.pantalla.estado.escena_id
    pygame.event.post(_tecla(pygame.K_RETURN, mod=pygame.KMOD_LALT))
    app._manejar_eventos()
    assert app.pantalla_completa
    assert app.pantalla.estado.escena_id == escena_antes
    assert not app.pantalla.caja.completa


def test_se_dibuja_en_los_dos_modos(app):
    app._dibujar()
    app.cambiar_pantalla_completa()
    app._dibujar()
