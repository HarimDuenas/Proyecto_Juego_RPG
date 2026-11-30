from juego import ajustes
from juego.ajustes import POR_DEFECTO


def test_sin_archivo_se_usan_los_valores_por_defecto():
    assert ajustes.leer() == POR_DEFECTO


def test_lo_que_se_guarda_se_vuelve_a_leer():
    ajustes.guardar({**POR_DEFECTO, "pantalla_completa": True, "musica": 0.2})
    assert ajustes.leer() == {**POR_DEFECTO, "pantalla_completa": True, "musica": 0.2}


def test_un_archivo_danado_no_detiene_el_juego(carpeta_guardado):
    carpeta_guardado.mkdir()
    (carpeta_guardado / "ajustes.json").write_text("{roto", encoding="utf-8")
    assert ajustes.leer() == POR_DEFECTO


def test_un_valor_raro_se_ignora(carpeta_guardado):
    carpeta_guardado.mkdir()
    (carpeta_guardado / "ajustes.json").write_text('{"pantalla_completa": "tal vez"}', encoding="utf-8")
    assert ajustes.leer() == POR_DEFECTO
