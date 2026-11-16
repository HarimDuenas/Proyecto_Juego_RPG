from juego.ui.texto import partir_en_lineas


class FuenteDePrueba:
    """Una fuente falsa donde cada letra mide 10 de ancho."""

    def size(self, texto):
        return (len(texto) * 10, 20)


def test_un_texto_corto_queda_en_un_renglon():
    assert partir_en_lineas("Hola L", FuenteDePrueba(), 200) == ["Hola L"]


def test_parte_sin_cortar_palabras():
    lineas = partir_en_lineas("uno dos tres cuatro", FuenteDePrueba(), 80)
    assert lineas == ["uno dos", "tres", "cuatro"]


def test_ningun_renglon_se_pasa_del_ancho():
    texto = "La granja está en silencio y el cielo sigue gris desde hace años"
    for linea in partir_en_lineas(texto, FuenteDePrueba(), 150):
        assert len(linea) * 10 <= 150


def test_una_palabra_muy_larga_se_queda_sola():
    lineas = partir_en_lineas("a electroencefalograma b", FuenteDePrueba(), 60)
    assert lineas == ["a", "electroencefalograma", "b"]


def test_respeta_los_saltos_de_linea():
    assert partir_en_lineas("uno\ndos", FuenteDePrueba(), 500) == ["uno", "dos"]
