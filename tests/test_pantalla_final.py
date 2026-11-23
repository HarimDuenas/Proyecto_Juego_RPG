"""Pruebas de la pantalla del final."""

import copy

import pygame
import pytest

from juego.estado import EstadoPartida
from juego.historia import cargar_historia
from juego.logros import Logro
from juego.pantallas.final import PantallaFinal
from tests.conftest import CAPITULO_DE_PRUEBA, escribir_capitulo

ENTER = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
ESC = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)
CLIC = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 360))

LOGRO_LA_NIEVE = Logro(
    id="final_la_nieve",
    nombre="La nieve",
    descripcion="El final de la película, con L en la escalinata.",
    final="la_nieve",
)


class AppDeFinal:
    """Hace el papel de la Aplicacion: solo trae los logros y mostrar_menu()."""

    def __init__(self, logros=()):
        self.logros = list(logros)
        self.llamadas = []

    def mostrar_menu(self):
        self.llamadas.append(("mostrar_menu",))


def _estado_con_final(tmp_path, final="la_nieve", texto="L se queda afuera, mientras nieva."):
    """Una partida detenida en una escena final."""
    datos = copy.deepcopy(CAPITULO_DE_PRUEBA)
    datos["escenas"][-1] = {"id": "p_fin", "texto": texto, "final": final}
    escribir_capitulo(tmp_path, "prologo", datos)
    estado = EstadoPartida(cargar_historia(tmp_path))
    estado.escena_id = "p_fin"
    return estado


def test_el_nombre_sale_del_logro_del_final(ventana, tmp_path):
    pantalla = PantallaFinal(AppDeFinal([LOGRO_LA_NIEVE]), _estado_con_final(tmp_path))
    assert pantalla.nombre == "La nieve"
    assert pantalla.final == "la_nieve"


def test_sin_logro_el_nombre_sale_del_id(ventana, tmp_path):
    # La pantalla no debe depender de que el logro ya exista.
    pantalla = PantallaFinal(AppDeFinal(), _estado_con_final(tmp_path))
    assert pantalla.nombre == "La nieve"


def test_usa_la_imagen_que_le_toca_al_final(ventana, tmp_path):
    pantalla = PantallaFinal(AppDeFinal([LOGRO_LA_NIEVE]), _estado_con_final(tmp_path))
    assert pantalla.nombre_imagen == "final_01_la_nieve"


def test_un_final_sin_imagen_propia_usa_la_de_bloqueado(ventana, tmp_path):
    estado = _estado_con_final(tmp_path, final="final_de_prueba")
    pantalla = PantallaFinal(AppDeFinal(), estado)
    assert pantalla.nombre_imagen == "final_bloqueado"


def test_el_texto_de_cierre_es_el_de_la_escena_final(ventana, tmp_path):
    pantalla = PantallaFinal(AppDeFinal(), _estado_con_final(tmp_path))
    assert pantalla.texto == "L se queda afuera, mientras nieva."
    assert pantalla._banda.get_size() == (1280, 300)


@pytest.mark.parametrize("evento", [ENTER, ESC, CLIC], ids=["enter", "esc", "clic"])
def test_cerrar_vuelve_al_menu(ventana, tmp_path, evento):
    app = AppDeFinal([LOGRO_LA_NIEVE])
    PantallaFinal(app, _estado_con_final(tmp_path)).manejar_evento(evento)
    assert app.llamadas == [("mostrar_menu",)]


def test_se_dibuja_aunque_falten_las_imagenes(ventana, tmp_path):
    # No hay assets/finales/: recursos.imagen() devuelve un recuadro gris.
    pantalla = PantallaFinal(AppDeFinal([LOGRO_LA_NIEVE]), _estado_con_final(tmp_path))
    pantalla.dibujar(ventana)
