"""La cinemática inicial: seis imágenes que se deslizan mientras hablan los personajes.

Sale antes del prólogo, solo la primera vez que se juega (ver docs/04-pantallas.md).
El texto está en historia/cinematica.json. Al terminar, o si el jugador la
salta, le pide a la aplicación que siga con terminar_cinematica().
"""

import json
from pathlib import Path

import pygame

from juego import config, recursos
from juego.historia import ErrorDeHistoria
from juego.ui import efectos
from juego.ui.caja_texto import CajaTexto
from juego.ui.opciones import TECLAS_ACEPTAR

ARCHIVO = "cinematica.json"

SEGUNDOS_POR_IMAGEN = 9
SEGUNDOS_TITULO = 4
SEGUNDOS_FUNDIDO = 1
ALTO_FRANJA = 34          # las franjas negras de cine, arriba y abajo

# La imagen se pide un poco más grande que la ventana para que tenga por
# dónde deslizarse.
TAMANO_IMAGEN = (1380, 776)


def cargar_cinematica(carpeta=None):
    """Lee historia/cinematica.json. Si el archivo no existe, no hay cinemática."""
    ruta = Path(carpeta or config.CARPETA_HISTORIA) / ARCHIVO
    if not ruta.exists():
        return []
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ErrorDeHistoria(
            f"{ARCHIVO}: el JSON está mal escrito en la línea {error.lineno} ({error.msg})."
        ) from None
    if not isinstance(datos, dict) or not isinstance(datos.get("imagenes"), list):
        raise ErrorDeHistoria(f"{ARCHIVO}: debe tener una lista llamada 'imagenes'.")
    for numero, imagen in enumerate(datos["imagenes"], start=1):
        if not imagen.get("imagen") or not imagen.get("lineas"):
            raise ErrorDeHistoria(f"{ARCHIVO}: a la imagen {numero} le falta 'imagen' o 'lineas'.")
        for linea in imagen["lineas"]:
            if not linea.get("texto"):
                raise ErrorDeHistoria(f"{ARCHIVO}: en la imagen {numero} hay una línea sin 'texto'.")
    return datos["imagenes"]


class PantallaCinematica:
    def __init__(self, app, imagenes):
        self.app = app
        self.imagenes = imagenes
        self.caja = CajaTexto()
        self.fuente_chica = recursos.fuente_titulo(14)
        self.titulo = efectos.Titulo(
            centro_y=config.ALTO // 2 - 30, con_glitch=False, subtitulo=config.SUBTITULO_CINEMATICA
        )
        self.lluvia = efectos.Lluvia(160)
        self.vineta = efectos.vineta()
        self.tiempo = 0.0
        self.terminada = False
        self._linea = None    # (imagen, línea) que está en la caja
        self._poner_linea()

    @property
    def duracion(self):
        return len(self.imagenes) * SEGUNDOS_POR_IMAGEN + SEGUNDOS_TITULO

    @property
    def indice_imagen(self):
        """La imagen que se ve ahora, o None si ya toca el título."""
        indice = int(self.tiempo // SEGUNDOS_POR_IMAGEN)
        return indice if indice < len(self.imagenes) else None

    def _poner_linea(self):
        """Cambia el texto de la caja cuando toca la siguiente línea de diálogo."""
        indice = self.indice_imagen
        if indice is None:
            return
        lineas = self.imagenes[indice]["lineas"]
        # Las líneas de una imagen se reparten su tiempo en partes iguales.
        dentro = self.tiempo - indice * SEGUNDOS_POR_IMAGEN
        numero = min(int(dentro / (SEGUNDOS_POR_IMAGEN / len(lineas))), len(lineas) - 1)
        if self._linea != (indice, numero):
            self._linea = (indice, numero)
            self.caja.mostrar(lineas[numero]["texto"], lineas[numero].get("habla"))

    def _terminar(self):
        if not self.terminada:
            self.terminada = True
            self.app.terminar_cinematica()

    # --- Teclado ---------------------------------------------------------

    def manejar_evento(self, evento):
        if evento.type == pygame.KEYDOWN and (
            evento.key == pygame.K_ESCAPE or evento.key in TECLAS_ACEPTAR
        ):
            self._terminar()

    # --- Cada cuadro -----------------------------------------------------

    def actualizar(self, dt):
        if self.terminada:
            return
        self.tiempo += dt
        self.lluvia.actualizar(dt)
        self.titulo.actualizar(dt)
        if self.tiempo >= self.duracion:
            self._terminar()
            return
        self._poner_linea()
        self.caja.actualizar(dt)

    def dibujar(self, superficie):
        superficie.fill((0, 0, 0))
        indice = self.indice_imagen
        if indice is None:
            self._dibujar_titulo(superficie)
            return

        dentro = self.tiempo - indice * SEGUNDOS_POR_IMAGEN
        avance = dentro / SEGUNDOS_POR_IMAGEN
        if indice % 2:
            avance = 1 - avance    # una va a la izquierda y la siguiente a la derecha
        imagen = recursos.imagen("cinematica", self.imagenes[indice]["imagen"], TAMANO_IMAGEN)
        sobra_x = TAMANO_IMAGEN[0] - config.ANCHO
        sobra_y = TAMANO_IMAGEN[1] - config.ALTO
        superficie.blit(imagen, (-round(sobra_x * avance), -sobra_y // 2))
        self.lluvia.dibujar(superficie)
        superficie.blit(self.vineta, (0, 0))
        self._dibujar_franjas(superficie)
        self.caja.dibujar(superficie)

        pie = efectos.texto_espaciado("ENTER PARA SALTAR", self.fuente_chica, config.COLOR_TEXTO_SUAVE, 3)
        superficie.blit(pie, pie.get_rect(topright=(config.ANCHO - 24, 12)))

        # Cada imagen entra y sale desde negro.
        restante = SEGUNDOS_POR_IMAGEN - dentro
        self._oscurecer(superficie, max(0, 1 - min(dentro, restante) / SEGUNDOS_FUNDIDO))

    def _dibujar_franjas(self, superficie):
        """Las franjas negras de cine entran al empezar la cinemática."""
        alto = round(ALTO_FRANJA * efectos.suavizar(self.tiempo / 1.5))
        superficie.fill((0, 0, 0), (0, 0, config.ANCHO, alto))
        superficie.fill((0, 0, 0), (0, config.ALTO - alto, config.ANCHO, alto))

    def _dibujar_titulo(self, superficie):
        """El título aparece despacio y se apaga con un fundido al final."""
        dentro = self.tiempo - len(self.imagenes) * SEGUNDOS_POR_IMAGEN
        self.titulo.dibujar(superficie, efectos.suavizar(dentro / 1.2))
        restante = self.duracion - self.tiempo
        self._oscurecer(superficie, max(0, 1 - restante / SEGUNDOS_FUNDIDO))

    def _oscurecer(self, superficie, cuanto):
        """Pone negro encima de todo. cuanto va de 0 (nada) a 1 (negro total)."""
        if cuanto <= 0:
            return
        velo = pygame.Surface((config.ANCHO, config.ALTO), pygame.SRCALPHA)
        velo.fill((0, 0, 0, round(255 * min(cuanto, 1))))
        superficie.blit(velo, (0, 0))
