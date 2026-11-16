import json

import pytest

from juego import logros, progreso
from juego.estado import EstadoPartida
from juego.historia import ErrorDeHistoria
from juego.logros import cargar_logros

# Logros para la historia de prueba de conftest.py.
LOGROS_DE_PRUEBA = [
    {
        "id": "escucho_y_guardo",
        "nombre": "Oídos y manos",
        "descripcion": "Lo escuchaste y luego te guardaste una prueba.",
        "requiere": {"marcas": ["lo_escucho"], "min": {"humanidad": 60}},
    },
    {
        "id": "obediente",
        "nombre": "Obediente",
        "descripcion": "Llegaste a la caja con lealtad alta.",
        "en": "p_03",
        "requiere": {"min": {"lealtad": 60}},
    },
    {
        "id": "final_de_prueba",
        "nombre": "Fin de la prueba",
        "descripcion": "Terminaste la historia de prueba.",
        "final": "final_de_prueba",
    },
    {
        "id": "todos",
        "nombre": "Todos los caminos",
        "descripcion": "Viste todos los finales.",
        "todos_los_finales": True,
    },
    {
        "id": "del_capitulo_4",
        "nombre": "Sin escribir",
        "descripcion": "Su capítulo todavía no existe.",
        "pendiente": True,
    },
]


def escribir_logros(carpeta, lista):
    (carpeta / "logros.json").write_text(
        json.dumps({"logros": lista}, ensure_ascii=False), encoding="utf-8"
    )


@pytest.fixture
def lista(carpeta_historia):
    escribir_logros(carpeta_historia, LOGROS_DE_PRUEBA)
    return cargar_logros(carpeta_historia)


def _ids(nuevos):
    return [logro.id for logro in nuevos]


def test_sin_archivo_no_hay_logros(tmp_path):
    assert cargar_logros(tmp_path) == []


def test_carga_los_logros_en_el_orden_del_archivo(lista):
    assert _ids(lista) == ["escucho_y_guardo", "obediente", "final_de_prueba", "todos", "del_capitulo_4"]
    assert lista[1].en == ("p_03",)
    assert lista[2].es_de_final
    assert lista[4].pendiente


def test_al_empezar_no_se_gana_nada(lista, historia):
    assert logros.revisar(lista, EstadoPartida(historia), []) == []


def test_un_logro_de_combinacion_sale_en_cuanto_se_cumple(lista, historia):
    estado = EstadoPartida(historia)
    estado.avanzar()
    assert logros.revisar(lista, estado, []) == []
    estado.elegir(estado.opciones_disponibles()[0])    # Escucharlo: marca y humanidad 60
    assert _ids(logros.revisar(lista, estado, [])) == ["escucho_y_guardo"]


def test_un_logro_con_en_solo_se_revisa_en_esa_escena(lista, historia):
    estado = EstadoPartida(historia)
    estado.estadisticas["lealtad"] = 90
    assert logros.revisar(lista, estado, []) == []      # todavía está en p_01
    estado.avanzar()
    estado.elegir(estado.opciones_disponibles()[1])    # Cumplir la orden: llega a p_03
    assert _ids(logros.revisar(lista, estado, [])) == ["obediente"]


def test_lo_ya_desbloqueado_no_se_repite(lista, historia):
    estado = EstadoPartida(historia)
    estado.avanzar()
    estado.elegir(estado.opciones_disponibles()[0])
    assert logros.revisar(lista, estado, ["escucho_y_guardo"]) == []


def _partida_terminada(historia):
    estado = EstadoPartida(historia)
    estado.avanzar()
    estado.elegir(estado.opciones_disponibles()[1])
    estado.elegir(estado.opciones_disponibles()[-1])
    assert estado.terminado
    return estado


def test_el_logro_del_final_espera_a_que_se_lea_el_final(lista, historia):
    estado = _partida_terminada(historia)
    ya = ["obediente"]
    assert logros.revisar(lista, estado, ya) == []
    nuevos = logros.revisar(lista, estado, ya, al_terminar=True)
    # Como solo hay un final, al verlo también cae el de todos los finales.
    assert _ids(nuevos) == ["final_de_prueba", "todos"]


def test_un_logro_pendiente_nunca_se_desbloquea(lista, historia):
    estado = _partida_terminada(historia)
    assert "del_capitulo_4" not in _ids(logros.revisar(lista, estado, [], al_terminar=True))


@pytest.mark.parametrize(
    "cambio, parte_del_mensaje",
    [
        (lambda l: l[0].pop("nombre"), "falta 'nombre'"),
        (lambda l: l[0].update({"final": "x"}), "exactamente uno"),
        (lambda l: l[4].pop("pendiente"), "exactamente uno"),
        (lambda l: l[0]["requiere"].update({"min": {"humanidda": 5}}), "humanidda"),
        (lambda l: l[0].update({"requiere": {}}), "no pide nada"),
        (lambda l: l[0].update({"premio": 5}), "premio"),
        (lambda l: l.append(dict(l[0])), "repetido"),
    ],
)
def test_avisa_si_un_logro_esta_mal_escrito(tmp_path, cambio, parte_del_mensaje):
    lista = json.loads(json.dumps(LOGROS_DE_PRUEBA))
    cambio(lista)
    escribir_logros(tmp_path, lista)
    with pytest.raises(ErrorDeHistoria, match=parte_del_mensaje):
        cargar_logros(tmp_path)


def test_el_progreso_empieza_en_cero():
    assert progreso.leer() == {"logros": [], "cinematica_vista": False}


def test_el_progreso_se_guarda_y_se_vuelve_a_leer():
    progreso.guardar({"logros": ["obediente"], "cinematica_vista": True})
    assert progreso.leer() == {"logros": ["obediente"], "cinematica_vista": True}


def test_un_progreso_danado_empieza_en_cero(carpeta_guardado):
    carpeta_guardado.mkdir()
    (carpeta_guardado / "progreso.json").write_text("{roto", encoding="utf-8")
    assert progreso.leer() == {"logros": [], "cinematica_vista": False}
