from datetime import datetime

import pytest

from juego import guardado
from juego.estado import EstadoPartida
from juego.guardado import ErrorDeGuardado
from juego.historia import cargar_historia
from tests.conftest import CAPITULO_UNO_DE_PRUEBA, escribir_capitulo, prologo_que_continua


def _partida_avanzada(historia):
    estado = EstadoPartida(historia)
    estado.avanzar()
    estado.elegir(estado.opciones_disponibles()[0])
    return estado


def test_guardar_y_cargar_deja_la_partida_igual(historia):
    original = _partida_avanzada(historia)
    guardado.guardar(2, original)

    cargada = guardado.cargar(2, historia)
    assert cargada.escena_id == "p_03"
    assert cargada.estadisticas == original.estadisticas
    assert cargada.marcas == {"lo_escucho"}
    assert cargada.decisiones_tomadas == 1


def test_cada_ranura_es_independiente(historia):
    guardado.guardar(1, EstadoPartida(historia))
    guardado.guardar(3, _partida_avanzada(historia))
    assert guardado.cargar(1, historia).escena_id == "p_01"
    assert guardado.cargar(3, historia).escena_id == "p_03"
    assert guardado.resumen(2) is None


def test_el_resumen_dice_capitulo_y_fecha(historia):
    guardado.guardar(1, EstadoPartida(historia))
    resumen = guardado.resumen(1)
    assert resumen.capitulo == "prologo"
    assert resumen.fecha.date() == datetime.now().date()


def test_la_fecha_se_escribe_para_el_jugador():
    resumen = guardado.Resumen(capitulo="prologo", fecha=datetime(2026, 11, 5, 8, 7))
    assert resumen.fecha_escrita == "5 nov 2026, 08:07"


def test_hay_partidas(historia):
    assert not guardado.hay_partidas()
    guardado.guardar(2, EstadoPartida(historia))
    assert guardado.hay_partidas()
    guardado.borrar(2)
    assert not guardado.hay_partidas()


def test_cargar_una_ranura_vacia_avisa(historia):
    with pytest.raises(ErrorDeGuardado, match="vacía"):
        guardado.cargar(1, historia)


def test_un_archivo_danado_avisa_en_vez_de_tronar(historia, carpeta_guardado):
    carpeta_guardado.mkdir()
    guardado.ruta(1).write_text("{esto no es json", encoding="utf-8")
    with pytest.raises(ErrorDeGuardado, match="dañado"):
        guardado.cargar(1, historia)
    with pytest.raises(ErrorDeGuardado, match="dañado"):
        guardado.resumen(1)


def test_una_partida_de_otra_historia_avisa(historia, carpeta_guardado):
    guardado.guardar(1, EstadoPartida(historia))
    texto = guardado.ruta(1).read_text(encoding="utf-8").replace("p_01", "escena_borrada")
    guardado.ruta(1).write_text(texto, encoding="utf-8")
    with pytest.raises(ErrorDeGuardado, match="no cuadra"):
        guardado.cargar(1, historia)


def test_una_partida_que_esperaba_un_capitulo_sigue_cuando_ya_existe(tmp_path):
    escribir_capitulo(tmp_path, "prologo", prologo_que_continua())
    estado = EstadoPartida(cargar_historia(tmp_path))
    estado.avanzar()
    estado.elegir(estado.opciones_disponibles()[1])
    estado.elegir(estado.opciones_disponibles()[-1])
    estado.avanzar()
    assert estado.capitulo_pendiente == "capitulo_1"
    guardado.guardar(1, estado)
    assert guardado.resumen(1).capitulo == "capitulo_1"

    # Todavía no existe el capítulo: la partida carga y sigue pendiente.
    assert guardado.cargar(1, cargar_historia(tmp_path)).capitulo_pendiente == "capitulo_1"

    # Ya se escribió: la partida entra por su primera escena.
    escribir_capitulo(tmp_path, "capitulo_1", CAPITULO_UNO_DE_PRUEBA)
    cargada = guardado.cargar(1, cargar_historia(tmp_path))
    assert cargada.escena_id == "c1_01"
    assert cargada.capitulo_pendiente is None
