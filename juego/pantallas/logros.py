"""La pantalla de Logros: una tarjeta por cada uno de los 23.

Lo que se ve está en docs/04-pantallas.md y docs/08-logros.md. No calcula
nada: usa app.logros (la lista completa, en orden) y app.logros_desbloqueados
(los ids que el jugador ya tiene). Los que faltan salen como «????», sin
nombre ni pista.

Las tarjetas se arman una sola vez al abrir la pantalla, como la ficha de
logro, para no dibujar el texto en cada cuadro.
"""

import pygame

from juego import config, recursos
from juego.ui.texto import partir_en_lineas

COLUMNAS = 6
FILAS = 4
MARGEN_LADOS = 40
MARGEN_ARRIBA = 108
MARGEN_ABAJO = 66
SEPARACION = 12
MARGEN_TARJETA = 10

ANCHO_TARJETA = (config.ANCHO - 2 * MARGEN_LADOS - SEPARACION * (COLUMNAS - 1)) // COLUMNAS
ALTO_TARJETA = (
    config.ALTO - MARGEN_ARRIBA - MARGEN_ABAJO - SEPARACION * (FILAS - 1)
) // FILAS

COLOR_TARJETA = (24, 38, 46)
COLOR_TARJETA_APAGADA = (18, 30, 37)
COLOR_BORDE = (52, 68, 77)
COLOR_BLOQUEADO = (88, 102, 110)
COLOR_VELO = (8, 15, 20)

# El nombre del archivo de cada final, tal como está en docs/05-assets.md.
IMAGENES_DE_FINAL = {
    "la_nieve": "final_01_la_nieve",
    "louis": "final_02_louis",
    "la_cupula": "final_03_la_cupula",
    "el_milagro": "final_04_el_milagro",
    "el_nino_que_no_fue": "final_05_el_nino_que_no_fue",
    "la_orden_de_freysa": "final_06_la_orden_de_freysa",
    "el_caballo_de_madera": "final_07_el_caballo_de_madera",
    "la_granja": "final_08_la_granja",
    "lejos_de_ella": "final_09_lejos_de_ella",
    "constante": "final_10_constante",
    "el_angel": "final_11_el_angel",
    "fuera_del_mundo": "final_12_fuera_del_mundo",
}


class PantallaLogros:
    def __init__(self, app):
        self.app = app
        self.fuente_titulo = recursos.fuente(40, negrita=True)
        self.fuente_chica = recursos.fuente(18)
        self.fuente_nombre = recursos.fuente(16, negrita=True)
        self.fuente_frase = recursos.fuente(13)
        self.fuente_final = recursos.fuente(12)
        self.fuente_bloqueado = recursos.fuente(28, negrita=True)

        ids = {logro.id for logro in app.logros}
        self.desbloqueados = set(app.logros_desbloqueados) & ids
        self.tarjetas = [self._armar_tarjeta(logro) for logro in app.logros]

    @property
    def cuenta(self):
        """Cuántos logros lleva el jugador y cuántos hay."""
        return len(self.desbloqueados), len(self.app.logros)

    # --- Las tarjetas ------------------------------------------------------

    def _armar_tarjeta(self, logro):
        if logro.id not in self.desbloqueados:
            return self._tarjeta_bloqueada()
        if logro.es_de_final:
            return self._tarjeta_de_final(logro)
        return self._tarjeta_normal(logro)

    def _tarjeta_bloqueada(self):
        tarjeta = self._tarjeta_vacia(COLOR_TARJETA_APAGADA)
        texto = self.fuente_bloqueado.render("????", True, COLOR_BLOQUEADO)
        tarjeta.blit(texto, texto.get_rect(center=tarjeta.get_rect().center))
        return tarjeta

    def _tarjeta_normal(self, logro):
        tarjeta = self._tarjeta_vacia(COLOR_TARJETA)
        self._poner_nombre(tarjeta, logro.nombre, MARGEN_TARJETA)
        pygame.draw.line(
            tarjeta,
            COLOR_BORDE,
            (MARGEN_TARJETA, 34),
            (ANCHO_TARJETA - MARGEN_TARJETA, 34),
        )
        self._poner_frase(
            tarjeta,
            logro.descripcion,
            self.fuente_frase,
            y=42,
            maximo=4,
            alto=17,
        )
        return tarjeta

    def _tarjeta_de_final(self, logro):
        """La imagen del final de fondo, oscurecida para que se lea el texto."""
        tarjeta = self._tarjeta_vacia(COLOR_TARJETA)
        nombre_imagen = IMAGENES_DE_FINAL.get(logro.final, "final_bloqueado")
        imagen = _imagen_de_final(nombre_imagen)
        if imagen is not None:
            tarjeta.blit(imagen, (0, 0))
            velo = pygame.Surface((ANCHO_TARJETA, ALTO_TARJETA), pygame.SRCALPHA)
            velo.fill((*COLOR_VELO, 120))
            tarjeta.blit(velo, (0, 0))

            # Banda de abajo para que el nombre y la frase no se pierdan en la imagen.
            banda = pygame.Surface((ANCHO_TARJETA, 80), pygame.SRCALPHA)
            banda.fill((*COLOR_VELO, 205))
            tarjeta.blit(banda, (0, ALTO_TARJETA - 80))

        if imagen is not None:
            self._poner_nombre(tarjeta, logro.nombre, ALTO_TARJETA - 76)
            self._poner_frase(
                tarjeta,
                logro.descripcion,
                self.fuente_final,
                y=ALTO_TARJETA - 58,
                maximo=3,
                alto=15,
            )
        else:
            # Todavía no hay imagen: se ve como una tarjeta normal.
            self._poner_nombre(tarjeta, logro.nombre, MARGEN_TARJETA)
            self._poner_frase(
                tarjeta,
                logro.descripcion,
                self.fuente_frase,
                y=42,
                maximo=4,
                alto=17,
            )
        pygame.draw.rect(tarjeta, config.COLOR_ACENTO, tarjeta.get_rect(), width=1)
        return tarjeta

    def _tarjeta_vacia(self, color):
        tarjeta = pygame.Surface((ANCHO_TARJETA, ALTO_TARJETA), pygame.SRCALPHA)
        tarjeta.fill(color)
        pygame.draw.rect(tarjeta, COLOR_BORDE, tarjeta.get_rect(), width=1)
        return tarjeta

    def _poner_nombre(self, tarjeta, nombre, y):
        texto = self.fuente_nombre.render(nombre, True, config.COLOR_ACENTO)
        tarjeta.blit(texto, (MARGEN_TARJETA, y))

    def _poner_frase(self, tarjeta, frase, fuente, y, maximo, alto):
        for renglon in _renglones(frase, fuente, ANCHO_TARJETA - 2 * MARGEN_TARJETA, maximo):
            texto = fuente.render(renglon, True, config.COLOR_TEXTO)
            tarjeta.blit(texto, (MARGEN_TARJETA, y))
            y += alto

    # --- Teclado y dibujo --------------------------------------------------

    def manejar_evento(self, evento):
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
            self.app.mostrar_menu()

    def actualizar(self, dt):
        pass

    def dibujar(self, superficie):
        superficie.fill(config.COLOR_FONDO)

        hechos, total = self.cuenta
        titulo = self.fuente_titulo.render(f"Logros {hechos} / {total}", True, config.COLOR_ACENTO)
        superficie.blit(titulo, titulo.get_rect(center=(config.ANCHO // 2, 62)))

        for indice, tarjeta in enumerate(self.tarjetas):
            fila, columna = divmod(indice, COLUMNAS)
            x = MARGEN_LADOS + columna * (ANCHO_TARJETA + SEPARACION)
            y = MARGEN_ARRIBA + fila * (ALTO_TARJETA + SEPARACION)
            superficie.blit(tarjeta, (x, y))

        ayuda = self.fuente_chica.render("Esc para volver", True, config.COLOR_TEXTO_SUAVE)
        superficie.blit(ayuda, ayuda.get_rect(center=(config.ANCHO // 2, config.ALTO - 34)))


def _imagen_de_final(nombre):
    """La imagen del final, o None si todavía no existe en assets/finales/."""
    carpeta = config.CARPETA_ASSETS / "finales"
    for extension in recursos.EXTENSIONES:
        if (carpeta / f"{nombre}{extension}").exists():
            return recursos.imagen("finales", nombre, (ANCHO_TARJETA, ALTO_TARJETA))
    return None


def _renglones(texto, fuente, ancho, maximo):
    """Parte la frase en los renglones que quepan y, si sobran, corta con «…»."""
    renglones = partir_en_lineas(texto, fuente, ancho)
    if len(renglones) <= maximo:
        return renglones

    recortados = renglones[:maximo]
    ultimo = recortados[-1]
    while ultimo and fuente.size(f"{ultimo}…")[0] > ancho:
        ultimo = ultimo[:-1]
    recortados[-1] = f"{ultimo.rstrip()}…"
    return recortados
