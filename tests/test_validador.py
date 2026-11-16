import copy

import pytest

from juego import config, validador
from juego.historia import ErrorDeHistoria, cargar_historia
from juego.logros import cargar_logros
from juego.validador import revisar, texto_del_informe
from tests.conftest import (
    CAPITULO_DE_PRUEBA,
    CAPITULO_UNO_DE_PRUEBA,
    escribir_capitulo,
    prologo_que_continua,
)
from tests.test_logros import LOGROS_DE_PRUEBA, escribir_logros


def _revisar_prologo(tmp_path, cambio):
    """Revisa el capítulo de prueba después de aplicarle un cambio."""
    datos = copy.deepcopy(CAPITULO_DE_PRUEBA)
    cambio(datos)
    escribir_capitulo(tmp_path, "prologo", datos)
    return revisar(cargar_historia(tmp_path))


def test_una_historia_bien_armada_no_tiene_errores(historia):
    informe = revisar(historia)
    assert informe.errores == []
    assert informe.avisos == []
    assert informe.sin_errores


def test_cuenta_las_decisiones_y_los_finales(historia):
    informe = revisar(historia)
    assert informe.decisiones == {"prologo": 2}
    assert informe.total_decisiones == 2
    assert informe.finales == ["final_de_prueba"]


@pytest.mark.parametrize(
    "cambio, parte_del_mensaje",
    [
        # Una opción que lleva a una escena que no existe.
        (lambda d: d["escenas"][1]["opciones"][0].update({"ir_a": "p_99"}), "'p_99', que no existe"),
        # Un 'ir_a' de escena que lleva a una escena que no existe.
        (lambda d: d["escenas"][0].update({"ir_a": "p_98"}), "'p_98', que no existe"),
        # Una escena a la que nadie llega.
        (
            lambda d: d["escenas"].append({"id": "p_suelta", "texto": "x", "ir_a": "p_fin"}),
            "'p_suelta': ninguna escena lleva a ella",
        ),
        # Una escena donde todas las opciones piden algo.
        (
            lambda d: [o.update({"requiere": {"min": {"humanidad": 60}}}) for o in d["escenas"][1]["opciones"]],
            "todas sus opciones tienen 'requiere'",
        ),
        # Un texto que no cabe en la caja.
        (lambda d: d["escenas"][0].update({"texto": "a" * 381}), "tiene 381 letras y caben 380"),
        # Una opción que no cabe en su botón.
        (lambda d: d["escenas"][1]["opciones"][0].update({"texto": "b" * 111}), "tiene 111 letras y caben 110"),
        # Un id que no empieza con el prefijo de su capítulo.
        (
            lambda d: (d["escenas"][3].update({"id": "final"}), [o.update({"ir_a": "final"}) for o in d["escenas"][2]["opciones"]]),
            "debe empezar con 'p_'",
        ),
    ],
)
def test_encuentra_los_errores(tmp_path, cambio, parte_del_mensaje):
    informe = _revisar_prologo(tmp_path, cambio)
    assert not informe.sin_errores
    assert any(parte_del_mensaje in error for error in informe.errores), informe.errores


def test_un_capitulo_sin_escribir_es_aviso_y_no_error(tmp_path):
    escribir_capitulo(tmp_path, "prologo", prologo_que_continua())
    informe = revisar(cargar_historia(tmp_path))
    assert informe.errores == []
    assert len(informe.avisos) == 1
    assert "'capitulo_1', que todavía no está escrito" in informe.avisos[0]


def test_dos_capitulos_unidos_no_dan_avisos(tmp_path):
    escribir_capitulo(tmp_path, "prologo", prologo_que_continua())
    escribir_capitulo(tmp_path, "capitulo_1", CAPITULO_UNO_DE_PRUEBA)
    informe = revisar(cargar_historia(tmp_path))
    assert informe.errores == []
    assert informe.avisos == []
    assert informe.decisiones == {"prologo": 2, "capitulo_1": 0}


def test_avisa_si_nadie_lleva_a_un_capitulo(tmp_path):
    escribir_capitulo(tmp_path, "prologo", CAPITULO_DE_PRUEBA)
    escribir_capitulo(tmp_path, "capitulo_1", CAPITULO_UNO_DE_PRUEBA)
    informe = revisar(cargar_historia(tmp_path))
    assert informe.errores == []
    assert any("capitulo_1.json: todavía ninguna escena" in aviso for aviso in informe.avisos)


def test_el_texto_del_informe_dice_cuanto_falta(historia):
    texto = texto_del_informe(revisar(historia))
    assert "prologo       2 de 10" in texto
    assert "capitulo_1    - de 40  (sin escribir)" in texto
    assert "2 de 300 que pide el profesor" in texto
    assert "Sin errores." in texto


def test_el_comando_devuelve_1_si_hay_errores(tmp_path, monkeypatch, capsys):
    datos = copy.deepcopy(CAPITULO_DE_PRUEBA)
    datos["escenas"][0]["ir_a"] = "p_98"
    escribir_capitulo(tmp_path, "prologo", datos)
    monkeypatch.setattr(config, "CARPETA_HISTORIA", tmp_path)
    assert validador.main() == 1
    assert "Errores (" in capsys.readouterr().out


def test_el_comando_devuelve_0_si_todo_esta_bien(carpeta_historia, monkeypatch, capsys):
    monkeypatch.setattr(config, "CARPETA_HISTORIA", carpeta_historia)
    assert validador.main() == 0
    assert "Sin errores." in capsys.readouterr().out


def test_lo_planeado_alcanza_para_lo_que_pide_el_profesor():
    assert set(config.DECISIONES_PLANEADAS) == set(config.ORDEN_CAPITULOS)
    assert set(config.PREFIJOS) == set(config.ORDEN_CAPITULOS)
    assert sum(config.DECISIONES_PLANEADAS.values()) >= config.MINIMO_DE_DECISIONES


def test_la_historia_real_no_tiene_errores():
    """Revisa los capítulos de verdad, los que están en historia/."""
    try:
        historia = cargar_historia()
    except ErrorDeHistoria as error:
        if "No hay ningún capítulo" in str(error):
            pytest.skip("Todavía no hay capítulos escritos.")
        raise
    informe = revisar(historia, cargar_logros())
    assert informe.errores == [],"\n".join(informe.errores)


def _logros(carpeta, lista):
    escribir_logros(carpeta, lista)
    return cargar_logros(carpeta)


def test_los_logros_bien_armados_no_dan_errores(carpeta_historia, historia):
    informe = revisar(historia, _logros(carpeta_historia, LOGROS_DE_PRUEBA))
    assert informe.errores == []
    assert informe.logros == 5
    # El pendiente no cuenta como listo.
    assert informe.logros_listos == 4
    assert any("1 logros todavía no tienen condición" in aviso for aviso in informe.avisos)
    assert "Logros: 4 listos de 5" in texto_del_informe(informe)


def test_un_logro_que_se_revisa_en_una_escena_que_no_existe_es_error(carpeta_historia, historia):
    lista = [{"id": "x", "nombre": "X", "descripcion": "x", "en": "p_99"}]
    informe = revisar(historia, _logros(carpeta_historia, lista))
    assert any("'p_99', que no existe" in error for error in informe.errores)


def test_un_logro_de_un_capitulo_sin_escribir_es_aviso(carpeta_historia, historia):
    lista = [{"id": "x", "nombre": "X", "descripcion": "x", "en": "c4_10"}]
    informe = revisar(historia, _logros(carpeta_historia, lista))
    assert informe.errores == []
    assert any("capítulo sin escribir" in aviso for aviso in informe.avisos)
    assert informe.logros_listos == 0


def test_avisa_de_las_marcas_que_nadie_deja(carpeta_historia, historia):
    lista = [{"id": "x", "nombre": "X", "descripcion": "x", "requiere": {"marcas": ["jugo_arcade"]}}]
    informe = revisar(historia, _logros(carpeta_historia, lista))
    assert informe.errores == []
    assert any("jugo_arcade" in aviso for aviso in informe.avisos)


def test_un_final_sin_logro_es_error(carpeta_historia, historia):
    lista = [{"id": "x", "nombre": "X", "descripcion": "x", "final": "la_nieve"}]
    informe = revisar(historia, _logros(carpeta_historia, lista))
    assert any("'final_de_prueba' sale en la historia pero no tiene logro" in e for e in informe.errores)
    assert any("1 logros son de finales que todavía no están escritos" in a for a in informe.avisos)
