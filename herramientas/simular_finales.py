"""Juega la historia por programa y dice qué tan alcanzable es cada final.

Juega 3,000 partidas al azar y, por cada final, 300 de un jugador que lo busca:
elige lo que sube las estadísticas que pide ese final y las marcas que necesita.
Las condiciones son las de docs/03-finales.md; si cambian allá, se cambian aquí.

Uso, desde la carpeta del proyecto:
    .venv\\Scripts\\python -m herramientas.simular_finales
"""

import random
from collections import Counter

from juego.estado import EstadoPartida
from juego.historia import cargar_historia

PARTIDAS_AL_AZAR = 3000
PARTIDAS_BUSCANDO = 300

# Por final: la condición de docs/03, qué estadísticas sube o baja quien lo
# busca y qué marcas prefiere.
FINALES = {
    "la_nieve": (
        lambda s, m: "sabe_quien_es" in m and s["humanidad"] >= 85,
        {"humanidad": 1, "pistas": 1}, set()),
    "louis": (
        lambda s, m: {"joshi_viva", "sabe_quien_es"} <= m and s["lealtad"] >= 90,
        {"lealtad": 1, "pistas": 1, "rastro": -1}, {"joshi_sabe"}),
    "la_cupula": (
        lambda s, m: {"sabe_quien_es", "deckard_confia"} <= m and s["humanidad"] >= 90 and s["rastro"] <= 20,
        {"humanidad": 1, "pistas": 1, "rastro": -1}, {"deckard_confia"}),
    "el_milagro": (
        lambda s, m: "guardo_evidencia" in m and s["pistas"] >= 85 and s["rastro"] <= 20,
        {"pistas": 1, "rastro": -1}, {"guardo_evidencia"}),
    "el_nino_que_no_fue": (
        lambda s, m: "callo_recuerdo" in m and s["pistas"] >= 70 and s["rastro"] >= 40,
        {"pistas": 1, "rastro": 1}, {"callo_recuerdo"}),
    "la_orden_de_freysa": (
        lambda s, m: "con_freysa" in m,
        {}, {"con_freysa"}),
    "el_caballo_de_madera": (
        lambda s, m: "deckard_desconfia" in m,
        {}, {"deckard_desconfia"}),
    "la_granja": (
        lambda s, m: {"profugo", "contra_freysa"} <= m and s["desviacion"] >= 80,
        {"desviacion": 1}, {"profugo", "contra_freysa"}),
    "lejos_de_ella": (
        lambda s, m: "deckard_confia" in m and s["rastro"] >= 40,
        {"rastro": 1}, {"deckard_confia"}),
    "constante": (
        lambda s, m: "sabe_quien_es" in m and s["lealtad"] >= 90 and s["humanidad"] <= 40 and s["desviacion"] <= 30,
        {"lealtad": 1, "humanidad": -1, "desviacion": -1, "pistas": 1}, set()),
    "el_angel": (
        lambda s, m: {"coopero_con_luv", "sabe_quien_es"} <= m and s["rastro"] >= 45 and s["humanidad"] <= 50,
        {"rastro": 1, "humanidad": -1, "pistas": 1}, {"coopero_con_luv"}),
}


def jugar(historia, final=None):
    """Juega hasta un final o hasta el primer capítulo que falte."""
    estado = EstadoPartida(historia)
    _, pesos, marcas = FINALES[final] if final else (None, {}, set())
    while not estado.capitulo_pendiente and not estado.terminado:
        opciones = estado.opciones_disponibles()
        if not opciones:
            estado.avanzar()
        elif final is None:
            estado.elegir(random.choice(opciones))
        else:
            def puntos(opcion):
                valor = sum(pesos.get(nombre, 0) * cambio for nombre, cambio in opcion.efectos.items())
                destino = historia.escenas.get(historia.resolver(opcion.ir_a))
                if opcion.marca in marcas or (destino and destino.final == final):
                    valor += 100
                return valor + random.random()   # para desempatar al azar
            estado.elegir(max(opciones, key=puntos))
    return estado


def cumple(final, estado):
    return FINALES[final][0](estado.estadisticas, estado.marcas)


if __name__ == "__main__":
    random.seed(7)
    historia = cargar_historia()
    al_azar = [jugar(historia) for _ in range(PARTIDAS_AL_AZAR)]

    hasta = Counter(p.capitulo_pendiente or "un final" for p in al_azar)
    print("Las partidas llegan hasta:", ", ".join(f"{k} ({v})" for k, v in hasta.items()))

    print(f"\nEstadísticas al terminar, {PARTIDAS_AL_AZAR} partidas al azar:")
    for nombre in al_azar[0].estadisticas:
        valores = sorted(p.estadisticas[nombre] for p in al_azar)
        mitad = valores[len(valores) // 2]
        print(f"  {nombre:<11} mínimo {valores[0]:>3} · mediana {mitad:>3} · máximo {valores[-1]:>3}")

    print(f"\nPor final: cuántas cumplen la condición al azar y cuántas buscándolo ({PARTIDAS_BUSCANDO} partidas)")
    imposibles = []
    for final in FINALES:
        azar = 100 * sum(cumple(final, p) for p in al_azar) / PARTIDAS_AL_AZAR
        buscando = [jugar(historia, final) for _ in range(PARTIDAS_BUSCANDO)]
        lo_cumplen = 100 * sum(cumple(final, p) for p in buscando) / PARTIDAS_BUSCANDO
        # Ya con el capítulo 7 escrito, también se cuenta si de verdad terminó ahí.
        llegan = [p for p in buscando if p.terminado]
        terminan = f" · terminan ahí {100 * sum(p.escena_actual.final == final for p in llegan) / len(llegan):5.1f} %" if llegan else ""
        print(f"  {final:<21} al azar {azar:5.1f} % · buscándolo {lo_cumplen:5.1f} %{terminan}")
        if lo_cumplen == 0:
            imposibles.append(final)

    if imposibles:
        print("\nNo se pueden alcanzar:", ", ".join(imposibles))
    else:
        print("\nLos 11 finales con condición se pueden alcanzar. Fuera del mundo siempre está disponible.")
