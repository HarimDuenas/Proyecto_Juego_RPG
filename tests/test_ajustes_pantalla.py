"""Pruebas de la pantalla de Ajustes."""

import pygame
import pytest

from juego import audio
from juego.pantallas import ajustes as pantalla_ajustes
from juego.pantallas.ajustes import PantallaAjustes

ABAJO = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN)
DERECHA = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT)
IZQUIERDA = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT)
ENTER = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
ESC = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)


def test_enter_en_pantalla_completa_la_cambia(ventana, app_de_prueba):
    pantalla = PantallaAjustes(app_de_prueba)
    pantalla.manejar_evento(ENTER)
    assert app_de_prueba.pantalla_completa


def test_las_flechas_cambian_el_volumen_de_la_musica(ventana, app_de_prueba):
    pantalla = PantallaAjustes(app_de_prueba)
    pantalla.manejar_evento(ABAJO)
    assert pantalla.seleccion == pantalla_ajustes.MUSICA
    pantalla.manejar_evento(DERECHA)
    pantalla.manejar_evento(IZQUIERDA)
    pantalla.manejar_evento(IZQUIERDA)
    tipos = [llamada[1] for llamada in app_de_prueba.llamadas if llamada[0] == "cambiar_volumen"]
    assert tipos == ["musica", "musica", "musica"]


def test_esc_regresa_a_donde_se_abrio(ventana, app_de_prueba):
    PantallaAjustes(app_de_prueba).manejar_evento(ESC)
    PantallaAjustes(app_de_prueba, desde_la_pausa=True).manejar_evento(ESC)
    assert app_de_prueba.llamadas == [("mostrar_menu",), ("pausar",)]


def test_el_volumen_no_se_sale_de_0_a_1():
    audio.poner_volumen("efectos", 1.4)
    assert audio.volumenes["efectos"] == 1.0
    audio.poner_volumen("efectos", -0.3)
    assert audio.volumenes["efectos"] == 0.0
    audio.poner_volumen("efectos", 1.0)


def test_se_dibuja_desde_el_menu_y_desde_la_pausa(ventana, app_de_prueba):
    PantallaAjustes(app_de_prueba).dibujar(ventana)
    PantallaAjustes(app_de_prueba, desde_la_pausa=True).dibujar(ventana)


def test_el_volumen_del_ambiente_se_mantiene_al_cambiar_de_lugar(ventana):
    audio.iniciar({"ambiente": 0.1})
    if not audio._activo:
        pytest.skip("Esta computadora no tiene sonido.")
    audio.ambiente("lluvia")
    audio.ambiente("ambiente_mar")
    assert round(audio._ambiente[2].get_volume(), 1) == 0.1
    audio.ambiente(None)
    audio.poner_volumen("ambiente", 0.5)


def test_la_musica_del_juego_llega_a_40_por_ciento_y_la_mueve_ajustes(ventana):
    audio.iniciar({"musica": 1.0})
    if not audio._activo:
        pytest.skip("Esta computadora no tiene sonido.")
    audio.musica("musica_juego")
    assert round(pygame.mixer.music.get_volume(), 2) == 0.4
    audio.poner_volumen("musica", 0.5)
    assert round(pygame.mixer.music.get_volume(), 2) == 0.2

    audio.musica("musica_menu")
    assert round(pygame.mixer.music.get_volume(), 2) == 0.5
    audio.detener_musica()
    audio.poner_volumen("musica", 0.6)
