"""Revisa que la historia esté bien armada antes de jugarla.

El lector de historia.py ya avisa si un archivo está mal escrito. Este archivo
revisa lo que solo se nota viendo todos los capítulos juntos: caminos rotos,
escenas a las que nadie llega y cuántas decisiones llevamos.

Se corre así, desde la carpeta del proyecto:

    py -m juego.validador

También se corre solo con las pruebas (tests/test_validador.py).

Límite: revisa los caminos sin tomar en cuenta los 'requiere'. Sabe que una
escena tiene un camino que llega a ella, pero no si un jugador real junta las
estadísticas para pasar por ahí. Eso se prueba jugando.
"""

import sys
from dataclasses import dataclass, field

from juego import config
from juego.historia import ErrorDeHistoria, Requisito, cargar_historia


@dataclass
class Informe:
    """Lo que encontró el validador."""

    errores: list = field(default_factory=list)      # hay que arreglarlos
    avisos: list = field(default_factory=list)       # normales mientras falten capítulos
    decisiones: dict = field(default_factory=dict)   # capítulo -> cuántas decisiones tiene
    finales: list = field(default_factory=list)      # finales que ya existen en la historia

    @property
    def total_decisiones(self):
        return sum(self.decisiones.values())

    @property
    def sin_errores(self):
        return not self.errores


def revisar(historia):
    """Revisa una historia ya cargada y devuelve un Informe."""
    informe = Informe()
    informe.decisiones = {capitulo: 0 for capitulo in historia.capitulos}
    for escena in historia.escenas.values():
        if escena.es_decision:
            informe.decisiones[escena.capitulo] += 1
    informe.finales = sorted({e.final for e in historia.escenas.values() if e.final})

    _revisar_ids(historia, informe)
    _revisar_destinos(historia, informe)
    _revisar_opciones(historia, informe)
    _revisar_largos(historia, informe)
    _revisar_escenas_sueltas(historia, informe)
    _revisar_entradas(historia, informe)
    return informe


def _donde(escena):
    return f"{escena.capitulo}.json, escena '{escena.id}'"


def _salidas(escena):
    """Todos los lugares a los que se puede ir desde una escena.

    Devuelve pares (quién lleva ahí, destino).
    """
    salidas = [(f"la opción '{o.texto}'", o.ir_a) for o in escena.opciones]
    if escena.ir_a:
        salidas.append(("su 'ir_a'", escena.ir_a))
    return salidas


def _revisar_ids(historia, informe):
    """El id de cada escena empieza con el prefijo de su capítulo."""
    for escena in historia.escenas.values():
        prefijo = config.PREFIJOS.get(escena.capitulo)
        if prefijo and not escena.id.startswith(prefijo):
            informe.errores.append(
                f"{_donde(escena)}: el id debe empezar con '{prefijo}'."
            )


def _revisar_destinos(historia, informe):
    """Ningún 'ir_a' apunta a algo que no existe."""
    for escena in historia.escenas.values():
        for quien, destino in _salidas(escena):
            if destino in historia.escenas or destino in historia.inicios:
                continue
            if destino in config.ORDEN_CAPITULOS:
                informe.avisos.append(
                    f"{_donde(escena)}: {quien} lleva a '{destino}', "
                    f"que todavía no está escrito."
                )
            else:
                informe.errores.append(
                    f"{_donde(escena)}: {quien} lleva a '{destino}', que no existe."
                )


def _revisar_opciones(historia, informe):
    """El jugador nunca se queda sin opciones.

    Si todas las opciones de una escena piden algo, puede pasar que el jugador
    no cumpla ninguna y la partida se atore. Siempre debe haber una libre.
    """
    sin_requisito = Requisito()
    for escena in historia.escenas.values():
        if not escena.opciones:
            continue
        if all(o.requiere != sin_requisito for o in escena.opciones):
            informe.errores.append(
                f"{_donde(escena)}: todas sus opciones tienen 'requiere'. "
                f"Deja al menos una sin requisito para que el jugador no se atore."
            )


def _revisar_largos(historia, informe):
    """Los textos caben en la caja de texto y en los botones."""
    for escena in historia.escenas.values():
        if len(escena.texto) > config.MAX_LETRAS_TEXTO:
            informe.errores.append(
                f"{_donde(escena)}: el texto tiene {len(escena.texto)} letras y caben "
                f"{config.MAX_LETRAS_TEXTO}. Pártelo en dos escenas."
            )
        for opcion in escena.opciones:
            if len(opcion.texto) > config.MAX_LETRAS_OPCION:
                informe.errores.append(
                    f"{_donde(escena)}: la opción '{opcion.texto[:30]}...' tiene "
                    f"{len(opcion.texto)} letras y caben {config.MAX_LETRAS_OPCION}."
                )


def _revisar_escenas_sueltas(historia, informe):
    """A toda escena se llega desde el inicio de algún capítulo."""
    alcanzadas = set()
    pendientes = list(historia.inicios.values())
    while pendientes:
        id_escena = pendientes.pop()
        if id_escena in alcanzadas or id_escena not in historia.escenas:
            continue
        alcanzadas.add(id_escena)
        for _, destino in _salidas(historia.escenas[id_escena]):
            pendientes.append(historia.resolver(destino))

    for escena in historia.escenas.values():
        if escena.id not in alcanzadas:
            informe.errores.append(
                f"{_donde(escena)}: ninguna escena lleva a ella."
            )


def _revisar_entradas(historia, informe):
    """A cada capítulo, menos al primero, se llega desde otro capítulo."""
    con_entrada = set()
    for escena in historia.escenas.values():
        for _, destino in _salidas(escena):
            llegada = historia.escenas.get(historia.resolver(destino))
            if llegada and llegada.capitulo != escena.capitulo:
                con_entrada.add(llegada.capitulo)

    for capitulo in list(historia.capitulos)[1:]:
        if capitulo not in con_entrada:
            informe.avisos.append(
                f"{capitulo}.json: todavía ninguna escena de otro capítulo lleva a él."
            )


def texto_del_informe(informe):
    """Arma el texto que se imprime en la terminal."""
    lineas = ["Decisiones por capítulo"]
    for capitulo in config.ORDEN_CAPITULOS:
        planeadas = config.DECISIONES_PLANEADAS[capitulo]
        if capitulo in informe.decisiones:
            lineas.append(f"  {capitulo:<11} {informe.decisiones[capitulo]:>3} de {planeadas}")
        else:
            lineas.append(f"  {capitulo:<11}   - de {planeadas}  (sin escribir)")
    lineas.append(
        f"  {'Total':<11} {informe.total_decisiones:>3} de "
        f"{config.MINIMO_DE_DECISIONES} que pide el profesor"
    )

    lineas.append("")
    if informe.finales:
        lineas.append(f"Finales en la historia ({len(informe.finales)}): {', '.join(informe.finales)}")
    else:
        lineas.append("Finales en la historia: ninguno todavía")

    if informe.avisos:
        lineas.append("")
        lineas.append(f"Avisos ({len(informe.avisos)}), normales mientras falten capítulos")
        lineas.extend(f"  - {aviso}" for aviso in informe.avisos)

    lineas.append("")
    if informe.errores:
        lineas.append(f"Errores ({len(informe.errores)}), hay que arreglarlos")
        lineas.extend(f"  - {error}" for error in informe.errores)
    else:
        lineas.append("Sin errores.")
    return "\n".join(lineas)


def main():
    """Revisa la historia real. Devuelve 0 si está bien y 1 si hay errores."""
    try:
        historia = cargar_historia()
    except ErrorDeHistoria as error:
        print(f"No se pudo leer la historia: {error}")
        return 1
    informe = revisar(historia)
    print(texto_del_informe(informe))
    return 0 if informe.sin_errores else 1


if __name__ == "__main__":
    sys.exit(main())
