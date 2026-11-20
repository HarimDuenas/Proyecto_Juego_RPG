"""Pruebas de la pantalla de Logros."""

import pygame

from juego import config
from juego import logros as modulo_logros
from juego.logros import Logro
from juego.pantallas import logros as pantalla_logros
from juego.pantallas.logros import PantallaLogros

ESC = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)

LOGROS = [
    Logro(id="primero", nombre="Primero", descripcion="Una frase corta."),
    Logro(id="segundo", nombre="Segundo", descripcion="Otra frase."),
    Logro(
        id="final_la_nieve",
        nombre="La nieve",
        descripcion="El final de la película, con L en la escalinata.",
        final="la_nieve",
    ),
]


class AppDeLogros:
    """Hace el papel de la Aplicacion: solo trae lo que la pantalla necesita."""

    def __init__(self, logros, desbloqueados=()):
        self.logros = list(logros)
        self.logros_desbloqueados = set(desbloqueados)
        self.llamadas = []

    def mostrar_menu(self):
        self.llamadas.append(("mostrar_menu",))


def test_cuenta_solo_los_desbloqueados_que_existen(ventana):
    # Un id viejo en progreso.json no debe inflar el contador.
    app = AppDeLogros(LOGROS, {"primero", "ya_no_existe"})
    pantalla = PantallaLogros(app)
    assert pantalla.cuenta == (1, 3)


def test_esc_vuelve_al_menu(ventana):
    app = AppDeLogros(LOGROS)
    pantalla = PantallaLogros(app)
    pantalla.manejar_evento(ESC)
    assert app.llamadas == [("mostrar_menu",)]


def test_dibuja_bloqueados_y_finales(ventana):
    # El final no tiene imagen todavía: recursos.imagen() devuelve un recuadro gris.
    app = AppDeLogros(LOGROS, {"final_la_nieve"})
    pantalla = PantallaLogros(app)
    pantalla.dibujar(ventana)


def test_los_logros_reales_caben_en_la_cuadricula(ventana):
    todos = modulo_logros.cargar_logros(config.CARPETA_HISTORIA)
    app = AppDeLogros(todos, {logro.id for logro in todos})
    pantalla = PantallaLogros(app)

    assert len(pantalla.tarjetas) == len(todos)
    assert len(pantalla.tarjetas) <= pantalla_logros.COLUMNAS * pantalla_logros.FILAS
    pantalla.dibujar(ventana)
