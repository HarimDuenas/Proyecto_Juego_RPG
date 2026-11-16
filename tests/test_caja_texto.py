import pytest

from juego import config, recursos
from juego.historia import ErrorDeHistoria, cargar_historia
from juego.ui import caja_texto
from juego.ui.caja_texto import CajaTexto
from juego.ui.opciones import ANCHO as ANCHO_BOTON
from juego.ui.opciones import MARGEN as MARGEN_BOTON
from juego.ui.texto import partir_en_lineas


@pytest.fixture
def caja(ventana):
    return CajaTexto()


def test_la_caja_ocupa_menos_de_la_cuarta_parte_de_la_pantalla(caja):
    assert caja.rect.height < config.ALTO / 4
    assert caja.rect.bottom <= config.ALTO


def test_los_renglones_caben_dentro_de_la_caja(caja):
    ultimo_renglon = caja.rect.y + 16 + caja_texto.RENGLONES * caja_texto.ALTO_RENGLON
    assert ultimo_renglon <= caja.rect.bottom


def test_la_pestana_del_nombre_queda_encima_de_la_caja(caja, ventana):
    assert caja.tope == caja.rect.top - caja_texto.ALTO_PESTANA
    caja.mostrar("Vi bajar el vehículo.", habla="Sapper Morton")
    caja.completar()
    caja.dibujar(ventana, flecha=True)
    caja.mostrar("La cocina está en silencio.")
    caja.dibujar(ventana)


def test_un_texto_del_largo_maximo_cabe_en_la_caja(caja):
    # Un texto normal en español que llega justo al límite de letras.
    frase = "La orden de hoy cabe en una línea: retirar a Sapper Morton, modelo Nexus 8. "
    texto = (frase * 10)[: config.MAX_LETRAS_TEXTO]
    assert len(caja.partir(texto)) <= caja_texto.RENGLONES


def _historia_real():
    try:
        return cargar_historia()
    except ErrorDeHistoria as error:
        if "No hay ningún capítulo" in str(error):
            pytest.skip("Todavía no hay capítulos escritos.")
        raise


def test_todos_los_textos_de_la_historia_caben_en_la_caja(caja):
    """El límite de letras es aproximado; esto mide cada texto con la letra de verdad."""
    largos = [
        f"{escena.capitulo}.json, escena '{escena.id}': ocupa {len(caja.partir(escena.texto))} renglones"
        for escena in _historia_real().escenas.values()
        if len(caja.partir(escena.texto)) > caja_texto.RENGLONES
    ]
    assert largos == [], "Estos textos no caben en la caja; pártelos en dos escenas:\n" + "\n".join(largos)


def test_todas_las_opciones_de_la_historia_caben_en_su_boton(ventana):
    fuente = recursos.fuente(23)
    largas = []
    for escena in _historia_real().escenas.values():
        for numero, opcion in enumerate(escena.opciones, start=1):
            renglones = partir_en_lineas(f"{numero}. {opcion.texto}", fuente, ANCHO_BOTON - 2 * MARGEN_BOTON)
            if len(renglones) > 2:
                largas.append(f"{escena.capitulo}.json, escena '{escena.id}': «{opcion.texto[:40]}...»")
    assert largas == [], "Estas opciones no caben en dos renglones:\n" + "\n".join(largas)
