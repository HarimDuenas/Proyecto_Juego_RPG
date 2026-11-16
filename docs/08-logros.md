# 08 · Logros

Este archivo dice cómo se gana cada logro. Si quieres descubrirlos jugando, no lo leas.

## Qué son

Son 23. Los 12 finales cuentan como logros y hay 11 más que se ganan por combinaciones de lo que hace el jugador a lo largo de la historia.

- **Son del jugador, no de la partida.** Se guardan en `guardado/progreso.json`, aparte de las ranuras. Empezar una partida nueva o reemplazar una ranura no los borra.
- **El jugador no ve los que le faltan.** En la pantalla de Logros salen como «????», sin nombre ni pista. Lo único que se ve es el contador: «Logros 3 / 23».
- **Al ganar uno sale una ficha** al centro de la pantalla, en ese mismo instante. Más abajo se explica.

## La lista

Los del prólogo, el capítulo 2 y el capítulo 3 ya funcionan. Los demás están **pendientes**: tienen nombre y frase, pero su condición se escribe cuando exista el capítulo. Lo que dice «Cómo se gana» en esos es la idea, no la regla final.

| # | Nombre | Cómo se gana | Capítulo | Estado |
|---|---|---|---|---|
| 1 | Hay para dos | Preguntar por el ajo, preguntar qué vio Sapper y apagar la estufa | Prólogo | Listo |
| 2 | Sin novedad | Terminar el prólogo con `lealtad` de 62 o más | Prólogo | Listo |
| 3 | Última ficha | Jugar en la arcade las dos veces que L está en su departamento | 1 y 4 | Pendiente |
| 4 | Ni una palabra | No decirle a Luv qué buscas y salir de Wallace con `rastro` de 4 o menos | 2 | Listo |
| 5 | Donde lo recordaba | Encontrar el caballo guiado solo por el recuerdo: sin pedirle ayuda a Mister Cotton, bajando a oscuras y con los ojos cerrados | 3 | Listo |
| 6 | Sin un disparo | Cruzar el basurero sin usar violencia y sin que Luv despeje el camino | 3 | Listo |
| 7 | Cuarenta y ocho horas | Decirle la verdad a Joshi después de fallar la prueba | 4 | Pendiente |
| 8 | Un trago | Aceptar todo lo que Deckard ofrece en el hotel | 5 | Pendiente |
| 9 | Dime Louis | Aceptar el nombre cada vez que Joi lo usa | 1, 4 y 6 | Pendiente |
| 10 | Fantasma | Llegar al muro del mar con `rastro` de 20 o menos | 7 | Pendiente |
| 11 | Todos los caminos | Tener los 12 logros de final | Todo el juego | Listo, pero depende de los finales |
| 12 a 23 | Los 12 finales | Terminar la partida con ese final. Ver [03-finales.md](03-finales.md) | 7 | Esperan a que se escriban los finales |

El logro 9 se llama «Dime Louis» y no «Louis» porque ya hay un final con ese nombre.

### Marcas que ya dejan los capítulos escritos

Varios logros pendientes se completan entre dos o tres capítulos. Estas son las marcas que ya existen, para que el capítulo que siga use el mismo patrón de nombre:

| Logro | Marca | Dónde se deja |
|---|---|---|
| Última ficha | `jugo_arcade_cap1` | Capítulo 1, en el departamento: al jugar solo o al jugar con Joi |
| Dime Louis | `acepto_louis_cap1` | Capítulo 1, en el departamento: al aceptar el nombre que propone Joi |

Las que faltan llevarían el mismo nombre con su capítulo: `jugo_arcade_cap4`, `acepto_louis_cap4` y `acepto_louis_cap6`. Cuando existan las tres de «Dime Louis» y las dos de «Última ficha», se cambia el `pendiente` de cada logro por su `requiere`.

## La ficha

Cuando el jugador gana un logro, el juego se detiene y al centro aparece una ficha de expediente de la policía: el número de serie de L, el número de registro (cuántos lleva de 23), el nombre del logro, su frase y un sello de «DESBLOQUEADO» que cae encima.

- Sale **en el momento**: justo después de la elección que completó el logro, no al final del capítulo.
- Se cierra con Enter, con clic o sola a los 4 segundos. Durante el primer medio segundo no se puede cerrar, para que no se vaya con el mismo Enter con el que se eligió la opción.
- Si se ganan dos a la vez, salen una después de la otra.
- Los logros de final salen cuando el jugador ya leyó el final completo, no antes, para no adelantarle el nombre.

## Cómo se escribe un logro

Todos están en `historia/logros.json`. Para agregar o cambiar uno no se toca el código. El orden del archivo es el orden en que salen en la pantalla de Logros.

Cada logro lleva `id`, `nombre` y `descripcion` (la frase que se ve cuando ya se ganó), y además **una sola** de estas cuatro cosas:

**`requiere`.** Se gana en cuanto la partida cumple lo que pide. Usa el mismo formato que el `requiere` de las opciones: `min`, `max`, `marcas` y `sin_marcas`.

```json
{
  "id": "hay_para_dos",
  "nombre": "Hay para dos",
  "descripcion": "Le preguntaste por el ajo, lo escuchaste y apagaste su estufa.",
  "requiere": { "marcas": ["pregunto_ajo", "escucho_a_sapper", "apago_estufa"] }
}
```

Si además lleva `en`, solo se revisa al llegar a esa escena. Sirve para los logros de «llegar a tal punto con tal estadística»:

```json
{
  "id": "sin_novedad",
  "nombre": "Sin novedad",
  "descripcion": "Retiraste a Sapper Morton sin salirte del protocolo.",
  "en": "p_28",
  "requiere": { "min": { "lealtad": 62 } }
}
```

**`final`.** Se gana al terminar la partida con ese final. El valor es el mismo que lleva la escena en su campo `final`.

```json
{ "id": "final_la_nieve", "nombre": "La nieve", "descripcion": "...", "final": "la_nieve" }
```

**`todos_los_finales`.** Se gana al tener todos los logros de final. Solo lo usa «Todos los caminos».

**`pendiente`.** Todavía no tiene condición. Cuenta en el total de 23, pero no se puede ganar. Cuando se escriba su capítulo, se cambia `"pendiente": true` por su `requiere`.

## Las marcas de los logros

Un logro de combinación necesita saber qué eligió el jugador, y eso se anota con una `marca` en la opción:

```json
{
  "texto": "Apagar la estufa",
  "efectos": { "humanidad": 3 },
  "marca": "apago_estufa",
  "ir_a": "p_20"
}
```

Antes las marcas eran solo para las 8 decisiones clave. Ahora también se usan para esto. La diferencia es que una marca de logro no abre ni cierra ramas: solo deja anotado que algo pasó.

Los nombres de los 12 finales para el campo `final` son: `la_nieve`, `louis`, `la_cupula`, `el_milagro`, `el_nino_que_no_fue`, `la_orden_de_freysa`, `el_caballo_de_madera`, `la_granja`, `lejos_de_ella`, `constante`, `el_angel` y `fuera_del_mundo`. Si una escena lleva un `final` que no está en esa lista, el validador lo marca como error.

## Qué le toca a cada quien

- **Enrique** escribe las condiciones en `logros.json` y hace el sistema y la ficha.
- **Edson** pone la `marca` en las opciones de sus capítulos que cuentan para un logro (los del 4, 5 y 6) y hace la pantalla de Logros.

## Para la pantalla de Logros

La pantalla no tiene que calcular nada. La aplicación ya trae las dos cosas que necesita:

- `app.logros`: la lista de los 23, en orden. Cada uno tiene `id`, `nombre` y `descripcion`.
- `app.logros_desbloqueados`: los `id` de los que el jugador ya tiene.

Con eso, por cada logro de la lista: si su `id` está en los desbloqueados se muestra el nombre y la frase; si no, «????». El contador es cuántos hay en `app.logros_desbloqueados` y cuántos en `app.logros`.

## Qué revisa el validador

`py -m juego.validador` dice cuántos logros ya se pueden ganar y cuántos hay, por ejemplo «Logros: 5 listos de 23». Además:

- **Error:** un logro que se revisa en una escena que no existe, o un final de la historia que no tiene logro (casi siempre es un nombre mal escrito).
- **Aviso:** logros pendientes, logros de finales que todavía no se escriben y marcas que ninguna opción deja todavía.
