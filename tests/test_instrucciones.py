"""Pruebas de la pantalla de Instrucciones."""

import pygame

from juego import config
from juego.pantallas import instrucciones
from juego.pantallas.instrucciones import PantallaInstrucciones

ENTER = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
ESC = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)
CLIC = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 360))


def test_cada_estadistica_tiene_su_explicacion():
    assert set(instrucciones.DESCRIPCIONES) == set(config.ESTADISTICAS)


def test_esc_enter_y_clic_regresan_al_menu(ventana, app_de_prueba):
    for evento in (ESC, ENTER, CLIC):
        PantallaInstrucciones(app_de_prueba).manejar_evento(evento)
    assert app_de_prueba.llamadas == [("mostrar_menu",)] * 3


def test_desde_la_pausa_regresa_a_la_pausa(ventana, app_de_prueba):
    PantallaInstrucciones(app_de_prueba, desde_la_pausa=True).manejar_evento(ESC)
    assert app_de_prueba.llamadas == [("pausar",)]


def test_se_dibuja_desde_el_menu_y_desde_la_pausa(ventana, app_de_prueba):
    PantallaInstrucciones(app_de_prueba).dibujar(ventana)
    PantallaInstrucciones(app_de_prueba, desde_la_pausa=True).dibujar(ventana)
