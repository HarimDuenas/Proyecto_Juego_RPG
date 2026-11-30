"""La pantalla de las 3 ranuras. Sirve para dos cosas:

- "nueva": elegir en cuál ranura se guarda la partida que va a empezar.
- "cargar": elegir cuál partida guardada se quiere seguir.
"""

import pygame

from juego import config, guardado, recursos
from juego.guardado import ErrorDeGuardado
from juego.ui import efectos
from juego.ui.opciones import ListaOpciones

NUEVA = "nueva"
CARGAR = "cargar"

VACIA = "vacia"
OCUPADA = "ocupada"
DANADA = "danada"


class PantallaRanuras:
    def __init__(self, app, modo):
        self.app = app
        self.modo = modo
        self.fuente_titulo = recursos.fuente_titulo(30)
        self.fuente_chica = recursos.fuente_titulo(14)
        # La ciudad de la portada, desenfocada y oscura.
        self.fondo = efectos.desenfocar(recursos.imagen("cinematica", "intro_01", (config.ANCHO, config.ALTO)))
        velo = pygame.Surface((config.ANCHO, config.ALTO), pygame.SRCALPHA)
        velo.fill((*config.COLOR_FONDO, 200))
        self.fondo.blit(velo, (0, 0))
        self.fondo.blit(efectos.vineta(fuerza=160), (0, 0))
        self.opciones = ListaOpciones((0, 200, config.ANCHO, 440), ancho=720, numerar=False)
        self.por_reemplazar = None   # ranura que está esperando el «sí, reemplazar»
        self._mostrar_ranuras()

    def _mostrar_ranuras(self):
        self.por_reemplazar = None
        self.estados = []
        textos = []
        for ranura in guardado.RANURAS:
            estado, texto = self._leer_ranura(ranura)
            self.estados.append(estado)
            textos.append(f"Ranura {ranura}  ·  {texto}")
        textos.append("Volver")

        apagadas = set()
        if self.modo == CARGAR:
            # Solo se puede cargar una ranura que tenga una partida sana.
            apagadas = {i for i, estado in enumerate(self.estados) if estado != OCUPADA}
        self.opciones.poner(textos, apagadas)

    def _leer_ranura(self, ranura):
        try:
            resumen = guardado.resumen(ranura)
        except ErrorDeGuardado:
            return DANADA, "No se pudo leer"
        if resumen is None:
            return VACIA, "Vacía"
        capitulo = self.app.historia.capitulos.get(resumen.capitulo, "Continuará")
        return OCUPADA, f"{capitulo}  ·  {resumen.fecha_escrita}"

    @property
    def titulo(self):
        if self.por_reemplazar:
            return f"¿Reemplazar la partida de la ranura {self.por_reemplazar}?"
        if self.modo == NUEVA:
            return "¿En qué ranura se guarda la partida?"
        return "Cargar partida"

    def manejar_evento(self, evento):
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
            self._volver()
            return
        elegida = self.opciones.manejar_evento(evento)
        if elegida is None:
            return
        if self.por_reemplazar:
            if elegida == 0:
                self.app.empezar_partida(self.por_reemplazar)
            else:
                self._mostrar_ranuras()
        elif elegida == len(guardado.RANURAS):
            self._volver()
        else:
            self._elegir_ranura(guardado.RANURAS[elegida], self.estados[elegida])

    def _elegir_ranura(self, ranura, estado):
        if self.modo == CARGAR:
            self.app.cargar_partida(ranura)
        elif estado == VACIA:
            self.app.empezar_partida(ranura)
        else:
            # Ya hay algo ahí: se pregunta antes de reemplazarlo.
            self.por_reemplazar = ranura
            self.opciones.poner(["Sí, reemplazarla", "No, volver"])
            self.opciones.seleccion = 1

    def _volver(self):
        if self.por_reemplazar:
            self._mostrar_ranuras()
        else:
            self.app.mostrar_menu()

    def actualizar(self, dt):
        pass

    def dibujar(self, superficie):
        superficie.blit(self.fondo, (0, 0))
        titulo = efectos.texto_espaciado(self.titulo.upper(), self.fuente_titulo, config.COLOR_TEXTO, 4)
        superficie.blit(titulo, titulo.get_rect(center=(config.ANCHO // 2, 130)))
        self.opciones.dibujar(superficie)

        ayuda = efectos.texto_espaciado("ESC PARA VOLVER", self.fuente_chica, config.COLOR_TEXTO_SUAVE, 3)
        superficie.blit(ayuda, ayuda.get_rect(center=(config.ANCHO // 2, config.ALTO - 36)))
