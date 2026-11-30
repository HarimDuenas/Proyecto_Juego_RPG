import pygame

from juego import guardado
from juego.estado import EstadoPartida
from juego.pantallas import menu
from juego.pantallas.menu import PantallaMenu
from juego.ui import boton_ayuda

ENTER = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
ABAJO = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN)


def test_sin_partidas_guardadas_cargar_sale_apagado(ventana, app_de_prueba):
    pantalla = PantallaMenu(app_de_prueba)
    assert pantalla.opciones.apagadas == {menu.CARGAR}
    pantalla.dibujar(ventana)


def test_con_una_partida_guardada_cargar_se_prende(ventana, app_de_prueba, historia):
    guardado.guardar(1, EstadoPartida(historia))
    pantalla = PantallaMenu(app_de_prueba)
    assert pantalla.opciones.apagadas == set()


def test_jugar_lleva_a_elegir_ranura(ventana, app_de_prueba):
    pantalla = PantallaMenu(app_de_prueba)
    pantalla.manejar_evento(ENTER)
    assert app_de_prueba.llamadas == [("mostrar_ranuras",)]


def test_cargar_lleva_a_la_pantalla_de_cargar(ventana, app_de_prueba, historia):
    guardado.guardar(1, EstadoPartida(historia))
    pantalla = PantallaMenu(app_de_prueba)
    pantalla.manejar_evento(ABAJO)
    pantalla.manejar_evento(ENTER)
    assert app_de_prueba.llamadas == [("mostrar_cargar",)]


def test_logros_abre_la_pantalla_de_logros(ventana, app_de_prueba):
    pantalla = PantallaMenu(app_de_prueba)
    # Sin partidas, de Jugar se salta Cargar y cae en Logros.
    pantalla.manejar_evento(ABAJO)
    pantalla.manejar_evento(ENTER)
    assert app_de_prueba.llamadas == [("mostrar_logros",)]


def test_salir_cierra_el_juego(ventana, app_de_prueba):
    pantalla = PantallaMenu(app_de_prueba)
    # Sin partidas, de Jugar se salta Cargar; el tercer abajo llega a Salir.
    pantalla.manejar_evento(ABAJO)
    pantalla.manejar_evento(ABAJO)
    pantalla.manejar_evento(ABAJO)
    pantalla.manejar_evento(ENTER)
    assert app_de_prueba.llamadas == [("salir",)]


def test_ajustes_abre_la_pantalla_de_ajustes(ventana, app_de_prueba):
    pantalla = PantallaMenu(app_de_prueba)
    pantalla.manejar_evento(ABAJO)
    pantalla.manejar_evento(ABAJO)
    pantalla.manejar_evento(ENTER)
    assert app_de_prueba.llamadas == [("mostrar_ajustes",)]


def test_el_boton_de_ayuda_abre_las_instrucciones(ventana, app_de_prueba):
    pantalla = PantallaMenu(app_de_prueba)
    pantalla.manejar_evento(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=boton_ayuda.CENTRO))
    pantalla.manejar_evento(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_i))
    assert app_de_prueba.llamadas == [("mostrar_instrucciones",)] * 2


def test_un_clic_lejos_del_boton_no_abre_las_instrucciones(ventana, app_de_prueba):
    pantalla = PantallaMenu(app_de_prueba)
    pantalla.manejar_evento(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(1100, 52)))
    assert app_de_prueba.llamadas == []
