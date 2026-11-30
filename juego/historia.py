"""Lee los archivos JSON de historia/ y los convierte en escenas.

Este archivo no usa Pygame a propósito: así la historia se puede cargar y
probar sin abrir una ventana. El formato de los JSON está explicado en
docs/06-plan-y-reparto.md.
"""

import json
from dataclasses import dataclass, field
from pathlib import Path

from juego import config


class ErrorDeHistoria(Exception):
    """Un archivo de historia está mal escrito. El mensaje dice dónde."""


@dataclass(frozen=True)
class Requisito:
    """Lo que el jugador necesita para que una opción aparezca en pantalla."""

    minimos: dict = field(default_factory=dict)   # {"humanidad": 60} = 60 o más
    maximos: dict = field(default_factory=dict)   # {"rastro": 40} = 40 o menos
    marcas: tuple = ()                            # banderas que debe tener
    sin_marcas: tuple = ()                        # banderas que NO debe tener


@dataclass(frozen=True)
class Opcion:
    """Una de las respuestas que el jugador puede elegir en una escena."""

    texto: str
    ir_a: str
    efectos: dict = field(default_factory=dict)   # {"lealtad": 5, "rastro": -3}
    requiere: Requisito = field(default_factory=Requisito)
    marca: str | None = None                      # bandera que deja marcada


@dataclass(frozen=True)
class Salto:
    """Un camino de una escena con 'si': a dónde se va y qué pide para irse por ahí."""

    ir_a: str
    requiere: Requisito = field(default_factory=Requisito)
    marca: str | None = None                      # bandera que deja al tomar este camino


@dataclass(frozen=True)
class Escena:
    """Un momento de la historia: un texto y la forma en que continúa.

    Una escena continúa de una sola de estas cuatro formas:
    - opciones: el jugador elige.
    - ir_a: solo avanza a la siguiente escena.
    - si: avanza sola, pero el juego escoge el camino según cómo va la partida.
    - final: la partida termina con ese final.
    """

    id: str
    texto: str
    capitulo: str
    fondo: str | None = None
    personaje: str | None = None
    habla: str | None = None
    opciones: tuple = ()
    ir_a: str | None = None
    final: str | None = None
    saltos: tuple = ()        # los caminos de 'si', en el orden en que se revisan
    sonido: str | None = None # sonido de ambiente propio; si no tiene, se usa el del fondo

    @property
    def es_decision(self):
        """Cuenta como decisión si el jugador puede elegir entre dos o más."""
        return len(self.opciones) >= 2


@dataclass
class Historia:
    """Todas las escenas del juego, ya cargadas."""

    escenas: dict        # id de escena -> Escena
    inicio: str          # id de la primera escena del juego
    capitulos: dict      # nombre de capítulo -> título
    inicios: dict = field(default_factory=dict)   # nombre de capítulo -> id de su primera escena

    def escena(self, id_escena):
        try:
            return self.escenas[id_escena]
        except KeyError:
            raise ErrorDeHistoria(f"No existe la escena '{id_escena}'.") from None

    def resolver(self, destino):
        """Convierte un 'ir_a' en el id de la escena a la que lleva.

        Un 'ir_a' puede nombrar una escena ("p_05") o un capítulo entero
        ("capitulo_1"); en ese caso lleva a la primera escena del capítulo.
        Si el capítulo todavía no está escrito, devuelve el nombre tal cual.
        """
        return self.inicios.get(destino, destino)


def cargar_historia(carpeta=None, orden=None):
    """Carga todos los capítulos que existan en la carpeta, en orden."""
    carpeta = Path(carpeta) if carpeta else config.CARPETA_HISTORIA
    orden = orden or config.ORDEN_CAPITULOS

    escenas = {}
    capitulos = {}
    inicios = {}
    inicio = None
    for nombre in orden:
        ruta = carpeta / f"{nombre}.json"
        if not ruta.exists():
            continue
        titulo, inicio_capitulo, escenas_capitulo = cargar_capitulo(ruta)
        capitulos[nombre] = titulo
        inicios[nombre] = inicio_capitulo
        if inicio is None:
            inicio = inicio_capitulo
        for escena in escenas_capitulo:
            if escena.id in escenas:
                raise ErrorDeHistoria(
                    f"{ruta.name}: la escena '{escena.id}' está repetida "
                    f"(ya existe en el capítulo '{escenas[escena.id].capitulo}')."
                )
            escenas[escena.id] = escena

    if inicio is None:
        raise ErrorDeHistoria(f"No hay ningún capítulo en {carpeta}.")
    return Historia(escenas=escenas, inicio=inicio, capitulos=capitulos, inicios=inicios)


def cargar_capitulo(ruta):
    """Lee un archivo de capítulo. Devuelve (título, id de inicio, escenas)."""
    ruta = Path(ruta)
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ErrorDeHistoria(
            f"{ruta.name}: el JSON está mal escrito en la línea {error.lineno} ({error.msg})."
        ) from None

    nombre = ruta.stem
    for campo in ("titulo", "inicio", "escenas"):
        if campo not in datos:
            raise ErrorDeHistoria(f"{ruta.name}: falta el campo '{campo}'.")

    escenas = [_leer_escena(d, nombre, ruta.name) for d in datos["escenas"]]
    if datos["inicio"] not in {e.id for e in escenas}:
        raise ErrorDeHistoria(
            f"{ruta.name}: el inicio '{datos['inicio']}' no es una escena de este archivo."
        )
    return datos["titulo"], datos["inicio"], escenas


def _leer_escena(datos, capitulo, archivo):
    if "id" not in datos:
        raise ErrorDeHistoria(f"{archivo}: hay una escena sin 'id'.")
    donde = f"{archivo}, escena '{datos['id']}'"
    if not datos.get("texto"):
        raise ErrorDeHistoria(f"{donde}: falta el 'texto'.")

    # Debe continuar de una sola forma: opciones, ir_a, si o final.
    formas = [c for c in ("opciones", "ir_a", "si", "final") if datos.get(c)]
    if len(formas) != 1:
        raise ErrorDeHistoria(
            f"{donde}: debe tener exactamente uno de 'opciones', 'ir_a', 'si' o 'final' "
            f"(tiene: {', '.join(formas) or 'ninguno'})."
        )

    opciones = tuple(_leer_opcion(o, donde) for o in datos.get("opciones", []))
    return Escena(
        saltos=_leer_saltos(datos.get("si", []), donde),
        id=datos["id"],
        texto=datos["texto"],
        capitulo=capitulo,
        fondo=datos.get("fondo"),
        personaje=datos.get("personaje"),
        habla=datos.get("habla"),
        opciones=opciones,
        ir_a=datos.get("ir_a"),
        final=datos.get("final"),
        sonido=datos.get("sonido"),
    )


def _leer_saltos(lista, donde):
    """Lee los caminos de un 'si'.

    Se revisan en orden y se toma el primero que se cumpla. Por eso todos
    llevan 'requiere' menos el último, que es el «si no»: así la escena nunca
    se queda sin salida.
    """
    saltos = []
    for numero, datos in enumerate(lista, start=1):
        sobran = set(datos) - {"requiere", "marca", "ir_a"}
        if sobran:
            raise ErrorDeHistoria(
                f"{donde}: un camino de 'si' solo acepta requiere, marca e ir_a "
                f"(sobra: {', '.join(sorted(sobran))})."
            )
        if not datos.get("ir_a"):
            raise ErrorDeHistoria(f"{donde}: el camino {numero} de 'si' no tiene 'ir_a'.")
        es_el_ultimo = numero == len(lista)
        if es_el_ultimo and datos.get("requiere"):
            raise ErrorDeHistoria(
                f"{donde}: el último camino de 'si' va sin 'requiere'. "
                f"Es el «si no», por donde se va quien no cumplió ninguno."
            )
        if not es_el_ultimo and not datos.get("requiere"):
            raise ErrorDeHistoria(
                f"{donde}: el camino {numero} de 'si' no tiene 'requiere', "
                f"así que nunca se llegaría a los que siguen."
            )
        saltos.append(
            Salto(
                ir_a=datos["ir_a"],
                requiere=leer_requisito(datos.get("requiere", {}), donde),
                marca=datos.get("marca"),
            )
        )
    return tuple(saltos)


def _leer_opcion(datos, donde):
    for campo in ("texto", "ir_a"):
        if not datos.get(campo):
            raise ErrorDeHistoria(f"{donde}: hay una opción sin '{campo}'.")

    efectos = datos.get("efectos", {})
    _revisar_estadisticas(efectos, f"{donde}, efectos")

    return Opcion(
        texto=datos["texto"],
        ir_a=datos["ir_a"],
        efectos=dict(efectos),
        requiere=leer_requisito(datos.get("requiere", {}), donde),
        marca=datos.get("marca"),
    )


def leer_requisito(requiere, donde):
    """Convierte un 'requiere' del JSON en un Requisito.

    Lo usan las opciones de la historia y también los logros, que piden las
    cosas con el mismo formato.
    """
    desconocidos = set(requiere) - {"min", "max", "marcas", "sin_marcas"}
    if desconocidos:
        raise ErrorDeHistoria(
            f"{donde}: 'requiere' solo acepta min, max, marcas y sin_marcas "
            f"(sobra: {', '.join(sorted(desconocidos))})."
        )
    _revisar_estadisticas(requiere.get("min", {}), f"{donde}, requiere.min")
    _revisar_estadisticas(requiere.get("max", {}), f"{donde}, requiere.max")
    return Requisito(
        minimos=dict(requiere.get("min", {})),
        maximos=dict(requiere.get("max", {})),
        marcas=tuple(requiere.get("marcas", [])),
        sin_marcas=tuple(requiere.get("sin_marcas", [])),
    )


def _revisar_estadisticas(valores, donde):
    """Avisa si se escribió mal el nombre de una estadística."""
    for nombre, valor in valores.items():
        if nombre not in config.ESTADISTICAS:
            raise ErrorDeHistoria(
                f"{donde}: no existe la estadística '{nombre}'. "
                f"Las que hay son: {', '.join(config.ESTADISTICAS)}."
            )
        if not isinstance(valor, int) or isinstance(valor, bool):
            raise ErrorDeHistoria(f"{donde}: '{nombre}' debe ser un número entero.")
