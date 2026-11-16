from juego import ajustes


def test_sin_archivo_se_usan_los_valores_por_defecto():
    assert ajustes.leer() == {"pantalla_completa": False}


def test_lo_que_se_guarda_se_vuelve_a_leer():
    ajustes.guardar({"pantalla_completa": True})
    assert ajustes.leer() == {"pantalla_completa": True}


def test_un_archivo_danado_no_detiene_el_juego(carpeta_guardado):
    carpeta_guardado.mkdir()
    (carpeta_guardado / "ajustes.json").write_text("{roto", encoding="utf-8")
    assert ajustes.leer() == {"pantalla_completa": False}


def test_un_valor_raro_se_ignora(carpeta_guardado):
    carpeta_guardado.mkdir()
    (carpeta_guardado / "ajustes.json").write_text('{"pantalla_completa": "tal vez"}', encoding="utf-8")
    assert ajustes.leer() == {"pantalla_completa": False}
