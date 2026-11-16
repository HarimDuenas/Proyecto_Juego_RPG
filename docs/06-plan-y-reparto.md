# 06 · Plan y reparto

## Con qué se hace

- **Python 3.14**
- **pygame-ce.** Es la versión de Pygame que sigue recibiendo actualizaciones. Se usa igual, con `import pygame`. El Pygame de siempre no tiene instalador para Python 3.14.
- **pytest** para las pruebas.

Cuando exista el código, todo se instala con `py -m pip install -r requirements.txt`.

## Cómo está organizado el repo

```
docs/         esta documentación
juego/        el código: motor y pantallas
historia/     la historia, un archivo JSON por capítulo
assets/       fondos, personajes, interfaz y audio
tests/        pruebas
main.py       con esto se abre el juego
```

La historia va separada del código. El motor lee los archivos de `historia/` y los muestra, así que para escribir un capítulo no se toca el código y cada quien trabaja en sus archivos sin pisar los del otro.

## Cómo se escribe una escena

Cada escena es un bloque como este dentro del JSON de su capítulo. El formato es **borrador**: se fija al terminar el prólogo y desde ahí ya no se cambia.

```json
{
  "id": "c1_oficina_03",
  "fondo": "comisaria_oficina",
  "personaje": "joshi_neutral",
  "habla": "Joshi",
  "texto": "Esto no pasó. Borra todo lo que encontraste en esa granja.",
  "opciones": [
    {
      "texto": "Borrar todo, como ordena",
      "efectos": { "lealtad": 4 },
      "ir_a": "c1_oficina_04"
    },
    {
      "texto": "Guardar una prueba sin decirle",
      "requiere": { "min": { "humanidad": 40 } },
      "efectos": { "desviacion": 3, "pistas": 2 },
      "marca": "guardo_evidencia",
      "ir_a": "c1_oficina_05"
    }
  ]
}
```

- `id` empieza con el capítulo: `p_` para el prólogo y `c1_` a `c7_` para los capítulos.
- `efectos` suma o resta a las estadísticas. Los números son chicos: casi siempre 1, y lo que sube `lealtad` le baja lo mismo a `humanidad` cuando la decisión es entre obedecer y no obedecer. La tabla está en [02-arbol-de-decisiones.md](02-arbol-de-decisiones.md), en «Cuánto mueve cada decisión».
- `requiere` hace que la opción solo aparezca si el jugador cumple lo que pide. Acepta cuatro cosas, todas opcionales: `min` (estadística de ese número o más), `max` (de ese número o menos), `marcas` (banderas que debe tener) y `sin_marcas` (banderas que no debe tener). Por ejemplo: `{ "min": { "humanidad": 60 }, "max": { "rastro": 40 }, "marcas": ["deckard_confia"] }`.
- Una escena continúa de una sola forma: con `opciones`, con `ir_a` si solo avanza, con `si` cuando el juego escoge el camino, o con `final` si ahí termina la partida. El `si` se explica abajo, en «Cuando el camino lo escoge el juego».
- Cada archivo de capítulo lleva arriba su `titulo`, el `inicio` (el `id` de su primera escena) y la lista de `escenas`.
- `marca` deja una bandera. La usan las decisiones clave y también las opciones que cuentan para un logro. Ver [08-logros.md](08-logros.md).
- `ir_a` dice a qué escena se pasa.
- Para pasar al siguiente capítulo, el `ir_a` lleva el nombre del capítulo: `"ir_a": "capitulo_1"`. El juego entra por la escena que ese capítulo tenga como `inicio`. Así nadie necesita saber los `id` del archivo del otro. Si el capítulo todavía no está escrito, el juego muestra «Continuará».
- En una escena con opciones, al menos una va sin `requiere`. Si todas piden algo, el jugador podría quedarse sin ninguna.
- El `texto` de una escena lleva **300 letras como máximo**, que es lo que cabe en los 3 renglones de la caja. Las pruebas (`py -m pytest`) revisan además que cada texto de verdad quepa. Si hace falta más, se parte en dos escenas unidas con `ir_a`. El texto de una opción lleva 110 como máximo.
- `fondo` y `personaje` llevan el nombre del archivo sin extensión, como viene en [05-assets.md](05-assets.md). Los dos son opcionales. `habla` es el nombre que sale arriba del texto; si no se pone, el texto se lee como narración.

## Cuando el camino lo escoge el juego

A veces lo que sigue no depende de lo que el jugador elige en ese momento, sino de cómo viene la partida. Para eso está `si`: la escena se lee como cualquier otra y, al avanzar, el juego revisa una lista de caminos y se va por el primero que se cumpla.

```json
{
  "id": "c6_oficina_05",
  "fondo": "comisaria_oficina",
  "texto": "Luv ya viene subiendo por el elevador.",
  "si": [
    {
      "requiere": { "marcas": ["joshi_sabe"], "max": { "rastro": 49 } },
      "marca": "joshi_viva",
      "ir_a": "c6_oficina_06a"
    },
    { "ir_a": "c6_oficina_06b" }
  ]
}
```

Ese ejemplo es la bandera `joshi_viva`: si L le dijo la verdad a Joshi y trae `rastro` menor de 50, ella alcanza a esconderse y queda marcada; si no, la historia sigue por el otro lado.

- Cada camino lleva `ir_a`. Puede llevar `requiere`, con el mismo formato que en las opciones, y `marca` si quieres dejar una bandera al pasar por ahí.
- **Se revisan en orden** y se toma el primero que se cumple. Si dos se cumplen, gana el que está más arriba.
- **El último va sin `requiere`.** Es el «si no», por donde se va quien no cumplió ninguno. Así la escena nunca se queda sin salida.
- Todos los demás sí llevan `requiere`; uno sin requisito a la mitad haría que nunca se llegara a los de abajo.
- No cuenta como decisión, porque el jugador no elige.

Sirve para las dos banderas que se marcan solas (`joshi_viva` y `sabe_quien_es`, ver [02-arbol-de-decisiones.md](02-arbol-de-decisiones.md)) y para cualquier escena que cambie según lo que pasó antes, sin tener que disfrazarla de decisión.

## El validador

Revisa la historia completa antes de jugarla. Se corre desde la carpeta del proyecto:

```
py -m juego.validador
```

También se corre solo con las pruebas (`py -m pytest`). Dice cuántas decisiones lleva cada capítulo y cuántas faltan para las 300, y separa lo que encuentra en dos:

- **Errores**, que hay que arreglar: un `ir_a` que lleva a una escena que no existe, una escena a la que nadie llega, una escena donde todas las opciones tienen `requiere`, un texto que no cabe en pantalla, o un `id` que no empieza con el prefijo de su capítulo.
- **Avisos**, que son normales mientras falten capítulos: un `ir_a` a un capítulo sin escribir, o un capítulo al que todavía no llega ningún otro.

Lo que no revisa: si un jugador de verdad junta las estadísticas para llegar a cada final. Eso se prueba jugando, en la fase 4.

## Fases

La entrega es el **lunes 30 de noviembre de 2026**. Las fechas son **propuesta** y están apretadas: son 15 días.

| Fase | Fechas | Qué se hace | Cuándo se da por terminada |
|---|---|---|---|
| 0 | 15 y 16 nov | Documentación y repo | Los dos leyeron `docs/` y están de acuerdo |
| 1 | 16 a 18 nov | Motor mínimo y prólogo | El prólogo se juega de principio a fin, aunque sea con recuadros grises |
| 2 | 19 a 22 nov | Menú, ranuras, pausa, cargar partida, finales y cinemática | Se puede guardar, cerrar, abrir y seguir donde se quedó |
| 3 | 19 a 25 nov | Capítulos 1 a 6 | El validador cuenta las decisiones y no marca errores |
| 4 | 26 y 27 nov | Capítulo 7 y todos los finales | Cada final se alcanza al menos por un camino |
| 5 | 28 y 29 nov | Assets definitivos, audio y pulido | Se juega completo en las dos computadoras |

Las fases 2 y 3 van al mismo tiempo. El 30 no se programa nada: queda de colchón.

Lo que más tiempo se lleva es escribir los capítulos: del 19 al 25 hay que escribir unas 40 decisiones por día entre los dos. Si el 22 de noviembre vamos atrasados, se recortan decisiones menores de los capítulos 5 y 6, sin bajar de las 300 que pide el profesor.

## Reparto

Así quedó repartido.

| | Enrique | Edson |
|---|---|---|
| Código | Motor: leer la historia, estadísticas, banderas, guardado y validador. Menú, ranuras, pausa, logros con su aviso y cinemática | Pantalla de Logros y pantalla del final |
| Historia | Prólogo y capítulos 1 a 3. Son 150 decisiones | Capítulos 4 a 6. Son 130 decisiones |
| Juntos | Capítulo 7 y todos los finales | |
| Logros | Escribe las condiciones en `logros.json` | Pone la `marca` en las opciones de sus capítulos que cuentan para un logro |
| Assets | Los genera todos | Avisa si a sus capítulos les falta alguno |
| Pruebas | Corre el validador antes de cada Pull Request | Juega cada capítulo terminado y anota lo que no se entiende o se rompe |
| GitHub | Trabaja en sus ramas, abre Pull Request y aprueba los de Edson | Trabaja en sus ramas, abre Pull Request y aprueba los de Enrique |

El motor va primero porque sin él no se puede probar nada de lo demás. Por eso la fase 1 la hace una sola persona y es corta.

Enrique trabaja con Claude y Edson no, así que el código quedó cargado del lado de Enrique. A Edson le tocan dos pantallas, que son código corto y separado del resto, y sus capítulos, que se escriben en JSON sin tocar el motor.

## Cómo usamos GitHub

1. Nadie trabaja directo en `main`. `main` solo recibe cambios por Pull Request.
2. Cada tarea va en su rama, con nombre `tipo/area/descripcion`. Por ejemplo `feat/historia/capitulo-4` o `fix/menu/boton-cargar`.
3. Los commits llevan el formato `tipo(area): descripción`, con la descripción en español. Por ejemplo `feat(historia): Se agregó la llegada a la cúpula de Ana Stelline`.
4. Al terminar se sube la rama y se abre el Pull Request. No se mergea hasta que el otro lo aprueba; con la aprobación, cualquiera de los dos puede mergear.
5. Antes de empezar una tarea nueva: `git checkout main` y `git pull`.

Los tipos que usamos: `feat` para algo nuevo, `fix` para un arreglo, `docs` para documentación, `test` para pruebas y `chore` para configuración.

El paso a paso, con los comandos y qué hacer cuando algo sale mal, está en [07-como-trabajamos-en-github.md](07-como-trabajamos-en-github.md).
