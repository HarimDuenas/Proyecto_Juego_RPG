# 09 · Explicación técnica

Baseline es un juego de decisiones hecho en Python con Pygame. Cada punto de la lista de cotejo lleva aquí el archivo y la línea donde se comprueba.

## Dónde está la entrega

- **Repositorio:** https://github.com/HarimDuenas/Proyecto_Juego_RPG
- **Ejecutable:** `BASELINE.exe`, en la [versión v1.0](https://github.com/HarimDuenas/Proyecto_Juego_RPG/releases/latest) del repositorio y en la carpeta `ejecutable/`. Se abre con doble clic y no necesita Python.

Lo que se entrega para revisar está en la carpeta `docs/entrega/`:

| Archivo | Qué es |
|---|---|
| `09-explicacion-tecnica.pdf` | Esta explicación, con portada |
| `09-explicacion-tecnica.md` | La misma explicación, para leerla en GitHub |
| `esquema-de-decisiones.html` | El esquema de rutas: cada capítulo y el juego completo, con sus decisiones y finales |
| `LEEME.txt` | Cómo abrir y leer el esquema |

El código está en `main.py` y en la carpeta `juego/`, y la historia en `historia/`.

## Dónde revisar cada criterio

| Criterio | Dónde se comprueba |
|---|---|
| 1.1 Acceso | El repositorio es público y el ejecutable se baja de su versión v1.0 |
| 1.2 Ejecutable y código fuente | `ejecutable/BASELINE.exe`, y el código en `main.py` y `juego/` (30 archivos, unas 4,000 líneas) |
| 1.3 Rutas y finales | `docs/entrega/esquema-de-decisiones.html`, y en texto [02-arbol-de-decisiones.md](../02-arbol-de-decisiones.md) y [03-finales.md](../03-finales.md) |
| 2.1 Introducción | La cinemática de `historia/cinematica.json`, que sale en cada partida nueva, y el prólogo, `historia/prologo.json` |
| 2.2 Coherencia | Cualquier ruta termina en uno de los 12 finales; el validador revisa que ninguna escena se quede sin salida |
| 2.3 Claridad de opciones | `juego/ui/opciones.py`, líneas 65 y 127 a 130, y la pantalla de Instrucciones, `juego/pantallas/instrucciones.py` |
| 2.4 Demostración | Esta explicación y el video de demostración |
| 3.1 Decisiones | `py -m juego.validador`: 341 de 300 |
| 3.2 Dos opciones o más | Ninguna decisión tiene menos de dos; se ve en cualquier capítulo de `historia/` y en el esquema |
| 3.3 Consecuencias | Ejemplo de la ruta de Freysa, más abajo |
| 3.4 Finales | 12 finales, en [03-finales.md](../03-finales.md) |
| 4.1 Variables de estado | `juego/estado.py`, líneas 13 a 16 |
| 4.2 if / elif / else | `juego/estado.py`, líneas 76 a 88 |
| 4.3 Selección múltiple | `juego/pantallas/menu.py`, líneas 59 a 69, y `juego/app.py`, líneas 234 a 245 |
| 4.4 Funciones | 245 funciones y métodos y 30 clases en `juego/` |
| 4.5 Ciclos | `juego/app.py`, línea 219, y `juego/estado.py`, líneas 116 a 121 |
| 4.6 Validación de datos | `juego/ui/opciones.py`, líneas 127 a 130, y `juego/guardado.py`, líneas 81 a 90 |

> **[ Pendiente: agregar dónde queda el video de demostración del 2.4 ]**

## Cómo está organizado

El juego se abre con `py main.py` o con el ejecutable. `main.py` solo crea la aplicación y la pone a correr; todo lo demás está en la carpeta `juego/`.

| Archivo o carpeta | Qué hace |
|---|---|
| `main.py` | Abre el juego |
| `juego/app.py` | La ventana, el bucle principal y el paso de una pantalla a otra |
| `juego/estado.py` | La partida: en qué escena va el jugador, sus estadísticas y sus banderas |
| `juego/historia.py` | Lee los capítulos de `historia/` y revisa que estén bien escritos |
| `juego/guardado.py` | Guarda y carga las tres ranuras |
| `juego/logros.py` | Decide qué logros gana el jugador |
| `juego/audio.py` | La música, el sonido de ambiente de cada lugar y los sonidos de los botones |
| `juego/validador.py` | Cuenta las decisiones y busca errores en la historia |
| `juego/pantallas/` | Una clase por pantalla: menú, ranuras, juego, pausa, cinemática, final, logros, ajustes e instrucciones |
| `juego/ui/` | Piezas que se repiten: caja de texto, botones de opciones, barra de estadísticas y el botón de ayuda |
| `historia/` | La historia completa en JSON, un archivo por capítulo |

Durante la partida suena una música tenue por debajo del sonido de ambiente de cada lugar. Su volumen máximo es el 40 % del de Música en Ajustes (`juego/audio.py`, línea 29), para que no tape el texto.

La historia no está escrita dentro del código. Cada capítulo es un JSON con sus escenas, y cada escena dice qué texto se ve, qué fondo y qué personaje salen, y qué opciones hay. Así se pudo escribir la historia sin tocar Python, y el mismo código sirve para los 8 capítulos.

Una escena de decisión se ve así en el JSON:

```json
{
  "id": "c6_d15",
  "fondo": "guarida_movimiento",
  "personaje": "freysa_neutral",
  "texto": "Freysa se voltea. No hay amenaza en su cara, solo una cuenta que ya hizo muchas veces.",
  "opciones": [
    { "texto": "Aceptar", "efectos": { "humanidad": -4, "lealtad": 4 }, "marca": "con_freysa", "ir_a": "c6_f01" },
    { "texto": "Negarse", "efectos": { "humanidad": 4, "lealtad": -4 }, "marca": "contra_freysa", "ir_a": "c6_g01" }
  ]
}
```

## 2.1 Introducción y 2.3 claridad de opciones

Cada partida nueva empieza con una cinemática de seis imágenes (`historia/cinematica.json`, y `juego/app.py`, líneas 143 a 154). Wallace presenta la ciudad y a los replicantes que fabrica, y después Joshi le da a L su encargo: un retiro de rutina en las afueras. Termina con el título del juego y la frase «Que comience...», y de ahí pasa al prólogo, en la granja de Sapper Morton. Cargar una partida guardada no vuelve a pasar por la cinemática, y se puede saltar con Enter o Esc.

En el juego, cada opción lleva su número adelante («1. Aceptar», `juego/ui/opciones.py`, línea 65) y se elige con ese número, con las flechas y Enter o con el ratón.

Las cinco barras de arriba eran lo que menos se entendía al probar el juego con otras personas. Por eso el menú y la pausa tienen un botón redondo con un «?» arriba a la derecha, que también se abre con la tecla I. Lleva a la pantalla de Instrucciones (`juego/pantallas/instrucciones.py`), donde cada estadística tiene su explicación con el color de su barra, junto con los controles. Una prueba revisa que ninguna estadística se quede sin explicar.

## 4.1 Variables de estado

Lo que el jugador ha hecho se guarda en la clase `EstadoPartida` (`juego/estado.py`, líneas 13 a 16):

```python
self.estadisticas = dict(config.ESTADISTICAS)
self.marcas = set()
self.escena_id = historia.inicio
self.decisiones_tomadas = 0
```

`estadisticas` es un diccionario con cinco valores que van de 0 a 100: `humanidad`, `lealtad`, `desviacion`, `pistas` y `rastro`. Empiezan como dice `juego/config.py`, líneas 37 a 43. Casi cada decisión mueve uno o dos de ellos.

`marcas` es un conjunto con las banderas de las decisiones clave, como `con_freysa` o `joshi_viva`. Una vez puesta, una bandera no se borra, y sirve muchos capítulos después para decidir qué opciones aparecen.

Esas variables se usan más adelante en el método `cumple` (líneas 76 a 88), que revisa si el jugador puede ver una opción, y se escriben en el archivo de guardado con `a_datos` (líneas 18 a 25).

## 4.2 Condicionales if / elif / else

El método `cumple` (`juego/estado.py`, líneas 76 a 88) decide si una opción aparece o no. Compara las estadísticas y las banderas del jugador con lo que pide la opción:

```python
def cumple(self, requisito):
    for nombre, minimo in requisito.minimos.items():
        if self.estadisticas[nombre] < minimo:
            return False
    for nombre, maximo in requisito.maximos.items():
        if self.estadisticas[nombre] > maximo:
            return False
    if any(marca not in self.marcas for marca in requisito.marcas):
        return False
    if any(marca in self.marcas for marca in requisito.sin_marcas):
        return False
    return True
```

Otro ejemplo está en `elegir` (líneas 94 a 105). Si la opción no está disponible, lanza un error. Si la escena es una decisión, suma una al contador, y si la opción trae bandera, la guarda.

## 4.3 Selección múltiple

El juego usa `elif` encadenado para decidir qué hacer según la opción o el evento. En el menú principal (`juego/pantallas/menu.py`, líneas 59 a 69):

```python
elegida = self.opciones.manejar_evento(evento)
if elegida == JUGAR:
    self.app.mostrar_ranuras()
elif elegida == CARGAR:
    self.app.mostrar_cargar()
elif elegida == LOGROS:
    self.app.mostrar_logros()
elif elegida == AJUSTES:
    self.app.mostrar_ajustes()
elif elegida == SALIR:
    self.app.salir()
```

En `juego/app.py`, líneas 234 a 245, otra cadena decide a dónde va cada evento: cerrar la ventana, cambiar a pantalla completa, cerrar un aviso de logro o pasárselo a la pantalla activa. En `juego/ui/opciones.py`, líneas 120 a 130, una más separa las flechas, el Enter y las teclas de número.

## 4.4 Funciones y clases

El código tiene 245 funciones y métodos y 30 clases. `main.py` solo tiene una función de dos líneas; nada de la lógica vive en el bloque principal. Algunas de las más importantes:

| Función | Archivo y línea | Qué hace |
|---|---|---|
| `cargar_historia()` | `juego/historia.py:103` | Lee los 8 capítulos y arma la historia completa |
| `EstadoPartida.elegir()` | `juego/estado.py:94` | Aplica la opción elegida y avanza a la siguiente escena |
| `EstadoPartida.avanzar()` | `juego/estado.py:107` | Avanza cuando la escena no tiene opciones |
| `guardado.guardar()` | `juego/guardado.py:41` | Escribe la partida en su ranura |
| `guardado.cargar()` | `juego/guardado.py:50` | Lee una partida guardada |
| `logros.revisar()` | `juego/logros.py:108` | Desbloquea los logros que el jugador acaba de ganar |
| `validador.revisar()` | `juego/validador.py:46` | Revisa la historia completa y cuenta las decisiones |

Cada pantalla es una clase con los mismos tres métodos, `manejar_evento`, `actualizar` y `dibujar`. Por eso la aplicación puede cambiar de una pantalla a otra sin saber cuál es.

## 4.5 Ciclos

El bucle principal del juego está en `juego/app.py`, línea 219. Se repite unas 60 veces por segundo hasta que el jugador cierra la ventana:

```python
while self.corriendo:
    dt = self.reloj.tick(config.FPS) / 1000
    self._manejar_eventos()
    self._actualizar(dt)
    self._dibujar()
    pygame.display.flip()
```

Hay `for` en muchas partes. En `juego/estado.py`, líneas 116 a 121, uno recorre los caminos posibles de una escena y se detiene con `break` en el primero que el jugador cumple. En `juego/historia.py`, línea 112, otro carga los capítulos uno por uno.

## 4.6 Validación de datos

El jugador elige con las teclas 1 a 4, con las flechas y Enter, o con el ratón. Si presiona un número que no corresponde a ninguna opción, o una letra, el juego no hace nada y sigue esperando (`juego/ui/opciones.py`, líneas 127 a 130):

```python
elif self.numerar and evento.key in TECLAS_NUMERO:
    numero = TECLAS_NUMERO.index(evento.key)
    if numero < len(self.botones) and numero not in self.apagadas:
        return numero
```

Para probarlo en el juego basta presionar 4 cuando solo hay dos opciones: no pasa nada, y la tecla 2 sí elige la segunda.

Los archivos de guardado también se validan. Si una ranura está vacía o su archivo está dañado, `_leer` (`juego/guardado.py`, líneas 81 a 90) atrapa el error con `try` y `except`, y el juego se queda en la pantalla de cargar en vez de cerrarse (`juego/app.py`, líneas 161 a 167).

## 3. Decisiones y ramificación

**Cuántas son.** El validador cuenta 341 decisiones en total, 41 más de las 300 que se piden en equipo. Se comprueba con:

```
py -m juego.validador
```

| Capítulo | Decisiones |
|---|---|
| Prólogo | 10 |
| Capítulo 1 | 40 |
| Capítulo 2 | 50 |
| Capítulo 3 | 50 |
| Capítulo 4 | 50 |
| Capítulo 5 | 30 |
| Capítulo 6 | 50 |
| Capítulo 7 | 61 |
| **Total** | **341** |

El esquema de `docs/entrega/esquema-de-decisiones.html` dibuja esas mismas decisiones, capítulo por capítulo o todas juntas, con a dónde lleva cada opción.

El validador también revisa que ninguna decisión deje al jugador sin salida (`juego/validador.py`, líneas 109 a 124): en cada escena con opciones, al menos una no pide nada.

**Consecuencias reales.** Un ejemplo es la decisión con Freysa en el capítulo 6 (`historia/capitulo_6.json`, línea 1108). Si el jugador acepta lo que pide, queda marcado `con_freysa`; si se niega, queda `contra_freysa`.

| | Ruta A: aceptar | Ruta B: negarse |
|---|---|---|
| Lo que pasa enseguida | Freysa asiente una sola vez y no le da la mano ni lo despide | La habitación se queda en silencio y Mariette mira hacia otro lado |
| Estadísticas | Humanidad baja 4, lealtad sube 4 | Humanidad sube 4, lealtad baja 4 |
| Capítulo 7 | Aparece la opción «Cumplir lo que le prometiste a Freysa» (`capitulo_7.json`, línea 920), que lleva al final La orden de Freysa | Esa opción no aparece. Se puede abrir «Tomar la carretera del norte y no volver» (línea 233), que lleva al final La granja |

Las otras siete decisiones clave funcionan igual, cada una con su propia bandera.

**Finales.** Son 12 y dependen de las banderas y las estadísticas que se juntan en toda la partida. La tabla con la condición de cada uno está en [03-finales.md](../03-finales.md).

## Pruebas

El proyecto tiene 207 pruebas automáticas con `pytest`, en la carpeta `tests/`. Revisan la historia, el guardado, los logros, el audio y cada pantalla. Se corren con este comando, después de instalar lo de `requirements.txt`, que ya incluye `pytest`:

```
py -m pytest -q
```
