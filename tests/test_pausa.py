import pygame

from juego.pantallas.pausa import PantallaPausa
from juego.ui import boton_ayuda

ENTER = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
ABAJO = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN)
ESC = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)


def _bajar_y_elegir(pantalla, veces):
    for _ in range(veces):
        pantalla.manejar_evento(ABAJO)
    pantalla.manejar_evento(ENTER)


def _textos(pantalla):
    return [" ".join(lineas) for _, lineas in pantalla.opciones.botones]


def test_continuar_y_esc_regresan_a_la_partida(ventana, app_de_prueba):
    pantalla = PantallaPausa(app_de_prueba)
    pantalla.manejar_evento(ENTER)
    pantalla.manejar_evento(ESC)
    assert app_de_prueba.llamadas == [("continuar",), ("continuar",)]


def test_guardar_avisa_en_que_ranura_quedo(ventana, app_de_prueba):
    app_de_prueba.ranura = 2
    pantalla = PantallaPausa(app_de_prueba)
    _bajar_y_elegir(pantalla, 1)
    assert app_de_prueba.llamadas == [("guardar_partida",)]
    assert pantalla.mensaje == "Partida guardada en la ranura 2."
    pantalla.dibujar(ventana)


def test_ajustes_abre_la_pantalla_de_ajustes_desde_la_pausa(ventana, app_de_prueba):
    pantalla = PantallaPausa(app_de_prueba)
    assert _textos(pantalla)[2] == "Ajustes"
    _bajar_y_elegir(pantalla, 2)
    assert app_de_prueba.llamadas == [("mostrar_ajustes", True)]


def test_salir_al_menu(ventana, app_de_prueba):
    pantalla = PantallaPausa(app_de_prueba)
    _bajar_y_elegir(pantalla, 3)
    assert app_de_prueba.llamadas == [("mostrar_menu",)]


def test_el_boton_de_ayuda_abre_las_instrucciones_desde_la_pausa(ventana, app_de_prueba):
    pantalla = PantallaPausa(app_de_prueba)
    pantalla.manejar_evento(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=boton_ayuda.CENTRO))
    pantalla.manejar_evento(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_i))
    assert app_de_prueba.llamadas == [("mostrar_instrucciones", True)] * 2
