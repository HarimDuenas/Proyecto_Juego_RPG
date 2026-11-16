"""Ayudas para dibujar texto."""


def partir_en_lineas(texto, fuente, ancho):
    """Parte un texto en renglones que quepan en el ancho dado, sin cortar palabras.

    fuente puede ser cualquier cosa que tenga size(texto) -> (ancho, alto),
    como las fuentes de Pygame. Un salto de línea en el texto se respeta.
    """
    lineas = []
    for parrafo in texto.split("\n"):
        actual = ""
        for palabra in parrafo.split():
            prueba = f"{actual} {palabra}" if actual else palabra
            # Una palabra más ancha que el renglón se queda sola en el suyo.
            if not actual or fuente.size(prueba)[0] <= ancho:
                actual = prueba
            else:
                lineas.append(actual)
                actual = palabra
        lineas.append(actual)
    return lineas
