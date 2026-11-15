import pytest

from juego.estado import EstadoPartida
from juego.historia import cargar_historia
from tests.conftest import CAPITULO_UNO_DE_PRUEBA, escribir_capitulo, prologo_que_continua


def _textos(opciones):
    return [o.texto for o in opciones]


def test_empieza_en_el_inicio_con_los_valores_iniciales(historia):
    estado = EstadoPartida(historia)
    assert estado.escena_id == "p_01"
    assert estado.estadisticas["humanidad"] == 50
    assert estado.estadisticas["rastro"] == 0
    assert estado.marcas == set()


def test_avanzar_pasa_a_la_siguiente_escena(historia):
    estado = EstadoPartida(historia)
    estado.avanzar()
    assert estado.escena_id == "p_02"


def test_no_se_puede_avanzar_en_una_escena_con_opciones(historia):
    estado = EstadoPartida(historia)
    estado.avanzar()
    with pytest.raises(ValueError):
        estado.avanzar()


def test_no_aparecen_las_opciones_que_no_se_cumplen(historia):
    estado = EstadoPartida(historia)
    estado.avanzar()
    assert _textos(estado.opciones_disponibles()) == ["Escucharlo", "Cumplir la orden"]


def test_elegir_mueve_estadisticas_marca_y_avanza(historia):
    estado = EstadoPartida(historia)
    estado.avanzar()
    estado.elegir(estado.opciones_disponibles()[0])
    assert estado.estadisticas["humanidad"] == 60
    assert estado.estadisticas["lealtad"] == 45
    assert "lo_escucho" in estado.marcas
    assert estado.escena_id == "p_03"
    assert estado.decisiones_tomadas == 1


def test_las_marcas_abren_y_cierran_opciones(historia):
    con_marca = EstadoPartida(historia)
    con_marca.avanzar()
    con_marca.elegir(con_marca.opciones_disponibles()[0])
    assert _textos(con_marca.opciones_disponibles()) == ["Guardarte una prueba", "Irte sin decir nada"]

    sin_marca = EstadoPartida(historia)
    sin_marca.avanzar()
    sin_marca.elegir(sin_marca.opciones_disponibles()[1])
    assert _textos(sin_marca.opciones_disponibles()) == ["Reportarla", "Irte sin decir nada"]


def test_las_estadisticas_no_se_salen_de_0_a_100(historia):
    estado = EstadoPartida(historia)
    estado.estadisticas["humanidad"] = 95
    estado.estadisticas["lealtad"] = 2
    estado.avanzar()
    estado.elegir(estado.opciones_disponibles()[0])
    assert estado.estadisticas["humanidad"] == 100
    assert estado.estadisticas["lealtad"] == 0


def test_no_se_puede_elegir_una_opcion_bloqueada(historia):
    estado = EstadoPartida(historia)
    estado.avanzar()
    bloqueada = estado.escena_actual.opciones[2]
    with pytest.raises(ValueError):
        estado.elegir(bloqueada)


def test_llega_al_final(historia):
    estado = EstadoPartida(historia)
    estado.avanzar()
    estado.elegir(estado.opciones_disponibles()[1])
    estado.elegir(estado.opciones_disponibles()[-1])
    assert estado.terminado
    assert estado.escena_actual.final == "final_de_prueba"
    assert estado.decisiones_tomadas == 2


def _jugar_hasta_el_ultimo_paso(carpeta):
    estado = EstadoPartida(cargar_historia(carpeta))
    estado.avanzar()
    estado.elegir(estado.opciones_disponibles()[1])
    estado.elegir(estado.opciones_disponibles()[-1])
    return estado


def test_ir_a_un_capitulo_lleva_a_su_primera_escena(tmp_path):
    escribir_capitulo(tmp_path, "prologo", prologo_que_continua())
    escribir_capitulo(tmp_path, "capitulo_1", CAPITULO_UNO_DE_PRUEBA)
    estado = _jugar_hasta_el_ultimo_paso(tmp_path)
    estado.avanzar()
    assert estado.escena_id == "c1_01"
    assert estado.capitulo_pendiente is None
    assert estado.terminado


def test_si_el_capitulo_no_esta_escrito_queda_pendiente(tmp_path):
    escribir_capitulo(tmp_path, "prologo", prologo_que_continua())
    estado = _jugar_hasta_el_ultimo_paso(tmp_path)
    assert estado.capitulo_pendiente is None
    estado.avanzar()
    assert estado.capitulo_pendiente == "capitulo_1"
    assert not estado.terminado
