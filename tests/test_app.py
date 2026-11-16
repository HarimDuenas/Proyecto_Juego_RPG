"""Pruebas de la aplicación completa: el paso de una pantalla a otra.

Usan la historia de verdad (historia/) y una carpeta de guardado temporal.
"""

import pygame
import pytest

from juego import ajustes, config, guardado
from juego.app import Aplicacion
from juego.pantallas.juego import PantallaJuego
from juego.pantallas.menu import PantallaMenu
from juego.pantallas.pausa import PantallaPausa
from juego.pantallas.ranuras import PantallaRanuras

# Sin ventana de verdad Pygame avisa que no puede escalar rápido. No importa aquí.
pytestmark = pytest.mark.filterwarnings("ignore:no fast renderer available")


def _tecla(tecla, mod=0):
    return pygame.event.Event(pygame.KEYDOWN, key=tecla, mod=mod)


def _presionar(app, *teclas):
    """Manda las teclas una por una, como si alguien las presionara."""
    for tecla in teclas:
        pygame.event.post(_tecla(tecla))
        app._manejar_eventos()


@pytest.fixture
def app(_pygame):
    aplicacion = Aplicacion()
    pygame.event.clear()
    return aplicacion


def test_abre_en_el_menu_y_en_ventana(app):
    assert isinstance(app.pantalla, PantallaMenu)
    assert not app.pantalla_completa
    assert app.ventana.get_size() == (config.ANCHO, config.ALTO)
    app._dibujar()


def test_f11_cambia_a_pantalla_completa_y_de_regreso(app):
    _presionar(app, pygame.K_F11)
    assert app.pantalla_completa
    # El juego se sigue dibujando al mismo tamaño; Pygame lo estira.
    assert app.ventana.get_size() == (config.ANCHO, config.ALTO)
    app._dibujar()
    _presionar(app, pygame.K_F11)
    assert not app.pantalla_completa


def test_alt_enter_cambia_el_modo_sin_elegir_nada_del_menu(app):
    pygame.event.post(_tecla(pygame.K_RETURN, mod=pygame.KMOD_LALT))
    app._manejar_eventos()
    assert app.pantalla_completa
    assert isinstance(app.pantalla, PantallaMenu)


def test_el_modo_de_pantalla_se_recuerda(app, _pygame):
    _presionar(app, pygame.K_F11)
    assert ajustes.leer()["pantalla_completa"]
    assert Aplicacion().pantalla_completa


def test_esc_en_el_menu_no_cierra_el_juego(app):
    _presionar(app, pygame.K_ESCAPE)
    assert app.corriendo
    assert isinstance(app.pantalla, PantallaMenu)


def test_cerrar_la_ventana_cierra_el_juego(app):
    pygame.event.post(pygame.event.Event(pygame.QUIT))
    app._manejar_eventos()
    assert not app.corriendo


def test_jugar_elegir_ranura_y_empezar(app):
    _presionar(app, pygame.K_RETURN)
    assert isinstance(app.pantalla, PantallaRanuras)
    _presionar(app, pygame.K_DOWN, pygame.K_RETURN)
    assert isinstance(app.pantalla, PantallaJuego)
    assert app.ranura == 2
    # La ranura queda ocupada desde que empieza la partida.
    assert guardado.resumen(2).capitulo == "prologo"
    app._dibujar()


def test_pausa_guardar_salir_y_cargar_sigue_donde_se_quedo(app):
    app.empezar_partida(1)
    _presionar(app, pygame.K_RETURN, pygame.K_RETURN)
    escena = app.partida.estado.escena_id
    assert escena != app.historia.inicio

    _presionar(app, pygame.K_ESCAPE)
    assert isinstance(app.pantalla, PantallaPausa)
    app._dibujar()
    _presionar(app, pygame.K_DOWN, pygame.K_RETURN)             # Guardar
    _presionar(app, pygame.K_DOWN, pygame.K_DOWN, pygame.K_RETURN)   # Salir al menú
    assert isinstance(app.pantalla, PantallaMenu)
    assert app.partida is None

    _presionar(app, pygame.K_DOWN, pygame.K_RETURN)             # Cargar partida
    assert isinstance(app.pantalla, PantallaRanuras)
    _presionar(app, pygame.K_RETURN)                            # Ranura 1
    assert isinstance(app.pantalla, PantallaJuego)
    assert app.partida.estado.escena_id == escena


def test_continuar_regresa_a_la_misma_partida(app):
    app.empezar_partida(3)
    partida = app.partida
    _presionar(app, pygame.K_ESCAPE, pygame.K_ESCAPE)
    assert app.pantalla is partida


def test_cargar_una_ranura_danada_no_truena(app, carpeta_guardado):
    carpeta_guardado.mkdir(exist_ok=True)
    guardado.ruta(1).write_text("{roto", encoding="utf-8")
    app.cargar_partida(1)
    assert isinstance(app.pantalla, PantallaRanuras)


def test_si_la_historia_tiene_un_error_se_muestra_en_vez_de_tronar(_pygame, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CARPETA_HISTORIA", tmp_path)
    app = Aplicacion()
    pygame.event.clear()
    assert app.pantalla is None
    assert "No hay ningún capítulo" in app.aviso
    app._dibujar()
    _presionar(app, pygame.K_ESCAPE)
    assert not app.corriendo
