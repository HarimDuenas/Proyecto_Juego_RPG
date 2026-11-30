"""La pantalla donde se juega la historia, tipo novela visual.

Esta pantalla solo dibuja y lee el teclado y el ratón. Qué escena toca, qué
opciones aparecen y cómo cambian las estadísticas lo decide EstadoPartida.
"""


import pygame

from juego import audio, config, recursos
from juego.ui import efectos
from juego.ui.barra_estadisticas import ALTO as ALTO_BARRA
from juego.ui.barra_estadisticas import BarraEstadisticas
from juego.ui.caja_texto import CajaTexto
from juego.ui.opciones import TECLAS_ACEPTAR, ListaOpciones

# Los personajes se piden de 600 x 900 (docs/05-assets.md) y se dibujan a este
# tamaño, centrados y pegados al borde de abajo.
TAMANO_PERSONAJE = (420, 630)

FUNDIDO_FONDO = 0.6       # segundos que tarda un lugar en dar paso al siguiente
ENTRADA_PERSONAJE = 0.45  # segundos que tarda un retrato en aparecer

# El sonido de fondo de cada lugar. Una escena puede traer su propio "sonido" en el JSON,
# que manda sobre este. Los que no son archivos de assets/audio/ se generan en audio.py.
AMBIENTES = {
    "comisaria_oficina": "lluvia",
    "departamento_l": "lluvia",
    "calle_anuncios": "ambiente_ciudad",
    "muro_del_mar": "ambiente_mar",
    "granja_exterior": "ambiente_viento",
    "granja_interior": "casa",
    "arbol_seco": "ambiente_viento",
    "arbol_seco_hoyo": "ambiente_viento",
    "basurero": "ambiente_viento",
    "vegas_desierto": "ambiente_viento",
    "escalinata_nieve": "viento_suave",
    "wallace_archivos": "ambiente_agua",
    "wallace_sala": "ambiente_agua",
    "orfanato_interior": "ambiente_fabrica",
    "orfanato_horno": "ambiente_agua",
    "guarida_movimiento": "ambiente_gente",
    "vegas_hotel": "ambiente_radio",
    "morgue": "zumbido",
    "comisaria_linea_base": "zumbido",
    "cupula_stelline": "cupula",
}


class PantallaJuego:
    def __init__(self, app, estado):
        """estado es la partida: una nueva o una que se cargó de una ranura."""
        self.app = app
        self.estado = estado
        self.caja = CajaTexto()
        self.barra = BarraEstadisticas()
        # Los botones van entre la barra y la caja de texto, pegados abajo
        # para no tapar la cara del personaje.
        self.opciones = ListaOpciones(
            (0, ALTO_BARRA, config.ANCHO, self.caja.tope - ALTO_BARRA), abajo=True
        )
        self.fuente_cierre = recursos.fuente(48, negrita=True)
        self.fuente_chica = recursos.fuente(22)

        self.cierre = None        # título del letrero de cierre, o None si se sigue jugando
        self._disponibles = []
        self._capitulo = estado.capitulo_actual
        self.tiempo = 0.0
        self._fondo = None              # el lugar que se ve ahora
        self._fondo_anterior = None     # el que se está desvaneciendo
        self._cambio_fondo = -FUNDIDO_FONDO
        self._personaje = None
        self._cambio_personaje = 0.0
        self._entrar_a_escena()

    def _entrar_a_escena(self):
        """Prepara la caja de texto para la escena en la que quedó la partida."""
        self.opciones.quitar()
        self._disponibles = []
        if self.estado.capitulo_pendiente:
            # Se guarda aquí para que, cuando el capítulo exista, la partida
            # siga desde su primera escena.
            self.cierre = "Continuará"
            self.app.guardar_partida(self.estado)
            return

        escena = self.estado.escena_actual
        if escena.capitulo != self._capitulo:
            # Guardado automático al empezar cada capítulo.
            self._capitulo = escena.capitulo
            self.app.guardar_partida(self.estado)
        self.caja.mostrar(escena.texto, escena.habla)

        if escena.fondo != self._fondo:
            # Al estrenar la pantalla no hay nada de dónde fundir.
            self._fondo_anterior = self._fondo if self._fondo else None
            self._fondo = escena.fondo
            self._cambio_fondo = self.tiempo
        audio.ambiente(escena.sonido or AMBIENTES.get(escena.fondo))
        if escena.personaje != self._personaje:
            self._personaje = escena.personaje
            self._cambio_personaje = self.tiempo

    # --- Teclado y ratón -------------------------------------------------

    def manejar_evento(self, evento):
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
            if self.cierre:
                self.app.mostrar_menu()
            else:
                self.app.pausar()
            return

        if self.cierre:
            if evento.type == pygame.KEYDOWN and evento.key in TECLAS_ACEPTAR:
                self.app.mostrar_menu()
            return

        if self.opciones.visible:
            elegida = self.opciones.manejar_evento(evento)
            if elegida is not None:
                self.estado.elegir(self._disponibles[elegida])
                self._entrar_a_escena()
                # Se revisa aquí para que el aviso salga justo al ganarlo.
                self.app.revisar_logros(self.estado)
            return

        if not self._pide_seguir(evento):
            return
        if not self.caja.completa:
            # El jugador se adelantó: se muestra de golpe el resto del texto.
            self.caja.completar()
            self._al_terminar_el_texto()
        elif self.estado.terminado:
            # La ficha del logro del final sale encima de la pantalla del final.
            self.app.revisar_logros(self.estado, al_terminar=True)
            self.app.mostrar_final(self.estado)
        else:
            self.estado.avanzar()
            self._entrar_a_escena()
            self.app.revisar_logros(self.estado)

    def _pide_seguir(self, evento):
        if evento.type == pygame.KEYDOWN:
            return evento.key in TECLAS_ACEPTAR
        return evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1

    # --- Cada cuadro -----------------------------------------------------

    def actualizar(self, dt):
        self.tiempo += dt
        if self.cierre:
            return
        estaba_completa = self.caja.completa
        self.caja.actualizar(dt)
        if self.caja.completa and not estaba_completa:
            self._al_terminar_el_texto()

    def _al_terminar_el_texto(self):
        """Cuando ya se ve todo el texto, salen las opciones si la escena tiene."""
        if self.estado.escena_actual.opciones and not self.opciones.visible:
            self._disponibles = self.estado.opciones_disponibles()
            self.opciones.poner([opcion.texto for opcion in self._disponibles])

    def dibujar(self, superficie):
        if self.estado.capitulo_pendiente:
            superficie.fill(config.COLOR_FONDO)
        else:
            self._dibujar_escena(superficie)
        if self.cierre:
            self._dibujar_cierre(superficie)

    def _dibujar_escena(self, superficie):
        escena = self.estado.escena_actual
        # Primero se borra el cuadro anterior; si no, se trasluce detrás de las
        # imágenes que tienen transparencia.
        superficie.fill(config.COLOR_FONDO)
        self._dibujar_fondo(superficie, escena.fondo)

        # Si el retrato todavía no existe no se dibuja nada, para no tapar la escena.
        if escena.personaje and recursos.existe("personajes", escena.personaje):
            personaje = recursos.imagen("personajes", escena.personaje, TAMANO_PERSONAJE)
            # Entra subiendo un poco mientras aparece.
            avance = efectos.suavizar((self.tiempo - self._cambio_personaje) / ENTRADA_PERSONAJE)
            lugar = personaje.get_rect(midbottom=(config.ANCHO // 2, config.ALTO + round(24 * (1 - avance))))
            personaje.set_alpha(round(255 * avance))
            superficie.blit(personaje, lugar)
            personaje.set_alpha(None)

        self.barra.dibujar(superficie, self.estado.estadisticas)
        self.caja.dibujar(superficie, flecha=not self.opciones.visible)
        self.opciones.dibujar(superficie)

    def _dibujar_fondo(self, superficie, nombre):
        """El lugar de la escena; si acaba de cambiar, se funde con el anterior."""
        if not nombre:
            return
        avance = efectos.suavizar((self.tiempo - self._cambio_fondo) / FUNDIDO_FONDO)
        if self._fondo_anterior and avance < 1:
            superficie.blit(recursos.imagen("fondos", self._fondo_anterior, (config.ANCHO, config.ALTO)), (0, 0))
        fondo = recursos.imagen("fondos", nombre, (config.ANCHO, config.ALTO))
        fondo.set_alpha(round(255 * avance) if self._fondo_anterior else None)
        superficie.blit(fondo, (0, 0))
        fondo.set_alpha(None)

    def _dibujar_cierre(self, superficie):
        """El letrero de 'Continuará' cuando el capítulo siguiente no está escrito."""
        velo = pygame.Surface((config.ANCHO, config.ALTO), pygame.SRCALPHA)
        velo.fill((*config.COLOR_FONDO, 225))
        superficie.blit(velo, (0, 0))
        centro_x = config.ANCHO // 2

        renglones = [
            "Hasta aquí llega lo que está escrito. Tu partida quedó guardada.",
            f"Decisiones tomadas: {self.estado.decisiones_tomadas}",
            "Enter para volver al menú",
        ]

        titulo = self.fuente_cierre.render(self.cierre, True, config.COLOR_ACENTO)
        superficie.blit(titulo, titulo.get_rect(center=(centro_x, config.ALTO // 2 - 80)))
        y = config.ALTO // 2
        for indice, renglon in enumerate(renglones):
            color = config.COLOR_TEXTO if indice < len(renglones) - 1 else config.COLOR_TEXTO_SUAVE
            texto = self.fuente_chica.render(renglon, True, color)
            superficie.blit(texto, texto.get_rect(center=(centro_x, y)))
            y += 40
