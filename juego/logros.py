"""Los logros: cuáles hay y cuándo se desbloquean.

Se definen en historia/logros.json para poder agregar uno sin tocar código.
El formato y la lista completa están en docs/08-logros.md. No usa Pygame.

Hay cuatro clases de logro, según lo que traiga en el JSON:

- "requiere": se desbloquea en cuanto la partida cumple lo que pide. Si además
  trae "en", solo se revisa al llegar a esa escena.
- "final": se desbloquea al terminar la partida con ese final.
- "todos_los_finales": se desbloquea al tener todos los logros de final.
- "pendiente": todavía no tiene condición. Cuenta en el total, pero no se
  puede desbloquear hasta que se escriba su capítulo.
"""

import json
from dataclasses import dataclass, field
from pathlib import Path

from juego import config
from juego.historia import ErrorDeHistoria, Requisito, leer_requisito

ARCHIVO = "logros.json"
CAMPOS = {"id", "nombre", "descripcion", "requiere", "en", "final", "todos_los_finales", "pendiente"}


@dataclass(frozen=True)
class Logro:
    id: str
    nombre: str
    descripcion: str                  # la frase que se ve cuando ya se desbloqueó
    requiere: Requisito = field(default_factory=Requisito)
    en: tuple = ()                    # escenas donde se revisa; vacío = en cualquier momento
    final: str | None = None          # id del final que lo desbloquea
    todos_los_finales: bool = False
    pendiente: bool = False

    @property
    def es_de_final(self):
        return self.final is not None


def cargar_logros(carpeta=None):
    """Lee historia/logros.json. Si el archivo no existe, no hay logros."""
    ruta = Path(carpeta or config.CARPETA_HISTORIA) / ARCHIVO
    if not ruta.exists():
        return []
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ErrorDeHistoria(
            f"{ARCHIVO}: el JSON está mal escrito en la línea {error.lineno} ({error.msg})."
        ) from None
    if not isinstance(datos, dict) or not isinstance(datos.get("logros"), list):
        raise ErrorDeHistoria(f"{ARCHIVO}: debe tener una lista llamada 'logros'.")

    logros = []
    vistos = set()
    for dato in datos["logros"]:
        logro = _leer_logro(dato)
        if logro.id in vistos:
            raise ErrorDeHistoria(f"{ARCHIVO}: el logro '{logro.id}' está repetido.")
        vistos.add(logro.id)
        logros.append(logro)
    return logros


def _leer_logro(datos):
    if not datos.get("id"):
        raise ErrorDeHistoria(f"{ARCHIVO}: hay un logro sin 'id'.")
    donde = f"{ARCHIVO}, logro '{datos['id']}'"
    for campo in ("nombre", "descripcion"):
        if not datos.get(campo):
            raise ErrorDeHistoria(f"{donde}: falta '{campo}'.")
    sobran = set(datos) - CAMPOS
    if sobran:
        raise ErrorDeHistoria(f"{donde}: no se reconoce {', '.join(sorted(sobran))}.")

    # Debe ser de una sola clase. Un logro con "en" pero sin "requiere" también
    # es de condición: se gana con solo llegar a esa escena.
    clases = [c for c in ("final", "todos_los_finales", "pendiente") if datos.get(c)]
    if "requiere" in datos or "en" in datos:
        clases.insert(0, "requiere")
    if len(clases) != 1:
        raise ErrorDeHistoria(
            f"{donde}: debe tener exactamente uno de 'requiere', 'final', "
            f"'todos_los_finales' o 'pendiente' (tiene: {', '.join(clases) or 'ninguno'})."
        )
    en = datos.get("en", [])
    if isinstance(en, str):
        en = [en]
    requiere = leer_requisito(datos.get("requiere", {}), donde)
    if clases == ["requiere"] and not en and requiere == Requisito():
        raise ErrorDeHistoria(f"{donde}: no pide nada, se desbloquearía al empezar a jugar.")

    return Logro(
        id=datos["id"],
        nombre=datos["nombre"],
        descripcion=datos["descripcion"],
        requiere=requiere,
        en=tuple(en),
        final=datos.get("final"),
        todos_los_finales=bool(datos.get("todos_los_finales")),
        pendiente=bool(datos.get("pendiente")),
    )


def revisar(logros, estado, desbloqueados, al_terminar=False):
    """Devuelve los logros que la partida acaba de ganar, en el orden del archivo.

    desbloqueados son los ids que el jugador ya tenía; esos no se repiten.
    Los logros de final solo se revisan con al_terminar=True, que es cuando el
    jugador ya leyó el final completo.
    """
    ya = set(desbloqueados)
    nuevos = []
    for logro in logros:
        if logro.id in ya or logro.pendiente or logro.todos_los_finales:
            continue
        if logro.es_de_final:
            ganado = al_terminar and estado.terminado and estado.escena_actual.final == logro.final
        else:
            ganado = _cumple(logro, estado)
        if ganado:
            nuevos.append(logro)
            ya.add(logro.id)

    # Al final, porque puede depender de un logro que se ganó en esta misma revisión.
    de_final = [l.id for l in logros if l.es_de_final]
    for logro in logros:
        if logro.todos_los_finales and logro.id not in ya and de_final:
            if all(id_final in ya for id_final in de_final):
                nuevos.append(logro)
    return nuevos


def _cumple(logro, estado):
    if estado.capitulo_pendiente:
        return False
    if logro.en and estado.escena_id not in logro.en:
        return False
    return estado.cumple(logro.requiere)
