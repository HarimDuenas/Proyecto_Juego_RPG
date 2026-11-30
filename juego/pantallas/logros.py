"""La pantalla de Logros: una tarjeta por cada uno de los 23.

Lo que se ve está en docs/04-pantallas.md y docs/08-logros.md. No calcula
nada: usa app.logros (la lista completa, en orden) y app.logros_desbloqueados
(los ids que el jugador ya tiene). Los que faltan salen como «????», sin
nombre ni pista.

Las tarjetas se arman una sola vez al abrir la pantalla, como la ficha de
logro, para no dibujar el texto en cada cuadro.
"""

import math

import pygame

from juego import config, recursos
from juego.ui import efectos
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

CORTE = 14
COLOR_BORDE = (40, 56, 65)
COLOR_BLOQUEADO = (74, 90, 99)
COLOR_FINAL = config.AMBAR   # los finales van en ámbar; los demás logros, en cian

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
        self.fuente_titulo = recursos.fuente_titulo(40)
        self.fuente_etiqueta = recursos.fuente_titulo(13)
        self.fuente_chica = recursos.fuente_titulo(14)
        self.fuente_frase = recursos.fuente(13)
        self.fuente_final = recursos.fuente(12)
        self.fuente_bloqueado = recursos.fuente_titulo(22)

        ids = {logro.id for logro in app.logros}
        self.desbloqueados = set(app.logros_desbloqueados) & ids
        self.tarjetas = [self._armar_tarjeta(logro) for logro in app.logros]
        self._armar_fondo()
        self._inicio = pygame.time.get_ticks()

    @property
    def cuenta(self):
        """Cuántos logros lleva el jugador y cuántos hay."""
        return len(self.desbloqueados), len(self.app.logros)

    def _armar_fondo(self):
        # El departamento de L, desenfocado y oscuro, para que resalten las tarjetas.
        fondo = recursos.imagen("fondos", "departamento_l", (config.ANCHO, config.ALTO))
        self.fondo = efectos.desenfocar(fondo)
        velo = pygame.Surface((config.ANCHO, config.ALTO), pygame.SRCALPHA)
        velo.fill((*config.COLOR_FONDO, 205))
        self.fondo.blit(velo, (0, 0))
        self.fondo.blit(efectos.vineta(fuerza=160), (0, 0))

    # --- Las tarjetas ------------------------------------------------------

    def _armar_tarjeta(self, logro):
        if logro.id not in self.desbloqueados:
            tarjeta = self._tarjeta_bloqueada()
        elif logro.es_de_final:
            tarjeta = self._tarjeta_de_final(logro)
        else:
            tarjeta = self._tarjeta_normal(logro)
        # Las esquinas cortadas, como el resto de la interfaz.
        mascara = pygame.Surface(tarjeta.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(
            mascara, (255, 255, 255, 255), efectos.puntos_cortados((0, 0, ANCHO_TARJETA, ALTO_TARJETA), CORTE)
        )
        tarjeta.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        return tarjeta

    def _tarjeta_bloqueada(self):
        tarjeta = pygame.Surface((ANCHO_TARJETA, ALTO_TARJETA), pygame.SRCALPHA)
        tarjeta.fill((12, 21, 27, 225))
        # Rayado diagonal tenue y un candado.
        for x in range(-ALTO_TARJETA, ANCHO_TARJETA, 9):
            pygame.draw.line(tarjeta, (28, 42, 50), (x, ALTO_TARJETA), (x + ALTO_TARJETA, 0))
        centro_x, centro_y = ANCHO_TARJETA // 2, ALTO_TARJETA // 2 - 10
        pygame.draw.rect(tarjeta, COLOR_BLOQUEADO, (centro_x - 12, centro_y - 2, 24, 19), border_radius=3)
        pygame.draw.arc(tarjeta, COLOR_BLOQUEADO, (centro_x - 8, centro_y - 15, 16, 22), 0, math.pi, 3)
        texto = self.fuente_bloqueado.render("????", True, COLOR_BLOQUEADO)
        tarjeta.blit(texto, texto.get_rect(center=(centro_x, centro_y + 38)))
        return tarjeta

    def _tarjeta_normal(self, logro):
        tarjeta = pygame.Surface((ANCHO_TARJETA, ALTO_TARJETA), pygame.SRCALPHA)
        tarjeta.fill((22, 38, 47, 235))
        pygame.draw.rect(tarjeta, config.COLOR_ACENTO, (0, 0, ANCHO_TARJETA, 3))
        # Insignia de rombo antes del nombre.
        pygame.draw.polygon(tarjeta, config.COLOR_ACENTO, [(20, 11), (30, 21), (20, 31), (10, 21)])
        pygame.draw.polygon(tarjeta, config.COLOR_FONDO, [(20, 16), (25, 21), (20, 26), (15, 21)])
        self._poner_nombre(tarjeta, logro.nombre, 38, 13, config.COLOR_ACENTO, ANCHO_TARJETA - 46)
        self._poner_frase(tarjeta, logro.descripcion, self.fuente_frase, y=42, maximo=4, alto=17)
        return tarjeta

    def _tarjeta_de_final(self, logro):
        """La imagen del final de fondo, oscurecida abajo para que se lea el texto."""
        tarjeta = pygame.Surface((ANCHO_TARJETA, ALTO_TARJETA), pygame.SRCALPHA)
        tarjeta.fill((22, 38, 47, 235))
        imagen = _imagen_de_final(IMAGENES_DE_FINAL.get(logro.final, "final_bloqueado"))
        if imagen is not None:
            tarjeta.blit(imagen, (0, 0))
        # El degradado va en su propia capa: pygame.draw no mezcla, reemplaza los píxeles.
        degradado = pygame.Surface((ANCHO_TARJETA, ALTO_TARJETA), pygame.SRCALPHA)
        for y in range(ALTO_TARJETA):
            alfa = int(235 * max(0, (y - 30) / (ALTO_TARJETA - 30)) ** 0.8)
            pygame.draw.line(degradado, (*config.COLOR_FONDO, alfa), (0, y), (ANCHO_TARJETA, y))
        tarjeta.blit(degradado, (0, 0))

        etiqueta = self.fuente_etiqueta.render("FINAL", True, config.COLOR_FONDO)
        ancho = etiqueta.get_width() + 18
        pygame.draw.polygon(tarjeta, COLOR_FINAL, [(0, 0), (ancho, 0), (ancho - 8, 18), (0, 18)])
        tarjeta.blit(etiqueta, (6, 1))
        self._poner_nombre(tarjeta, logro.nombre, MARGEN_TARJETA, ALTO_TARJETA - 70, COLOR_FINAL, ANCHO_TARJETA - 20)
        self._poner_frase(tarjeta, logro.descripcion, self.fuente_final, y=ALTO_TARJETA - 50, maximo=3, alto=15)
        return tarjeta

    def _poner_nombre(self, tarjeta, nombre, x, y, color, ancho):
        # Si el nombre es largo, la letra se achica hasta que quepa.
        for tamano in (15, 14, 13, 12):
            fuente = recursos.fuente(tamano, negrita=True)
            if fuente.size(nombre)[0] <= ancho:
                break
        tarjeta.blit(fuente.render(nombre, True, color), (x, y))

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
        superficie.blit(self.fondo, (0, 0))
        self._dibujar_encabezado(superficie)
        segundos = (pygame.time.get_ticks() - self._inicio) / 1000

        for indice, (logro, tarjeta) in enumerate(zip(self.app.logros, self.tarjetas)):
            # Aparecen una tras otra, subiendo un poco.
            avance = efectos.suavizar((segundos - indice * 0.03) / 0.3)
            if avance <= 0:
                continue
            fila, columna = divmod(indice, COLUMNAS)
            x = MARGEN_LADOS + columna * (ANCHO_TARJETA + SEPARACION)
            y = MARGEN_ARRIBA + fila * (ALTO_TARJETA + SEPARACION) + round(14 * (1 - avance))
            tarjeta.set_alpha(round(255 * avance))
            superficie.blit(tarjeta, (x, y))

            if logro.id not in self.desbloqueados:
                borde, grueso = COLOR_BORDE, 1
            elif logro.es_de_final:
                borde, grueso = COLOR_FINAL, 2
            else:
                borde, grueso = config.COLOR_ACENTO, 1
            pygame.draw.polygon(
                superficie, borde, efectos.puntos_cortados((x, y, ANCHO_TARJETA - 1, ALTO_TARJETA - 1), CORTE), grueso
            )

        ayuda = efectos.texto_espaciado("ESC PARA VOLVER", self.fuente_chica, config.COLOR_TEXTO_SUAVE, 3)
        superficie.blit(ayuda, ayuda.get_rect(center=(config.ANCHO // 2, config.ALTO - 30)))

    def _dibujar_encabezado(self, superficie):
        hechos, total = self.cuenta
        titulo = efectos.texto_espaciado("LOGROS", self.fuente_titulo, config.COLOR_TEXTO, 10)
        superficie.blit(titulo, (MARGEN_LADOS, 28))
        numero = self.fuente_titulo.render(str(hechos), True, config.COLOR_ACENTO)
        x = MARGEN_LADOS + titulo.get_width() + 28
        superficie.blit(numero, (x, 28))
        de = recursos.fuente_titulo(22).render(f"/ {total}", True, config.COLOR_TEXTO_SUAVE)
        superficie.blit(de, (x + numero.get_width() + 8, 44))

        # Barra de avance en cuadritos: primero los finales, en ámbar, y luego los demás.
        de_final = [logro for logro in self.app.logros if logro.es_de_final]
        finales = sum(1 for logro in de_final if logro.id in self.desbloqueados)
        x0 = config.ANCHO - MARGEN_LADOS - total * 14
        for indice in range(total):
            if indice < finales:
                color = COLOR_FINAL
            elif indice < hechos:
                color = config.COLOR_ACENTO
            else:
                color = config.COLOR_LINEA
            pygame.draw.rect(superficie, color, (x0 + indice * 14, 40, 10, 8))
        texto = f"FINALES {finales} / {len(de_final)}      OTROS {hechos - finales} / {total - len(de_final)}"
        superficie.blit(self.fuente_etiqueta.render(texto, True, config.COLOR_TEXTO_SUAVE), (x0, 58))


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
