# 09 · Explicación técnica

Este archivo explica cómo está programado el juego y dónde se ve cada cosa que pide la lista de cotejo. Cada punto lleva el archivo y la línea, para que se pueda abrir y comprobar.

## Dónde revisar cada criterio

| Criterio | Dónde se comprueba |
|---|---|
| 1.2 Código fuente completo | Carpeta `juego/` (24 archivos, unas 2,660 líneas) y `main.py` |
| 1.3 Rutas y finales | [02-arbol-de-decisiones.md](../02-arbol-de-decisiones.md) y [03-finales.md](../03-finales.md) |
| 2.1 Introducción | La cinemática de `historia/cinematica.json` y el prólogo, `historia/prologo.json` |
| 2.3 Claridad de opciones | `juego/ui/opciones.py`, líneas 49 y 91 a 94 |
| 3.1 Decisiones | `py -m juego.validador`: 341 de 300 |
| 3.2 Dos opciones o más | Ninguna decisión tiene menos de dos; se ve en cualquier capítulo de `historia/` |
| 3.3 Consecuencias | Ejemplo de la ruta de Freysa, más abajo |
| 3.4 Finales | 12 finales, en [03-finales.md](../03-finales.md) |
| 4.1 Variables de estado | `juego/estado.py`, líneas 13 a 16 |
| 4.2 if / elif / else | `juego/estado.py`, líneas 76 a 88 |
| 4.3 Selección múltiple | `juego/pantallas/menu.py`, líneas 24 a 31, y `juego/app.py`, líneas 202 a 213 |
| 4.4 Funciones | 170 funciones y 23 clases en `juego/` |
| 4.5 Ciclos | `juego/app.py`, línea 186, y `juego/estado.py`, líneas 116 a 121 |
| 4.6 Validación de datos | `juego/ui/opciones.py`, líneas 91 a 94, y `juego/guardado.py`, líneas 81 a 90 |

## Cómo está organizado

El juego se abre con `py main.py`. Ese archivo solo crea la aplicación y la pone a correr; todo lo demás está en la carpeta `juego/`.

| Archivo o carpeta | Qué hace |
|---|---|
| `main.py` | Abre el juego |
| `juego/app.py` | La ventana, el bucle principal y el paso de una pantalla a otra |
| `juego/estado.py` | La partida: en qué escena va el jugador, sus estadísticas y sus banderas |
| `juego/historia.py` | Lee los capítulos de `historia/` y revisa que estén bien escritos |
| `juego/guardado.py` | Guarda y carga las tres ranuras |
| `juego/logros.py` | Decide qué logros gana el jugador |
| `juego/validador.py` | Cuenta las decisiones y busca errores en la historia |
| `juego/pantallas/` | Una clase por pantalla: menú, ranuras, juego, pausa, cinemática, final y logros |
| `juego/ui/` | Piezas que se repiten: caja de texto, botones de opciones, barra de estadísticas |
| `historia/` | La historia completa en JSON, un archivo por capítulo |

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

## 4.1 Variables de estado

Lo que el jugador ha hecho se guarda en la clase `EstadoPartida` (`juego/estado.py`, líneas 13 a 16):

```python
self.estadisticas = dict(config.ESTADISTICAS)
self.marcas = set()
self.escena_id = historia.inicio
self.decisiones_tomadas = 0
```

`estadisticas` es un diccionario con cinco valores que van de 0 a 100: `humanidad`, `lealtad`, `desviacion`, `pistas` y `rastro`. Empiezan como dice `juego/config.py`, líneas 26 a 32. Casi cada decisión mueve uno o dos de ellos.

`marcas` es un conjunto con las banderas de las decisiones clave, como `con_freysa` o `joshi_viva`. Una vez puesta, una bandera no se borra, y sirve muchos capítulos después para decidir qué opciones aparecen.

Esas variables se usan más adelante en el método `cumple` (líneas 76 a 88), que revisa si el jugador puede ver una opción, y se escriben en el archivo de guardado con `a_datos` (líneas 18 a 25).

## 4.2 Condicionales if / elif / else

El método `cumple` (`juego/estado.py`, líneas 76 a 88) es el que decide si una opción aparece o no. Compara las estadísticas y las banderas del jugador con lo que pide la opción:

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

El juego usa `elif` encadenado para decidir qué hacer según la opción o el evento. En el menú principal (`juego/pantallas/menu.py`, líneas 24 a 31):

```python
elegida = self.opciones.manejar_evento(evento)
if elegida == JUGAR:
    self.app.mostrar_ranuras()
elif elegida == CARGAR:
    self.app.mostrar_cargar()
elif elegida == LOGROS:
    self.app.mostrar_logros()
elif elegida == SALIR:
    self.app.salir()
```

En `juego/app.py`, líneas 202 a 213, otra cadena decide a dónde va cada evento: cerrar la ventana, cambiar a pantalla completa, cerrar un aviso de logro o pasárselo a la pantalla activa. En `juego/ui/opciones.py`, líneas 84 a 94, una más separa las flechas, el Enter y las teclas de número.

## 4.4 Funciones y clases

El código tiene 170 funciones y métodos y 23 clases. `main.py` solo tiene una función de dos líneas; nada de la lógica vive en el bloque principal. Algunas de las más importantes:

| Función | Archivo y línea | Qué hace |
|---|---|---|
| `cargar_historia()` | `juego/historia.py:102` | Lee los 8 capítulos y arma la historia completa |
| `EstadoPartida.elegir()` | `juego/estado.py:94` | Aplica la opción elegida y avanza a la siguiente escena |
| `EstadoPartida.avanzar()` | `juego/estado.py:107` | Avanza cuando la escena no tiene opciones |
| `guardado.guardar()` | `juego/guardado.py:41` | Escribe la partida en su ranura |
| `guardado.cargar()` | `juego/guardado.py:50` | Lee una partida guardada |
| `logros.revisar()` | `juego/logros.py:108` | Desbloquea los logros que el jugador acaba de ganar |
| `validador.revisar()` | `juego/validador.py:46` | Revisa la historia completa y cuenta las decisiones |

Cada pantalla es una clase con los mismos tres métodos, `manejar_evento`, `actualizar` y `dibujar`. Por eso la aplicación puede cambiar de una pantalla a otra sin saber cuál es.

## 4.5 Ciclos

El bucle principal del juego está en `juego/app.py`, línea 186. Se repite unas 60 veces por segundo hasta que el jugador cierra la ventana:

```python
while self.corriendo:
    dt = self.reloj.tick(config.FPS) / 1000
    self._manejar_eventos()
    self._actualizar(dt)
    self._dibujar()
    pygame.display.flip()
```

Hay `for` en muchas partes. En `juego/estado.py`, líneas 116 a 121, uno recorre los caminos posibles de una escena y se detiene con `break` en el primero que el jugador cumple. En `juego/historia.py`, línea 111, otro carga los capítulos uno por uno.

## 4.6 Validación de datos

El jugador elige con las teclas 1 a 4, con las flechas y Enter, o con el ratón. Si presiona un número que no corresponde a ninguna opción, o una letra, el juego no hace nada y sigue esperando (`juego/ui/opciones.py`, líneas 91 a 94):

```python
elif self.numerar and evento.key in TECLAS_NUMERO:
    numero = TECLAS_NUMERO.index(evento.key)
    if numero < len(self.botones) and numero not in self.apagadas:
        return numero
```

Se comprobó con una escena de dos opciones: las teclas 3, 4, A y X no eligen nada, y la 2 elige la segunda opción. Para probarlo en el juego basta presionar 4 cuando solo hay dos opciones.

Los archivos de guardado también se validan. Si una ranura está vacía o su archivo está dañado, `_leer` (`juego/guardado.py`, líneas 81 a 90) atrapa el error con `try` y `except`, y el juego se queda en la pantalla de cargar en vez de cerrarse (`juego/app.py`, líneas 129 a 136).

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

El validador también revisa que ninguna decisión deje al jugador sin salida (`juego/validador.py`, líneas 109 a 125): en cada escena con opciones al menos una no pide nada.

**Consecuencias reales.** Un ejemplo es la decisión con Freysa en el capítulo 6 (`historia/capitulo_6.json`, línea 1106). Si el jugador acepta lo que pide, queda marcado `con_freysa`; si se niega, queda `contra_freysa`.

| | Ruta A: aceptar | Ruta B: negarse |
|---|---|---|
| Lo que pasa enseguida | Freysa asiente y lo despide sin darle la mano | La habitación se queda en silencio y Mariette mira hacia otro lado |
| Estadísticas | Humanidad baja 4, lealtad sube 4 | Humanidad sube 4, lealtad baja 4 |
| Capítulo 7 | Aparece la opción «Cumplir lo que le prometiste a Freysa» (`capitulo_7.json`, línea 921), que lleva al final La orden de Freysa | Esa opción no aparece. Se puede abrir La granja, que pide `contra_freysa` |

Las otras siete decisiones clave funcionan igual, cada una con su propia bandera.

**Finales.** Son 12 y dependen de las banderas y las estadísticas que se juntan en toda la partida. La tabla con la condición de cada uno está en [03-finales.md](../03-finales.md).

## Pruebas

El proyecto tiene 188 pruebas automáticas con `pytest`, en la carpeta `tests/`. Revisan la historia, el guardado, los logros y cada pantalla. Se corren con este comando, después de instalar lo de `requirements.txt`, que ya incluye `pytest`:

```
py -m pytest -q
```
