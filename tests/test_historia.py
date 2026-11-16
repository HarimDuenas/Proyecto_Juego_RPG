import copy

import pytest

from juego.historia import ErrorDeHistoria, cargar_historia
from tests.conftest import CAPITULO_DE_PRUEBA, escribir_capitulo


def test_carga_las_escenas_y_el_inicio(historia):
    assert historia.inicio == "p_01"
    assert set(historia.escenas) == {"p_01", "p_02", "p_03", "p_fin"}
    assert historia.capitulos == {"prologo": "Capítulo de prueba"}


def test_una_escena_con_dos_o_mas_opciones_es_decision(historia):
    assert historia.escena("p_02").es_decision
    assert not historia.escena("p_01").es_decision
    assert not historia.escena("p_fin").es_decision


def test_lee_requisitos_efectos_y_marca(historia):
    opcion = historia.escena("p_02").opciones[0]
    assert opcion.efectos == {"humanidad": 10, "lealtad": -5}
    assert opcion.marca == "lo_escucho"
    guardar = historia.escena("p_03").opciones[1]
    assert guardar.requiere.marcas == ("lo_escucho",)
    assert guardar.requiere.maximos == {"lealtad": 50}


def test_se_saltan_los_capitulos_que_no_existen(carpeta_historia):
    historia = cargar_historia(carpeta_historia, orden=["prologo", "capitulo_1"])
    assert list(historia.capitulos) == ["prologo"]


def _capitulo_con(cambio):
    datos = copy.deepcopy(CAPITULO_DE_PRUEBA)
    cambio(datos)
    return datos


@pytest.mark.parametrize(
    "cambio, parte_del_mensaje",
    [
        (lambda d: d["escenas"][1]["opciones"][0]["efectos"].update({"humanidda": 5}), "humanidda"),
        (lambda d: d["escenas"][0].update({"final": "x"}), "exactamente uno"),
        (lambda d: d["escenas"][0].pop("ir_a"), "exactamente uno"),
        (lambda d: d["escenas"][0].pop("texto"), "falta el 'texto'"),
        (lambda d: d["escenas"][1]["opciones"][0].pop("ir_a"), "sin 'ir_a'"),
        (lambda d: d["escenas"][1]["opciones"][2]["requiere"].update({"minimo": {}}), "minimo"),
        (lambda d: d.update({"inicio": "no_existe"}), "no_existe"),
        (lambda d: d["escenas"].append(dict(d["escenas"][0])), "repetida"),
    ],
)
def test_avisa_donde_esta_el_error(tmp_path, cambio, parte_del_mensaje):
    escribir_capitulo(tmp_path, "prologo", _capitulo_con(cambio))
    with pytest.raises(ErrorDeHistoria, match=parte_del_mensaje):
        cargar_historia(tmp_path)


def test_avisa_si_el_json_esta_mal_escrito(tmp_path):
    (tmp_path / "prologo.json").write_text('{"titulo": "x",', encoding="utf-8")
    with pytest.raises(ErrorDeHistoria, match="mal escrito"):
        cargar_historia(tmp_path)


def test_avisa_si_no_hay_capitulos(tmp_path):
    with pytest.raises(ErrorDeHistoria, match="No hay ningún capítulo"):
        cargar_historia(tmp_path)
