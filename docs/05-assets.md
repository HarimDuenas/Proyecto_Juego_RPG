# 05 · Assets

Los genera Enrique. Esta es la lista de lo que hace falta, con el nombre exacto que va a buscar el juego.

## Reglas

- La ventana mide **1280 × 720**.
- Los nombres van en minúsculas, sin acentos ni espacios, con guion bajo.
- Los personajes y las piezas de interfaz van en **PNG con fondo transparente**. Los fondos pueden ir en PNG o JPG.
- Todo se guarda en `assets/`, en la subcarpeta que dice cada tabla.
- **Si falta una imagen el juego no se cae.** Dibuja un recuadro gris con el nombre del archivo que esperaba. Así se puede programar y probar sin esperar los assets, y se ve de un vistazo cuáles faltan. La excepción son los retratos de los personajes: si falta uno, la escena se dibuja sin él.

Para que todo se vea del mismo juego conviene generar todas las imágenes con la misma descripción de estilo y la misma paleta. La película usa tres: gris y blanco en las granjas y la nieve, neón rosa y azul con lluvia en la ciudad, y naranja con polvo en Las Vegas.

Los personajes no tienen que parecerse a los actores. Conviene que tengan diseño propio y que se reconozcan por la ropa y el papel.

## Fondos · `assets/fondos/` · 1280 × 720

| Archivo | Lugar | Dónde se usa |
|---|---|---|
| `granja_exterior` | Granja de invernaderos, cielo gris | Prólogo, cap. 2, 7 |
| `granja_interior` | Cocina de Sapper Morton | Prólogo, cap. 2 |
| `arbol_seco` | Árbol seco junto a la granja, con la flor al pie | Prólogo, cap. 2 (vuelo de regreso) |
| `arbol_seco_hoyo` | El mismo árbol con el hoyo abierto donde estaba el baúl | Cap. 2 |
| `morgue` | Laboratorio forense de la policía | Cap. 1 |
| `comisaria_oficina` | Oficina de Joshi | Cap. 1, 3, 4, 6 |
| `comisaria_linea_base` | Cuarto blanco de la prueba de línea base | Cap. 1, 4, 7 |
| `departamento_l` | Departamento de L, chico, con una máquina arcade vieja y cartuchos en una repisa | Cap. 1, 4, 6, 7 |
| `wallace_archivos` | Archivos de Wallace Corporation | Cap. 2 |
| `wallace_sala` | Sala de Wallace, con agua y luz dorada | Cap. 7 |
| `basurero` | Basurero de las afueras | Cap. 3 |
| `orfanato_interior` | Nave del orfanato, con los niños trabajando | Cap. 3 |
| `orfanato_horno` | El cuarto de calderas viejas, donde está el caballo | Cap. 3 |
| `cupula_stelline` | La cúpula donde trabaja Ana Stelline | Cap. 4, 7 |
| `vegas_desierto` | Las Vegas en ruinas, con polvo naranja | Cap. 5, 6 |
| `vegas_hotel` | Bar del hotel abandonado | Cap. 5, 6 |
| `guarida_movimiento` | Escondite del movimiento de replicantes | Cap. 6 |
| `calle_anuncios` | Avenida con los anuncios gigantes, de noche y con lluvia | Cap. 1, 3, 4, 6, 7 |
| `muro_del_mar` | El muro del mar, de noche, con oleaje | Cap. 7 |
| `escalinata_nieve` | Escalinata de la cúpula, nevando | Cap. 7 |

## Personajes · `assets/personajes/` · 600 × 900, fondo transparente

De la cintura para arriba y de frente. Todas las expresiones de un personaje con el mismo encuadre, para que no brinque al cambiar.

Se generan sobre un fondo verde liso, sin nada verde en el personaje, y el fondo se quita con `herramientas/quitar_fondo_verde.py`, que además los deja en 600 × 900:

```
.venv\Scripts\python herramientas\quitar_fondo_verde.py imagen.jpg sapper_neutral
```

| Personaje | Archivos |
|---|---|
| Joshi | `joshi_neutral`, `joshi_enojada` |
| Joi | `joi_neutral`, `joi_sonrie`. Se ve como holograma, translúcida |
| Sapper Morton | `sapper_neutral` |
| Luv | `luv_neutral`, `luv_enojada` |
| Wallace | `wallace_neutral` |
| Deckard | `deckard_neutral`, `deckard_enojado` |
| Ana Stelline | `ana_neutral`, `ana_llora` |
| Freysa | `freysa_neutral` |
| Mariette | `mariette_neutral` |
| Mister Cotton | `cotton_neutral` |

L no lleva retrato durante el juego porque la historia se ve desde sus ojos. Solo sale en la cinemática y en las imágenes de los finales.

## Cinemática inicial · `assets/cinematica/` · 1280 × 720

Seis imágenes. Lo que dice cada personaje está en `historia/cinematica.json`.

| Archivo | Qué muestra |
|---|---|
| `intro_01` | Los Ángeles de noche, con lluvia y los anuncios gigantes |
| `intro_02` | Replicantes nuevos en fila, en Wallace Corporation |
| `intro_03` | Una caja enterrada bajo un árbol seco |
| `intro_04` | La oficina de Joshi, con L de espaldas |
| `intro_05` | El departamento de L, con la arcade encendida y Joi junto a la ventana |
| `intro_06` | Un spinner que vuela bajo sobre los invernaderos grises |

## Finales · `assets/finales/` · 1280 × 720

Una imagen por final:

`final_01_la_nieve`, `final_02_louis`, `final_03_la_cupula`, `final_04_el_milagro`, `final_05_el_nino_que_no_fue`, `final_06_la_orden_de_freysa`, `final_07_el_caballo_de_madera`, `final_08_la_granja`, `final_09_lejos_de_ella`, `final_10_constante`, `final_11_el_angel` y `final_12_fuera_del_mundo`.

La misma imagen se usa en la pantalla del final y, reducida, en la tarjeta de la pantalla de finales.

## Interfaz · `assets/ui/`

| Archivo | Tamaño | Qué es |
|---|---|---|
| `menu_fondo` | 1280 × 720 | Fondo del menú principal |
| `logo` | 800 × 300 | Título del juego, fondo transparente. Esperar a que se confirme el título |
| `caja_texto` | 1200 × 132 | Caja donde sale el diálogo. El nombre de quien habla va aparte, en una pestaña que dibuja el juego |
| `boton` y `boton_activo` | 500 × 60 | Botón normal y con el cursor encima |
| `icono_humanidad`, `icono_lealtad`, `icono_desviacion`, `icono_pistas`, `icono_rastro` | 48 × 48 | Un ícono por estadística |

## Audio · `assets/audio/`

No lo pide la lista de cotejo. Las músicas y los ambientes son de Pixabay, gratis y sin atribución, y están en OGG.

| Archivo | Dónde suena |
|---|---|
| `musica_menu` | Menú y las pantallas que se abren desde él |
| `musica_juego` | Toda la partida, del prólogo al capítulo 7, por debajo del ambiente. Sigue sonando en la pausa |
| `musica_final` | Pantalla del final |
| `lluvia` y `ambiente_*` | Un ambiente por lugar, según la tabla `AMBIENTES` de `juego/pantallas/juego.py` |

La música del juego va tenue: su máximo es el 40 % del volumen de Música de Ajustes (`TOPE_MUSICA` en `juego/audio.py`), y ese control la sigue moviendo en proporción.

Los sonidos de los botones y del logro, el zumbido de los cuartos blancos, la cocina de Sapper y la cúpula de Ana no son archivos: se generan con código en `juego/audio.py`.

## Cuenta

| Tipo | Cuántos |
|---|---|
| Fondos | 20 |
| Personajes | 15 |
| Cinemática | 6 |
| Finales | 12 |
| Interfaz | 10 |
| **Total** | **63** |

Para el prólogo jugable solo hacen falta `granja_exterior`, `granja_interior`, `arbol_seco`, `sapper_neutral` y la interfaz. Lo demás puede ir llegando por capítulo.
