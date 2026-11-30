import copy

import pygame
import pytest

from juego.estado import EstadoPartida
from juego.historia import cargar_historia
from juego.pantallas.juego import PantallaJuego
from tests.conftest import (
    CAPITULO_DE_PRUEBA,
    CAPITULO_UNO_DE_PRUEBA,
    AppDePrueba,
    escribir_capitulo,
    prologo_que_continua,
)

ENTER = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
ESC = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)


def _tecla(tecla):
    return pygame.event.Event(pygame.KEYDOWN, key=tecla)


def _clic(posicion):
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=posicion)


def _pantalla_de(historia):
    return PantallaJuego(AppDePrueba(historia), EstadoPartida(historia))


@pytest.fixture
def pantalla(ventana, historia):
    return _pantalla_de(historia)


def test_el_texto_sale_letra_por_letra(pantalla):
    assert not pantalla.caja.completa
    pantalla.actualizar(0.1)
    assert not pantalla.caja.completa
    pantalla.actualizar(10)
    assert pantalla.caja.completa


def test_enter_primero_completa_el_texto_y_luego_avanza(pantalla):
    pantalla.manejar_evento(ENTER)
    assert pantalla.caja.completa
    assert pantalla.estado.escena_id == "p_01"
    pantalla.manejar_evento(ENTER)
    assert pantalla.estado.escena_id == "p_02"


def test_las_opciones_salen_al_terminar_el_texto(pantalla):
    pantalla.manejar_evento(ENTER)
    pantalla.manejar_evento(ENTER)
    assert not pantalla.opciones.visible
    pantalla.actualizar(10)
    # La tercera opción pide humanidad de 90 y no debe salir.
    assert len(pantalla.opciones.botones) == 2


def _llegar_a_la_primera_decision(pantalla):
    pantalla.manejar_evento(ENTER)
    pantalla.manejar_evento(ENTER)
    pantalla.manejar_evento(ENTER)
    assert pantalla.opciones.visible


def _llegar_a_la_ultima_escena(pantalla):
    _llegar_a_la_primera_decision(pantalla)
    pantalla.manejar_evento(_tecla(pygame.K_1))
    pantalla.manejar_evento(ENTER)
    pantalla.manejar_evento(_tecla(pygame.K_1))
    pantalla.manejar_evento(ENTER)
    assert pantalla.estado.escena_id == "p_fin"


def test_elegir_con_el_numero(pantalla):
    _llegar_a_la_primera_decision(pantalla)
    pantalla.manejar_evento(_tecla(pygame.K_2))
    assert pantalla.estado.escena_id == "p_03"
    assert pantalla.estado.estadisticas["lealtad"] == 60


def test_elegir_con_flechas_y_enter(pantalla):
    _llegar_a_la_primera_decision(pantalla)
    pantalla.manejar_evento(_tecla(pygame.K_DOWN))
    pantalla.manejar_evento(ENTER)
    assert pantalla.estado.estadisticas["lealtad"] == 60


def test_elegir_con_el_raton(pantalla):
    _llegar_a_la_primera_decision(pantalla)
    primer_boton, _ = pantalla.opciones.botones[0]
    pantalla.manejar_evento(_clic(primer_boton.center))
    assert "lo_escucho" in pantalla.estado.marcas


def test_un_clic_fuera_de_los_botones_no_elige(pantalla):
    _llegar_a_la_primera_decision(pantalla)
    pantalla.manejar_evento(_clic((5, 5)))
    assert pantalla.estado.escena_id == "p_02"


def test_esc_abre_la_pausa_sin_mover_la_partida(pantalla):
    pantalla.manejar_evento(ESC)
    assert pantalla.app.llamadas == [("pausar",)]
    assert pantalla.estado.escena_id == "p_01"
    assert not pantalla.caja.completa


def test_al_llegar_al_final_se_abre_la_pantalla_del_final(pantalla):
    _llegar_a_la_ultima_escena(pantalla)
    assert pantalla.estado.terminado
    assert pantalla.cierre is None
    pantalla.manejar_evento(ENTER)
    # Ya no sale el letrero provisional «Fin»: la aplicación abre la pantalla del final.
    assert pantalla.cierre is None
    assert pantalla.app.llamadas == [("mostrar_final", pantalla.estado)]


def test_si_falta_el_siguiente_capitulo_sale_continuara_y_se_guarda(ventana, tmp_path):
    escribir_capitulo(tmp_path, "prologo", prologo_que_continua())
    pantalla = _pantalla_de(cargar_historia(tmp_path))
    _llegar_a_la_ultima_escena(pantalla)
    pantalla.manejar_evento(ENTER)
    assert pantalla.cierre == "Continuará"
    # Se guarda para poder seguir cuando el capítulo exista.
    assert pantalla.app.llamadas == [("guardar_partida", pantalla.estado)]
    pantalla.dibujar(ventana)
    pantalla.manejar_evento(ESC)
    assert pantalla.app.llamadas[-1] == ("mostrar_menu",)


def test_se_guarda_sola_al_empezar_un_capitulo(ventana, tmp_path):
    escribir_capitulo(tmp_path, "prologo", prologo_que_continua())
    escribir_capitulo(tmp_path, "capitulo_1", CAPITULO_UNO_DE_PRUEBA)
    pantalla = _pantalla_de(cargar_historia(tmp_path))
    _llegar_a_la_ultima_escena(pantalla)
    assert pantalla.app.llamadas == []
    pantalla.manejar_evento(ENTER)
    assert pantalla.estado.escena_id == "c1_01"
    assert pantalla.app.llamadas == [("guardar_partida", pantalla.estado)]


def test_una_partida_cargada_sigue_donde_se_quedo(ventana, historia):
    estado = EstadoPartida(historia)
    estado.avanzar()
    estado.elegir(estado.opciones_disponibles()[0])
    pantalla = PantallaJuego(AppDePrueba(historia), estado)
    assert pantalla.estado.escena_id == "p_03"
    assert pantalla.caja.lineas == ["Encuentras la caja bajo el árbol."]
    assert pantalla.app.llamadas == []


def test_se_dibuja_aunque_falten_las_imagenes(ventana, tmp_path):
    datos = copy.deepcopy(CAPITULO_DE_PRUEBA)
    datos["escenas"][1].update({"fondo": "fondo_que_no_existe", "personaje": "nadie_neutral"})
    escribir_capitulo(tmp_path, "prologo", datos)
    pantalla = _pantalla_de(cargar_historia(tmp_path))
    pantalla.dibujar(ventana)
    _llegar_a_la_primera_decision(pantalla)
    pantalla.dibujar(ventana)


def test_no_se_dibuja_el_personaje_si_falta_su_imagen(ventana, tmp_path):
    datos = copy.deepcopy(CAPITULO_DE_PRUEBA)
    escribir_capitulo(tmp_path, "prologo", datos)
    _pantalla_de(cargar_historia(tmp_path)).dibujar(ventana)
    sin_personaje = pygame.image.tobytes(ventana, "RGB")

    datos["escenas"][0]["personaje"] = "nadie_neutral"
    escribir_capitulo(tmp_path, "prologo", datos)
    _pantalla_de(cargar_historia(tmp_path)).dibujar(ventana)
    assert pygame.image.tobytes(ventana, "RGB") == sin_personaje


def test_los_logros_se_revisan_despues_de_cada_paso(pantalla):
    assert pantalla.app.revisiones == []
    pantalla.manejar_evento(ENTER)                   # solo completa el texto
    assert pantalla.app.revisiones == []
    pantalla.manejar_evento(ENTER)                   # avanza a p_02
    pantalla.manejar_evento(ENTER)
    pantalla.manejar_evento(_tecla(pygame.K_1))      # elige y llega a p_03
    assert pantalla.app.revisiones == ["p_02", "p_03"]


def test_el_logro_del_final_se_revisa_antes_de_abrir_la_pantalla_del_final(pantalla):
    _llegar_a_la_ultima_escena(pantalla)
    assert "al terminar" not in pantalla.app.revisiones
    pantalla.manejar_evento(ENTER)
    assert pantalla.app.revisiones[-1] == "al terminar"
    assert pantalla.app.llamadas == [("mostrar_final", pantalla.estado)]
