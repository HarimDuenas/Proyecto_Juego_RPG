# 02 · Árbol de decisiones

## Cómo está armado

Si cada decisión abriera dos caminos que nunca se juntan, con 20 decisiones ya habría más de un millón de escenas. Por eso el árbol tiene forma de embudo:

- Cada capítulo empieza en un solo punto y termina en un solo punto.
- En medio hay ramas cortas que se abren y se vuelven a juntar.
- Lo que el jugador hizo no se pierde al juntarse las ramas. Queda guardado en **estadísticas** y **banderas**, y con eso se decide qué opciones aparecen después y qué final se abre.

Así también se respeta la película: los hechos grandes pasan siempre (el hueso, el orfanato, Las Vegas, el muro), y lo que cambia es cómo llega L a ellos.

Hay dos tipos de decisión:

| Tipo | Qué hace | Cuántas |
|---|---|---|
| **Menor** | Sube o baja una o dos estadísticas. Cambia el diálogo que sigue | Casi todas |
| **Clave** | Deja una bandera marcada y abre una rama distinta | 8 en todo el juego |

Una partida no pasa por las 341 decisiones: pasa por unas 280, porque en cada rama se queda fuera lo de las otras. Lo medimos jugando 2,000 partidas al azar; la más corta tuvo 260 y la más larga 285.

## Estadísticas

Van de 0 a 100. Cada decisión las mueve muy poco, porque una partida pasa por unas 200 decisiones y si cada una moviera mucho todas llegarían a 100 antes del capítulo 2. Cuánto se mueve cada una está en «Cuánto mueve cada decisión», más abajo.

| Estadística | Qué mide | Empieza en |
|---|---|---|
| `humanidad` | Qué tanto L se ve a sí mismo y a los demás replicantes como personas | 50 |
| `lealtad` | Qué tanto obedece a Joshi y a la policía | 50 |
| `desviacion` | Qué tan lejos está de su línea base. Si sube mucho, la policía lo nota | 0 |
| `pistas` | Cuánto ha averiguado sobre el hijo de la replicante | 0 |
| `rastro` | Cuánto sabe Wallace de lo que L va encontrando. Sube cuando L coopera con Luv o no se cuida | 0 |

`rastro` es la que decide qué tan preparada llega Luv al final. Con `rastro` bajo L tiene más opciones en el muro.

### Cuánto mueve cada decisión

| Estadística | Lo normal | Un momento fuerte | Una decisión clave |
|---|---|---|---|
| `humanidad` y `lealtad` | 1 | 2 | 4 |
| `desviacion` y `pistas` | 1 | 2 | 3 |
| `rastro` | 2 a 4, porque sube en pocos lugares | | |

**`humanidad` y `lealtad` jalan para lados contrarios.** Cuando una misma decisión tiene una opción que sube `lealtad` y otra que sube `humanidad`, lo que sube una baja la otra en la misma cantidad:

```json
{ "texto": "Decirle que no viniste a comer", "efectos": { "humanidad": -1, "lealtad": 1 } }
{ "texto": "Preguntarle por el ajo",         "efectos": { "humanidad": 1, "lealtad": -1 } }
```

Si la decisión solo tiene opciones de un lado, o es sobre `pistas` o `desviacion`, no se le resta nada a nadie.

Con esta regla el que siempre obedece termina con `lealtad` alta y `humanidad` baja, y el que nunca obedece al revés. Eso es lo que necesitan los finales: «Constante» pide `humanidad` de 40 o menos y «La cúpula» de 90 o más, y con la regla anterior nadie bajaba de 50.

## Banderas

Una bandera es un sí o un no que queda marcado después de una decisión clave.

Además de las de esta tabla hay banderas chicas que solo sirven para los logros, como `apago_estufa` en el prólogo. No abren ni cierran ramas. Están en [08-logros.md](08-logros.md).

| Bandera | Se marca en | Qué significa |
|---|---|---|
| `guardo_evidencia` | Cap. 1 | L se quedó con una prueba del parto en vez de borrarlo todo |
| `coopero_con_luv` | Cap. 2 | Le contó a Luv lo que buscaba |
| `oculto_a_luv` | Cap. 2 | Le ocultó a Luv lo que buscaba |
| `reporto_recuerdo` | Cap. 3 | Le dijo a Joshi que el caballo de su recuerdo existe |
| `callo_recuerdo` | Cap. 3 | Se lo guardó |
| `mintio_a_joshi` | Cap. 4 | Le dijo a Joshi que ya había retirado al hijo. Es lo que pasa en la película |
| `joshi_sabe` | Cap. 4 | Le dijo la verdad a Joshi |
| `profugo` | Cap. 4 | No se presentó y huyó |
| `joi_viaja` | Cap. 4 | Se llevó a Joi a Las Vegas |
| `joi_en_casa` | Cap. 4 | La dejó en el departamento |
| `deckard_confia` | Cap. 5 | Se ganó la confianza de Deckard |
| `deckard_desconfia` | Cap. 5 | Deckard no le cree |
| `con_freysa` | Cap. 6 | Aceptó lo que le pidió Freysa |
| `contra_freysa` | Cap. 6 | Se negó |

Hay dos banderas que no salen de una decisión, sino de cómo va la partida. En el JSON se marcan con una escena de `si`, que está explicada en [06-plan-y-reparto.md](06-plan-y-reparto.md), en «Cuando el camino lo escoge el juego»:

| Bandera | Cuándo se marca |
|---|---|
| `joshi_viva` | En el capítulo 6, si tiene `joshi_sabe` y `rastro` menor de 50. Joshi alcanza a esconderse antes de que Luv la encuentre. Si no, Joshi muere como en la película |
| `sabe_quien_es` | En el capítulo 6, si `pistas` es de 60 o más. L deduce quién es la hija |

## Árbol general

Los rombos son las decisiones clave. Las flechas llevan la opción que eligió el jugador.

```mermaid
flowchart TD
    INI(["Cinemática inicial"]) --> P["Prólogo · La granja"]
    P --> D0{"¿Cómo retira a Sapper Morton?"}
    D0 -->|"Sin dudar"| C1
    D0 -->|"Lo escucha antes"| C1

    C1["Cap. 1 · El hueso"] --> D1{"¿Cumple la orden de borrar todo?"}
    D1 -->|"Borra todo"| C2
    D1 -->|"Guarda una prueba"| C2

    C2["Cap. 2 · Los archivos"] --> D2{"¿Qué le cuenta a Luv?"}
    D2 -->|"Lo que busca"| C3
    D2 -->|"Nada"| C3

    C3["Cap. 3 · El caballo de madera"] --> D3{"¿Le dice a Joshi lo del recuerdo?"}
    D3 -->|"Lo reporta"| C4
    D3 -->|"Se lo guarda"| C4

    C4["Cap. 4 · El recuerdo"] --> D4{"¿Qué le dice a Joshi al fallar la prueba?"}
    D4 -->|"Que ya lo retiró"| D5
    D4 -->|"La verdad"| D5
    D4 -->|"No se presenta"| D5
    D5{"¿Se lleva a Joi?"}
    D5 -->|"Sí"| C5
    D5 -->|"La deja en casa"| C5

    C5["Cap. 5 · Las Vegas"] --> D6{"¿Cómo se presenta con Deckard?"}
    D6 -->|"Le dice quién cree ser"| C6
    D6 -->|"Como policía"| C6

    C6["Cap. 6 · El movimiento"] --> D7{"¿Qué le responde a Freysa?"}
    D7 -->|"Acepta"| C7
    D7 -->|"Se niega"| C7

    C7["Cap. 7 · El muro del mar"] --> D8{"Decisión final"}
    D8 --> FIN(["Uno de los 12 finales"])
```

## Decisiones clave por capítulo

| Capítulo | Decisión clave | Opciones | Qué deja marcado |
|---|---|---|---|
| Prólogo | Cómo retira a Sapper Morton. Es de práctica y no cuenta entre las 8 | Sin dudar · Lo escucha antes | Sube `lealtad` o sube `humanidad`. No hay bandera |
| 1 | Cumple la orden de borrar todo | Borra todo · Guarda una prueba | `guardo_evidencia`. Borrar sube `lealtad`; guardar sube `desviacion` |
| 2 | Qué le cuenta a Luv | Lo que busca · Nada | `coopero_con_luv` u `oculto_a_luv`. Cooperar da `pistas` y sube mucho `rastro` |
| 3 | Le dice a Joshi lo del recuerdo | Lo reporta · Se lo guarda | `reporto_recuerdo` o `callo_recuerdo` |
| 4 | Qué le dice a Joshi al fallar la prueba | Que ya lo retiró · La verdad · No se presenta | `mintio_a_joshi`, `joshi_sabe` o `profugo`. Para decir la verdad hace falta `lealtad` de 50 o más |
| 4 | Se lleva a Joi | Sí · La deja en casa | `joi_viaja` o `joi_en_casa`. Si se queda, Luv revisa el departamento y sube `rastro` |
| 5 | Cómo se presenta con Deckard | Le dice quién cree ser · Como policía | `deckard_confia` o `deckard_desconfia`. También cuenta la `humanidad` |
| 6 | Qué le responde a Freysa | Acepta · Se niega | `con_freysa` o `contra_freysa` |
| 7 | Decisión final | Tres momentos, con un máximo de cuatro opciones en pantalla | Lleva al final. Ver abajo |

## Cómo se ve un capítulo por dentro

Todos los capítulos siguen la misma forma. Este es el capítulo 4 como ejemplo:

```mermaid
flowchart TD
    A["Inicio del capítulo"] --> B["8 a 10 decisiones menores en el tronco: la visita a Ana Stelline"]
    B --> K{"Decisión clave: ¿qué le dice a Joshi?"}
    K -->|"Que ya lo retiró"| R1["Rama de la mentira · 10 decisiones"]
    K -->|"La verdad"| R2["Rama de la verdad · 10 decisiones"]
    K -->|"No se presenta"| R3["Rama del prófugo · 10 decisiones"]
    R1 --> J["Las ramas se juntan en el departamento"]
    R2 --> J
    R3 --> J
    J --> Z["8 a 10 decisiones menores, la decisión de Joi y cierre del capítulo"]
```

Con ese reparto el capítulo tiene 50 decisiones escritas y una partida pasa por unas 30.

## Capítulo 7: de la decisión final a los finales

En la decisión final solo aparecen las opciones que el jugador se ganó. Si una opción pide una bandera o un mínimo de estadística que no tiene, no sale en pantalla.

La pantalla solo tiene teclas para cuatro opciones, así que la decisión se reparte en tres momentos. Las condiciones de cada momento se excluyen entre sí lo suficiente para que nunca se vean más de cuatro a la vez, y en cada uno hay al menos una opción que aparece siempre.

```mermaid
flowchart LR
    C7["Inicio del capítulo 7"] -->|"Irse de la ciudad"| F8(["La granja"])
    C7 --> M1{"1 · Deckard se hunde y Luv escapa"}
    M1 -->|"Ir primero por Luv"| F7(["El caballo de madera"])
    M1 -->|"Cumplir lo que prometió"| F6(["La orden de Freysa"])
    M1 -->|"Quedarse mirando el agua"| F12(["Fuera del mundo"])
    M1 -->|"Sacar a Deckard"| M2{"2 · ¿Adónde lo llevas?"}
    M2 -->|"Llamar a Joshi"| F2(["Louis"])
    M2 -->|"Hacerlo público"| F4(["El milagro"])
    M2 -->|"A la cúpula"| M3A{"3 · En la escalinata"}
    M2 -->|"Con Wallace"| M3B{"3 · En la sala de Wallace"}
    M3A -->|"Llevarlo a la puerta"| F1(["La nieve"])
    M3A -->|"Entrar con él"| F3(["La cúpula"])
    M3A -->|"Dejar que Deckard decida"| F9(["Lejos de ella"])
    M3A -->|"Cumplir la orden de Joshi"| F10(["Constante"])
    M3A -->|"No decidir"| F12
    M3B -->|"Decir que el hijo es él"| F5(["El niño que no fue"])
    M3B -->|"Decir quién es la hija"| F11(["El ángel"])
    M3B -->|"Entregarle a Deckard"| F12
```

Las opciones que aparecen siempre son «Sacar a Deckard» y «Quedarse mirando el agua» en el primer momento, «A la cúpula» y «Con Wallace» en el segundo, y «No decidir» y «Entregarle a Deckard» en el tercero. Así nadie se queda sin salida, y Fuera del mundo sigue siendo el final por descarte.

La granja es el único final que no sale de la decisión final: se elige al empezar el capítulo, antes de ir al muro.

Las condiciones exactas de cada final están en [03-finales.md](03-finales.md).

## Lo que falta de este árbol

Aquí están las 8 decisiones clave y la forma de cada capítulo. Las decisiones menores, que son más de 300, se escriben capítulo por capítulo en los archivos de `historia/`. Cuando un capítulo quede escrito se agrega aquí su diagrama completo.
