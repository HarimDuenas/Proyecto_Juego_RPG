"""Las escenas con 'si': el juego escoge el camino según cómo va la partida."""

import copy

import pygame
import pytest

from juego.estado import EstadoPartida
from juego.historia import ErrorDeHistoria, cargar_historia
from juego.pantallas.juego import PantallaJuego
from juego.validador import revisar
from tests.conftest import CAPITULO_CON_SALTOS, AppDePrueba, escribir_capitulo

ENTER = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)


def _jugar(historia, eleccion):
    estado = EstadoPartida(historia)
    estado.elegir(estado.opciones_disponibles()[eleccion])
    estado.avanzar()
    return estado


def test_lee_los_caminos_en_orden(historia_con_saltos):
    escena = historia_con_saltos.escena("p_02")
    assert [salto.ir_a for salto in escena.saltos] == ["p_03a", "p_03b", "p_03c"]
    assert escena.saltos[0].marca == "joshi_viva"
    assert escena.saltos[0].requiere.maximos == {"rastro": 49}
    assert not escena.es_decision


def test_toma_el_primer_camino_que_se_cumple_y_deja_su_marca(historia_con_saltos):
    estado = _jugar(historia_con_saltos, 0)
    assert estado.escena_id == "p_03a"
    assert "joshi_viva" in estado.marcas


def test_si_el_primero_no_se_cumple_revisa_el_siguiente(historia_con_saltos):
    estado = _jugar(historia_con_saltos, 1)     # tiene la marca, pero rastro de 60
    assert estado.escena_id == "p_03b"
    assert "joshi_viva" not in estado.marcas


def test_si_no_se_cumple_ninguno_se_va_por_el_ultimo(historia_con_saltos):
    estado = _jugar(historia_con_saltos, 2)
    assert estado.escena_id == "p_03c"
    assert "joshi_viva" not in estado.marcas


def test_un_salto_no_cuenta_como_decision(historia_con_saltos):
    estado = _jugar(historia_con_saltos, 0)
    assert estado.decisiones_tomadas == 1


def test_en_pantalla_se_lee_el_texto_y_enter_toma_el_camino(ventana, historia_con_saltos):
    estado = EstadoPartida(historia_con_saltos)
    estado.elegir(estado.opciones_disponibles()[0])
    pantalla = PantallaJuego(AppDePrueba(historia_con_saltos), estado)
    assert pantalla.caja.lineas == ["Se oyen pasos en el pasillo."]
    pantalla.manejar_evento(ENTER)      # completa el texto
    assert not pantalla.opciones.visible
    pantalla.manejar_evento(ENTER)      # avanza: el juego escoge
    assert pantalla.estado.escena_id == "p_03a"


def _con(cambio):
    datos = copy.deepcopy(CAPITULO_CON_SALTOS)
    cambio(datos["escenas"][1]["si"])
    return datos


@pytest.mark.parametrize(
    "cambio, parte_del_mensaje",
    [
        (lambda si: si[2].update({"requiere": {"marcas": ["x"]}}), "último camino de 'si' va sin 'requiere'"),
        (lambda si: si[1].pop("requiere"), "camino 2 de 'si' no tiene 'requiere'"),
        (lambda si: si[0].pop("ir_a"), "camino 1 de 'si' no tiene 'ir_a'"),
        (lambda si: si[0].update({"efectos": {"rastro": 5}}), "solo acepta requiere, marca e ir_a"),
        (lambda si: si[0]["requiere"].update({"min": {"rastrro": 5}}), "rastrro"),
    ],
)
def test_avisa_si_un_si_esta_mal_escrito(tmp_path, cambio, parte_del_mensaje):
    escribir_capitulo(tmp_path, "prologo", _con(cambio))
    with pytest.raises(ErrorDeHistoria, match=parte_del_mensaje):
        cargar_historia(tmp_path)


def test_una_escena_no_puede_tener_si_y_ir_a(tmp_path):
    datos = copy.deepcopy(CAPITULO_CON_SALTOS)
    datos["escenas"][1]["ir_a"] = "p_03a"
    escribir_capitulo(tmp_path, "prologo", datos)
    with pytest.raises(ErrorDeHistoria, match="exactamente uno"):
        cargar_historia(tmp_path)


def test_el_validador_revisa_los_destinos_de_los_saltos(historia_con_saltos, tmp_path):
    assert revisar(historia_con_saltos).errores == []

    escribir_capitulo(tmp_path, "prologo", _con(lambda si: si[1].update({"ir_a": "p_99"})))
    informe = revisar(cargar_historia(tmp_path))
    assert any("el camino 2 de su 'si' lleva a 'p_99', que no existe" in e for e in informe.errores)
    # Y como nadie lleva ya a p_03b, la marca como escena suelta.
    assert any("'p_03b': ninguna escena lleva a ella" in e for e in informe.errores)


def test_una_marca_que_deja_un_salto_cuenta_para_los_logros(historia_con_saltos, tmp_path):
    from juego.logros import cargar_logros
    from tests.test_logros import escribir_logros

    escribir_logros(tmp_path, [
        {"id": "x", "nombre": "X", "descripcion": "x", "requiere": {"marcas": ["joshi_viva"]}},
        {"id": "fin", "nombre": "Fin", "descripcion": "x", "final": "final_de_prueba"},
    ])
    informe = revisar(historia_con_saltos, cargar_logros(tmp_path))
    assert informe.errores == []
    assert not any("joshi_viva" in aviso for aviso in informe.avisos)
