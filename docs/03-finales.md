# 03 · Finales

Este archivo cuenta cómo termina todo. Si quieres jugarlo sin saber, no lo leas.

Son 12 finales. Uno es el de la película y once son nuestros. Los números de las condiciones salen de jugar por programa los capítulos 1 a 6: 3,000 partidas al azar y, por cada final, un jugador que lo busca. Con estos umbrales los 12 se pueden alcanzar, y los más difíciles piden jugar con intención.

Las estadísticas y las banderas que se mencionan están explicadas en [02-arbol-de-decisiones.md](02-arbol-de-decisiones.md).

## L salva a Deckard

| # | Final | Qué pasa | Cómo se llega |
|---|---|---|---|
| 1 | **La nieve** | El final de la película, con L en el lugar de K. L lleva a Deckard con su hija y se queda afuera, en la escalinata, mientras nieva | `sabe_quien_es` y `humanidad` de 85 o más. Elige llevarlo con ella |
| 2 | **Louis** | Joshi llega al muro, saca a L y firma un reporte donde L fue retirado. Para la policía ya no existe. Deckard conoce a su hija y L empieza otra vida como Louis, el nombre que le puso Joi | `joshi_viva`, `sabe_quien_es` y `lealtad` de 90 o más. Elige pedirle ayuda a Joshi |
| 3 | **La cúpula** | L entra con Deckard. Ana reconoce en él su propio recuerdo y le explica que se lo dio a propósito, para que alguien más lo tuviera. L no era el hijo, pero no sale con las manos vacías | `sabe_quien_es`, `deckard_confia`, `humanidad` de 90 o más y `rastro` de 20 o menos. Elige entrar con él |
| 4 | **El milagro** | L publica la prueba de que una replicante dio a luz, sin decir quién es la hija. La ciudad ya no puede decir que los replicantes son objetos | `guardo_evidencia`, `pistas` de 85 o más y `rastro` de 20 o menos. Elige hacerlo público |

## L paga un precio

| # | Final | Qué pasa | Cómo se llega |
|---|---|---|---|
| 5 | **El niño que no fue** | L se entrega a Wallace haciéndose pasar por el hijo. Su recuerdo es real, así que le creen. Se lo llevan fuera del planeta y dejan de buscar; Deckard y Ana quedan libres | `callo_recuerdo`, `pistas` de 70 o más y `rastro` de 40 o más. Elige cambiarse por Deckard |
| 6 | **La orden de Freysa** | L hace lo que le pidió el movimiento: Deckard muere en el muro y el secreto queda a salvo. La niña nunca sabrá quién era su padre | `con_freysa`. Elige cumplir lo que prometió |
| 7 | **El caballo de madera** | L va tras Luv y Deckard se hunde con el vehículo. L le lleva el caballo a Ana sin decirle de quién era | `deckard_desconfia`. Elige ir primero por Luv |
| 8 | **La granja** | L no va al muro. Se sale de la ciudad y termina cultivando solo, igual que el replicante que retiró en el prólogo | `profugo`, `contra_freysa` y `desviacion` de 80 o más. Elige irse antes de llegar al muro |
| 9 | **Lejos de ella** | L salva a Deckard, pero Deckard decide no acercarse a su hija para no llevarle a Wallace hasta la puerta. Los dos la ven de lejos y se van | `deckard_confia` y `rastro` de 40 o más. Elige dejar que Deckard decida |

## L pierde

| # | Final | Qué pasa | Cómo se llega |
|---|---|---|---|
| 10 | **Constante** | L cumple la orden de Joshi y retira a la hija. Vuelve a pasar la prueba de línea base sin una sola desviación | `sabe_quien_es`, `lealtad` de 90 o más, `humanidad` de 40 o menos y `desviacion` de 30 o menos. Elige cumplir la orden |
| 11 | **El ángel** | L le entrega la hija a Wallace a cambio de la promesa de ser «el primero que nació». Wallace no cumple | `coopero_con_luv`, `sabe_quien_es`, `rastro` de 45 o más y `humanidad` de 50 o menos. Elige entregarla |
| 12 | **Fuera del mundo** | Luv gana. Se llevan a Deckard fuera del planeta y Wallace sigue buscando | Es el final por descarte: sale cuando no se cumple ningún otro |

## Qué cambió contra la propuesta anterior

- La historia ya no es la de Nico y Lena. Ahora sigue el caso de la película con un protagonista nuestro, L, así que todos los finales son nuevos.
- Siguen siendo 12. La primera propuesta tenía 9.
- Ya no se reparten por «cuántos terminan bien». Lo que se busca es que cada uno esté bien hecho y sea distinto a los demás.

## Reglas para programarlos

- Si el jugador cumple las condiciones de varios finales, se queda con el que eligió en la decisión final. Las condiciones solo deciden qué opciones le aparecen.
- Fuera del mundo siempre está disponible, así nadie se queda sin final.
- La granja es el único que se elige antes de la decisión final, al empezar el capítulo 7.
- Cada final cuenta como un logro. Se desbloquea cuando el jugador termina de leer el final y se guarda aparte de la partida, así que empezar una partida nueva no lo borra. Ver [08-logros.md](08-logros.md).
- En el JSON, la escena de cada final lleva en `final` su nombre en minúsculas, sin acentos y con guion bajo: `la_nieve`, `louis`, `la_cupula`, `el_milagro`, `el_nino_que_no_fue`, `la_orden_de_freysa`, `el_caballo_de_madera`, `la_granja`, `lejos_de_ella`, `constante`, `el_angel` y `fuera_del_mundo`.

## Lo que tiene que dar el capítulo 7

Al empezar el capítulo 7 casi todos llegan con `humanidad` y `lealtad` arriba de 80, y con `rastro` abajo de 30. Para que los umbrales de arriba sigan separando a los jugadores:

- **Rastro.** En la persecución del convoy hay decisiones de arriesgarse o de ir con cuidado. Arriesgarse sube `rastro` 2 o 4, hasta unos 10 puntos en todo el capítulo. Sin eso, El niño que no fue, Lejos de ella y El ángel quedan casi imposibles.
- **Humanidad y lealtad.** Solo cambios de 1 o 2. Con cambios de 4, casi cualquiera pasaría los umbrales de 85 y 90.
- **Desviación.** También cambios chicos, porque Constante y La granja dependen de ella.

Cuando el capítulo esté escrito se vuelve a correr la simulación para confirmar que los 12 finales se alcanzan:

```
.venv\Scripts\python -m herramientas.simular_finales
```

Si se cambia un umbral en este archivo, también se cambia en `herramientas/simular_finales.py`.
