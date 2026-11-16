import pygame

from juego import guardado
from juego.estado import EstadoPartida
from juego.pantallas import ranuras
from juego.pantallas.ranuras import PantallaRanuras

ENTER = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
ABAJO = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN)
ARRIBA = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_UP)
ESC = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)


def _textos(pantalla):
    return [" ".join(lineas) for _, lineas in pantalla.opciones.botones]


def test_las_ranuras_vacias_dicen_vacia(ventana, app_de_prueba):
    pantalla = PantallaRanuras(app_de_prueba, ranuras.NUEVA)
    textos = _textos(pantalla)
    assert textos[0] == "Ranura 1 · Vacía"
    assert textos[3] == "Volver"
    pantalla.dibujar(ventana)


def test_una_ranura_ocupada_dice_capitulo_y_fecha(ventana, app_de_prueba, historia):
    guardado.guardar(2, EstadoPartida(historia))
    pantalla = PantallaRanuras(app_de_prueba, ranuras.CARGAR)
    assert _textos(pantalla)[1].startswith("Ranura 2 · Capítulo de prueba · ")


def test_partida_nueva_en_ranura_vacia_empieza_de_una_vez(ventana, app_de_prueba):
    pantalla = PantallaRanuras(app_de_prueba, ranuras.NUEVA)
    pantalla.manejar_evento(ABAJO)
    pantalla.manejar_evento(ENTER)
    assert app_de_prueba.llamadas == [("empezar_partida", 2)]


def test_partida_nueva_en_ranura_ocupada_pregunta_antes(ventana, app_de_prueba, historia):
    guardado.guardar(1, EstadoPartida(historia))
    pantalla = PantallaRanuras(app_de_prueba, ranuras.NUEVA)
    pantalla.manejar_evento(ENTER)
    assert app_de_prueba.llamadas == []
    assert pantalla.titulo == "¿Reemplazar la partida de la ranura 1?"
    pantalla.dibujar(ventana)

    # La selección empieza en «No», para no borrar por un Enter de más.
    pantalla.manejar_evento(ENTER)
    assert app_de_prueba.llamadas == []
    assert pantalla.por_reemplazar is None

    pantalla.manejar_evento(ENTER)
    pantalla.manejar_evento(ARRIBA)
    pantalla.manejar_evento(ENTER)
    assert app_de_prueba.llamadas == [("empezar_partida", 1)]


def test_en_cargar_las_ranuras_vacias_salen_apagadas(ventana, app_de_prueba, historia):
    guardado.guardar(3, EstadoPartida(historia))
    pantalla = PantallaRanuras(app_de_prueba, ranuras.CARGAR)
    assert pantalla.opciones.apagadas == {0, 1}
    assert pantalla.opciones.seleccion == 2
    pantalla.manejar_evento(ENTER)
    assert app_de_prueba.llamadas == [("cargar_partida", 3)]


def test_una_ranura_danada_no_truena_y_no_se_puede_cargar(ventana, app_de_prueba, carpeta_guardado):
    carpeta_guardado.mkdir()
    guardado.ruta(1).write_text("{roto", encoding="utf-8")
    pantalla = PantallaRanuras(app_de_prueba, ranuras.CARGAR)
    assert _textos(pantalla)[0] == "Ranura 1 · No se pudo leer"
    assert 0 in pantalla.opciones.apagadas


def test_esc_y_volver_regresan_al_menu(ventana, app_de_prueba):
    pantalla = PantallaRanuras(app_de_prueba, ranuras.NUEVA)
    pantalla.manejar_evento(ESC)
    pantalla.manejar_evento(ARRIBA)
    pantalla.manejar_evento(ENTER)
    assert app_de_prueba.llamadas == [("mostrar_menu",), ("mostrar_menu",)]


def test_esc_en_la_pregunta_regresa_a_las_ranuras(ventana, app_de_prueba, historia):
    guardado.guardar(1, EstadoPartida(historia))
    pantalla = PantallaRanuras(app_de_prueba, ranuras.NUEVA)
    pantalla.manejar_evento(ENTER)
    pantalla.manejar_evento(ESC)
    assert pantalla.por_reemplazar is None
    assert app_de_prueba.llamadas == []
