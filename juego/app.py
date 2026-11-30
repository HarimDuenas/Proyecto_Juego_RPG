"""La ventana, el bucle principal y el paso de una pantalla a otra."""

import pygame

from juego import ajustes, audio, config, guardado, logros, progreso, recursos
from juego.estado import EstadoPartida
from juego.guardado import ErrorDeGuardado
from juego.historia import ErrorDeHistoria, cargar_historia
from juego.pantallas import ranuras
from juego.pantallas.ajustes import PantallaAjustes
from juego.pantallas.cinematica import PantallaCinematica, cargar_cinematica
from juego.pantallas.final import PantallaFinal
from juego.pantallas.instrucciones import PantallaInstrucciones
from juego.pantallas.juego import PantallaJuego
from juego.pantallas.logros import PantallaLogros
from juego.pantallas.menu import PantallaMenu
from juego.pantallas.pausa import PantallaPausa
from juego.pantallas.ranuras import PantallaRanuras
from juego.ui.ficha_logro import FichaLogro
from juego.ui.texto import partir_en_lineas

DURACION_FUNDIDO = 0.35   # segundos que tarda una pantalla en dar paso a la otra


class Aplicacion:
    """Abre la ventana y repite el ciclo: leer eventos, actualizar y dibujar.

    Lo que se ve lo pone la pantalla activa (self.pantalla). Las pantallas no
    se conocen entre sí: cuando una quiere pasar a otra se lo pide a la
    aplicación con mostrar_menu(), empezar_partida(), pausar() y los demás
    métodos de la sección «Paso entre pantallas». El mapa está en
    docs/04-pantallas.md.

    Una pantalla es cualquier clase que tenga manejar_evento(evento),
    actualizar(dt) y dibujar(superficie).
    """

    def __init__(self):
        pygame.init()
        pygame.display.set_caption(config.TITULO)
        self.ajustes = ajustes.leer()
        self.pantalla_completa = self.ajustes["pantalla_completa"]
        self.ventana = self._abrir_ventana()
        audio.iniciar(self.ajustes)
        self.reloj = pygame.time.Clock()
        self.corriendo = True

        self.pantalla = None   # la pantalla que se ve en este momento
        self.partida = None    # la PantallaJuego en curso; se conserva durante la pausa
        self.ranura = None     # ranura donde se guarda la partida en curso

        # Los logros son del jugador, no de la partida: viven en progreso.json.
        self.logros = []                  # todos los que existen, en orden
        self.progreso = progreso.leer()   # los que ya desbloqueó
        self.fichas = []                  # avisos de logro que faltan por mostrar
        self._menu_visto = False

        # Al cambiar de pantalla, la anterior se desvanece encima de la nueva.
        self._dibujada = None
        self._foto = None
        self._fundido = 0.0

        # Si la historia tiene un error, en vez de cerrarse el juego lo muestra
        # en la ventana para que se pueda corregir.
        self.historia = None
        self.cinematica = []
        self.aviso = None
        try:
            self.historia = cargar_historia()
            self.logros = logros.cargar_logros()
            self.cinematica = cargar_cinematica()
        except ErrorDeHistoria as error:
            self.aviso = str(error)
        else:
            self.mostrar_menu()

    # --- Ventana -----------------------------------------------------------

    def _abrir_ventana(self):
        """Abre la ventana en el modo que toca: ventana o pantalla completa.

        El juego siempre se dibuja a 1280 x 720. Con SCALED, Pygame estira esa
        imagen hasta llenar el monitor sin deformarla (si el monitor no es
        16:9 deja franjas negras) y convierte solo la posición del ratón. Por
        eso ninguna pantalla necesita saber en qué modo está.
        """
        banderas = pygame.SCALED
        if self.pantalla_completa:
            banderas |= pygame.FULLSCREEN
        return pygame.display.set_mode((config.ANCHO, config.ALTO), banderas)

    def cambiar_pantalla_completa(self):
        """Pasa de ventana a pantalla completa, o de regreso, y lo recuerda."""
        self.pantalla_completa = not self.pantalla_completa
        self.ventana = self._abrir_ventana()
        self.ajustes["pantalla_completa"] = self.pantalla_completa
        ajustes.guardar(self.ajustes)

    # --- Paso entre pantallas ----------------------------------------------

    def mostrar_menu(self):
        self.partida = None
        self.ranura = None
        # La aparición desde negro solo se ve la primera vez que se abre el menú.
        self.pantalla = PantallaMenu(self, entrada=not self._menu_visto)
        self._menu_visto = True
        # En el menú suenan la música y la lluvia de la ciudad.
        audio.musica("musica_menu")
        audio.ambiente("lluvia")

    def mostrar_ranuras(self):
        """Elegir en qué ranura se guarda una partida nueva."""
        self.pantalla = PantallaRanuras(self, ranuras.NUEVA)

    def mostrar_cargar(self):
        """Elegir qué partida guardada se quiere seguir."""
        self.pantalla = PantallaRanuras(self, ranuras.CARGAR)

    def mostrar_ajustes(self, desde_la_pausa=False):
        """Pantalla completa y volúmenes. Se abre desde el menú o desde la pausa."""
        self.pantalla = PantallaAjustes(self, desde_la_pausa)

    def mostrar_instrucciones(self, desde_la_pausa=False):
        """Qué significa cada estadística y los controles. Se abre desde el menú o desde la pausa."""
        self.pantalla = PantallaInstrucciones(self, desde_la_pausa)

    def cambiar_volumen(self, tipo, valor):
        """Cambia un volumen, se oye al momento y se recuerda para la próxima vez."""
        audio.poner_volumen(tipo, valor)
        self.ajustes[tipo] = audio.volumenes[tipo]
        ajustes.guardar(self.ajustes)

    def mostrar_logros(self):
        """Abre la pantalla con los 23 logros y los que ya tiene el jugador."""
        self.pantalla = PantallaLogros(self)

    def mostrar_final(self, estado):
        """Muestra el final al que llegó la partida: imagen, nombre y texto."""
        self.pantalla = PantallaFinal(self, estado)
        audio.ambiente(None)
        audio.musica("musica_final")

    def empezar_partida(self, ranura):
        """Empieza una partida nueva y la deja guardada en su ranura desde ya.

        La primera vez que se juega pasa antes por la cinemática.
        """
        if self.cinematica and not self.progreso["cinematica_vista"]:
            self.ranura = ranura
            self.pantalla = PantallaCinematica(self, self.cinematica)
            audio.detener_musica()
            return
        self._jugar(ranura, EstadoPartida(self.historia))
        self.guardar_partida()

    def terminar_cinematica(self):
        """Anota que ya se vio, para que no vuelva a salir, y empieza la partida."""
        self.progreso["cinematica_vista"] = True
        progreso.guardar(self.progreso)
        self.empezar_partida(self.ranura)

    def cargar_partida(self, ranura):
        try:
            estado = guardado.cargar(ranura, self.historia)
        except ErrorDeGuardado:
            # La ranura no se pudo leer: se queda en la pantalla de cargar.
            self.mostrar_cargar()
            return
        self._jugar(ranura, estado)

    def _jugar(self, ranura, estado):
        self.ranura = ranura
        audio.detener_musica()
        self.partida = PantallaJuego(self, estado)
        self.pantalla = self.partida

    def pausar(self):
        self.pantalla = PantallaPausa(self)

    def continuar(self):
        """Cierra la pausa y vuelve a la partida donde se quedó."""
        self.pantalla = self.partida

    def guardar_partida(self, estado=None):
        """Guarda la partida en curso en su ranura."""
        guardado.guardar(self.ranura, estado or self.partida.estado)

    def salir(self):
        self.corriendo = False

    # --- Logros ------------------------------------------------------------

    @property
    def logros_desbloqueados(self):
        """Los ids de los logros que el jugador ya tiene."""
        return set(self.progreso["logros"])

    def revisar_logros(self, estado, al_terminar=False):
        """Desbloquea lo que la partida acaba de ganar y prepara sus avisos.

        La pantalla de juego lo llama después de cada elección. Con
        al_terminar=True también revisa el logro del final.
        """
        nuevos = logros.revisar(self.logros, estado, self.progreso["logros"], al_terminar)
        for logro in nuevos:
            self.progreso["logros"].append(logro.id)
            self.fichas.append(FichaLogro(logro, len(self.progreso["logros"]), len(self.logros)))
        if nuevos:
            progreso.guardar(self.progreso)

    # --- Bucle principal ---------------------------------------------------

    def ejecutar(self, max_cuadros=None):
        """Corre el juego hasta que se cierra la ventana.

        max_cuadros sirve para las pruebas: corta el bucle después de dibujar
        esa cantidad de cuadros. En el juego normal se deja en None.
        """
        cuadros = 0
        while self.corriendo:
            # Segundos desde el cuadro anterior. Las animaciones se multiplican
            # por dt para que vayan igual de rápido en cualquier computadora.
            dt = self.reloj.tick(config.FPS) / 1000
            self._manejar_eventos()
            self._actualizar(dt)
            self._dibujar()
            pygame.display.flip()

            cuadros += 1
            if max_cuadros is not None and cuadros >= max_cuadros:
                self.corriendo = False
        pygame.quit()

    def _manejar_eventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.salir()
            elif self._pide_pantalla_completa(evento):
                self.cambiar_pantalla_completa()
            elif self.fichas:
                # Con un aviso de logro en pantalla, el juego espera.
                self.fichas[0].manejar_evento(evento)
            elif self.pantalla:
                self.pantalla.manejar_evento(evento)
            elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                # Solo pasa en la pantalla de aviso, donde no hay menú para salir.
                self.salir()

    def _pide_pantalla_completa(self, evento):
        """F11 o Alt + Enter, que es lo que usan casi todos los juegos."""
        if evento.type != pygame.KEYDOWN:
            return False
        if evento.key == pygame.K_F11:
            return True
        alt = getattr(evento, "mod", 0) & pygame.KMOD_ALT
        return bool(alt) and evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER)

    def _actualizar(self, dt):
        if self._fundido > 0:
            self._fundido = max(0.0, self._fundido - dt / DURACION_FUNDIDO)
        if self.fichas:
            self.fichas[0].actualizar(dt)
            if self.fichas[0].cerrada:
                self.fichas.pop(0)
        elif self.pantalla:
            self.pantalla.actualizar(dt)

    def _dibujar(self):
        if self.pantalla is not self._dibujada:
            if self._dibujada is not None:
                self._foto = self.ventana.copy()
                self._fundido = 1.0
            self._dibujada = self.pantalla
        if self.pantalla:
            self.pantalla.dibujar(self.ventana)
        else:
            self._dibujar_aviso()
        if self._fundido > 0 and self._foto:
            self._foto.set_alpha(round(255 * self._fundido))
            self.ventana.blit(self._foto, (0, 0))
        if self.fichas:
            self.fichas[0].dibujar(self.ventana)

    def _dibujar_aviso(self):
        """Lo que se ve cuando no se pudo cargar la historia."""
        self.ventana.fill(config.COLOR_FONDO)
        centro_x = config.ANCHO // 2

        titulo = recursos.fuente(44, negrita=True).render(config.TITULO, True, config.COLOR_ACENTO)
        self.ventana.blit(titulo, titulo.get_rect(center=(centro_x, 240)))

        fuente = recursos.fuente(22)
        renglones = partir_en_lineas(self.aviso, fuente, config.ANCHO - 200)
        renglones.append("Esc para salir")
        y = 330
        for renglon in renglones:
            texto = fuente.render(renglon, True, config.COLOR_TEXTO_SUAVE)
            self.ventana.blit(texto, texto.get_rect(center=(centro_x, y)))
            y += 34
