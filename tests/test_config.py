"""Pruebas de las carpetas que calcula config.py."""

import importlib
import sys

from juego import config


def test_con_python_las_partidas_se_guardan_en_el_proyecto():
    assert importlib.reload(config).CARPETA_GUARDADO == config.RAIZ / "guardado"


def test_en_el_exe_las_partidas_se_guardan_junto_al_exe(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(tmp_path / "BladeRunner2049.exe"))
    try:
        importlib.reload(config)
        assert config.CARPETA_GUARDADO == tmp_path / "guardado"
        assert config.CARPETA_ASSETS == config.RAIZ / "assets"
    finally:
        # Deja config como estaba para las demás pruebas.
        monkeypatch.undo()
        importlib.reload(config)
