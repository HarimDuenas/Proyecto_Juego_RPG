"""Pruebas de la aplicación completa: el paso de una pantalla a otra.

Usan la historia de verdad (historia/) y una carpeta de guardado temporal.
"""

import pygame
import pytest

from juego import ajustes, audio, config, guardado
from juego.app import Aplicacion
from juego.estado import EstadoPartida
from juego.pantallas.cinematica import PantallaCinematica
from juego.pantallas.final import PantallaFinal
from juego.pantallas.instrucciones import PantallaInstrucciones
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
    # Estas pruebas no son de la cinemática: se quita para entrar directo al juego.
    aplicacion.cinematica = []
    pygame.event.clear()
    return aplicacion


@pytest.fixture
def app_con_cinematica(_pygame):
    """La aplicación con la cinemática de historia/cinematica.json."""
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


def test_las_instrucciones_regresan_a_donde_se_abrieron(app):
    _presionar(app, pygame.K_i)
    assert isinstance(app.pantalla, PantallaInstrucciones)
    app._dibujar()
    _presionar(app, pygame.K_ESCAPE)
    assert isinstance(app.pantalla, PantallaMenu)

    app.empezar_partida(1)
    _presionar(app, pygame.K_ESCAPE, pygame.K_i)
    assert isinstance(app.pantalla, PantallaInstrucciones)
    app._dibujar()
    _presionar(app, pygame.K_ESCAPE)
    assert isinstance(app.pantalla, PantallaPausa)


def test_la_partida_tiene_su_musica_y_el_menu_la_suya(app):
    if not audio._activo:
        pytest.skip("Esta computadora no tiene sonido.")
    app.empezar_partida(1)
    assert audio._musica == "musica_juego"
    app.mostrar_menu()
    assert audio._musica == "musica_menu"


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


# --- Cinemática -----------------------------------------------------------


def test_una_partida_nueva_empieza_con_la_cinematica(app_con_cinematica):
    app = app_con_cinematica
    _presionar(app, pygame.K_RETURN, pygame.K_DOWN, pygame.K_RETURN)   # Jugar, ranura 2
    assert isinstance(app.pantalla, PantallaCinematica)
    app._dibujar()

    _presionar(app, pygame.K_RETURN)                                   # la salta
    assert isinstance(app.pantalla, PantallaJuego)
    assert app.ranura == 2
    assert guardado.resumen(2).capitulo == "prologo"


def test_si_se_ve_completa_tambien_sigue_al_prologo(app_con_cinematica):
    app = app_con_cinematica
    app.empezar_partida(1)
    app._actualizar(app.pantalla.duracion)
    assert isinstance(app.pantalla, PantallaJuego)
    assert app.partida.estado.escena_id == app.historia.inicio


def test_sale_otra_vez_en_cada_partida_nueva(app_con_cinematica):
    app = app_con_cinematica
    app.empezar_partida(1)
    _presionar(app, pygame.K_ESCAPE)                                   # la salta
    app.empezar_partida(2)
    assert isinstance(app.pantalla, PantallaCinematica)


def test_cargar_una_partida_no_pasa_por_la_cinematica(app_con_cinematica):
    app = app_con_cinematica
    guardado.guardar(1, EstadoPartida(app.historia))
    app.cargar_partida(1)
    assert isinstance(app.pantalla, PantallaJuego)


# --- Logros ---------------------------------------------------------------


@pytest.fixture
def app_con_logros(_pygame, tmp_path, monkeypatch):
    """La aplicación con la historia de prueba y sus logros."""
    from tests.conftest import CAPITULO_DE_PRUEBA, escribir_capitulo
    from tests.test_logros import LOGROS_DE_PRUEBA, escribir_logros

    carpeta = tmp_path / "historia"
    carpeta.mkdir()
    escribir_capitulo(carpeta, "prologo", CAPITULO_DE_PRUEBA)
    escribir_logros(carpeta, LOGROS_DE_PRUEBA)
    monkeypatch.setattr(config, "CARPETA_HISTORIA", carpeta)
    aplicacion = Aplicacion()
    pygame.event.clear()
    return aplicacion


def test_al_ganar_un_logro_sale_la_ficha_y_el_juego_espera(app_con_logros):
    app = app_con_logros
    app.empezar_partida(1)
    _presionar(app, pygame.K_RETURN, pygame.K_RETURN, pygame.K_RETURN)   # llega a la decisión
    assert app.fichas == []
    _presionar(app, pygame.K_1)                       # Escucharlo: gana el logro
    assert [f.logro.id for f in app.fichas] == ["escucho_y_guardo"]
    assert app.logros_desbloqueados == {"escucho_y_guardo"}
    app._dibujar()

    # Mientras está la ficha, el texto de la escena no avanza ni se puede elegir.
    app._actualizar(0.3)
    assert app.partida.caja._letras == 0
    _presionar(app, pygame.K_RETURN)
    assert app.partida.estado.escena_id == "p_03"
    assert len(app.fichas) == 1

    # Pasado un momento, Enter la cierra y el juego sigue.
    app._actualizar(1.0)
    _presionar(app, pygame.K_RETURN)
    app._actualizar(0.1)
    assert app.fichas == []
    app._actualizar(0.3)
    assert app.partida.caja._letras > 0


def test_los_logros_se_quedan_aunque_se_empiece_otra_partida(app_con_logros, _pygame):
    app = app_con_logros
    app.empezar_partida(1)
    _presionar(app, pygame.K_RETURN, pygame.K_RETURN, pygame.K_RETURN, pygame.K_1)
    assert app.logros_desbloqueados == {"escucho_y_guardo"}

    otra = Aplicacion()
    assert otra.logros_desbloqueados == {"escucho_y_guardo"}
    otra.empezar_partida(2)
    pygame.event.clear()
    _presionar(otra, pygame.K_RETURN, pygame.K_RETURN, pygame.K_RETURN, pygame.K_1)
    # Ya lo tenía: no vuelve a salir la ficha.
    assert otra.fichas == []


def test_dos_logros_seguidos_salen_uno_despues_del_otro(app_con_logros):
    app = app_con_logros
    app.empezar_partida(1)
    _presionar(app, pygame.K_RETURN, pygame.K_RETURN, pygame.K_RETURN, pygame.K_2)   # Cumplir la orden
    assert [f.logro.id for f in app.fichas] == ["obediente"]
    app._actualizar(5)
    assert app.fichas == []

    _presionar(app, pygame.K_RETURN, pygame.K_2)      # termina el texto y elige: llega al final
    _presionar(app, pygame.K_RETURN, pygame.K_RETURN) # lee el final y sale el letrero
    assert [f.logro.id for f in app.fichas] == ["final_de_prueba", "todos"]
    primera = app.fichas[0]
    app._actualizar(5)
    assert app.fichas[0] is not primera
    app._actualizar(5)
    assert app.fichas == []
    assert app.logros_desbloqueados == {"obediente", "final_de_prueba", "todos"}


def test_al_llegar_a_un_final_se_abre_la_pantalla_del_final_y_vuelve_al_menu(app_con_logros):
    app = app_con_logros
    app.empezar_partida(1)
    _presionar(app, pygame.K_RETURN, pygame.K_RETURN, pygame.K_RETURN, pygame.K_2)   # Cumplir la orden
    app._actualizar(5)                                                               # cierra la ficha
    _presionar(app, pygame.K_RETURN, pygame.K_2)      # termina el texto y elige: llega al final
    _presionar(app, pygame.K_RETURN, pygame.K_RETURN) # lee el final y se abre la pantalla

    assert isinstance(app.pantalla, PantallaFinal)
    assert app.pantalla.nombre == "Fin de la prueba"
    assert app.pantalla.nombre_imagen == "final_bloqueado"
    app._dibujar()

    # Las fichas de los logros de final salen encima; el juego espera a que se cierren.
    assert [f.logro.id for f in app.fichas] == ["final_de_prueba", "todos"]
    while app.fichas:
        app._actualizar(5)

    _presionar(app, pygame.K_RETURN)
    assert isinstance(app.pantalla, PantallaMenu)
    assert app.partida is None
