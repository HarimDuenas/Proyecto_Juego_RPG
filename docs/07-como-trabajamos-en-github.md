# 07 · Cómo trabajamos en GitHub

Estas reglas son para los dos, Enrique y Edson, y aplican igual a cada uno. Si ya sabes clonar, hacer commit y hacer push, con esto tienes lo que falta: cómo nombramos las cosas, en qué orden se hacen y qué hacer cuando algo sale mal.

## Las cuatro reglas

1. **Nadie trabaja directo en `main`.** En `main` solo está lo que ya funciona. Todo cambio entra por un Pull Request.
2. **Cada tarea va en su propia rama.** Un capítulo es una rama, una pantalla es otra.
3. **Los commits son chicos y dicen qué se hizo.** Mejor cinco commits claros que uno que diga «cambios».
4. **Nada se mergea sin la aprobación del otro.** Lo que hace Enrique lo aprueba Edson, y lo que hace Edson lo aprueba Enrique. Con la aprobación, cualquiera de los dos puede mergear.

GitHub no nos obliga a cumplirlas: deja hacer push a `main` y deja mergear sin aprobación. Dependen de que las cuidemos los dos.

## La primera vez

El repo es privado. Antes de clonar acepta la invitación que te llega por correo o que aparece en tus notificaciones de GitHub.

```
git clone https://github.com/HarimDuenas/Proyecto_Juego_RPG.git
```

```
cd Proyecto_Juego_RPG
```

```
py -m pip install -r requirements.txt
```

Para ver que todo quedó bien, abre el juego:

```
py main.py
```

## El ciclo de una tarea

Son ocho pasos y siempre van en este orden.

### 1. Ponte al día

Antes de empezar cualquier cosa, baja lo último de `main`. Si te lo saltas, vas a trabajar sobre una versión vieja y después hay que arreglar choques.

```
git checkout main
```

```
git pull
```

### 2. Crea tu rama

```
git checkout -b feat/historia/capitulo-4
```

El nombre lleva tres partes separadas por diagonal, en minúsculas, sin acentos y con guiones en vez de espacios:

```
tipo/area/descripcion-corta
```

| Parte | Qué es | Ejemplos |
|---|---|---|
| `tipo` | Qué clase de cambio es | `feat`, `fix`, `docs`, `test`, `chore` |
| `area` | Qué parte del juego toca | `historia`, `finales`, `menu`, `juego`, `motor`, `assets` |
| `descripcion-corta` | De qué trata, en dos o tres palabras | `capitulo-4`, `pantalla-de-finales` |

Más ejemplos: `feat/finales/pantalla-de-finales`, `feat/menu/menu-y-ranuras`, `fix/historia/textos-capitulo-5`.

### 3. Trabaja y haz commits

Cada vez que termines un pedazo que funciona, haz commit. No esperes a tener todo el capítulo.

```
git status
```

Revisa esa lista antes de agregar nada. Si aparece un archivo que no reconoces, no lo subas y pregunta.

```
git add historia/capitulo_4.json
```

```
git commit -m "feat(historia): Se agregó la llegada a la cúpula de Ana Stelline"
```

Es mejor agregar los archivos por su nombre que usar `git add .`, porque así no se cuela nada por accidente.

### 4. Cómo se escribe el mensaje del commit

```
tipo(area): Se agregó tal cosa
```

- Empieza con el tipo y el área, igual que la rama.
- Después va una frase en español que diga qué cambió, en pasado: «Se agregó», «Se corrigió», «Se cambió», «Se quitó».
- Una sola línea. Sin punto final.

| Tipo | Cuándo se usa | Ejemplo |
|---|---|---|
| `feat` | Algo nuevo | `feat(finales): Se agregó la pantalla de finales desbloqueados` |
| `fix` | Un arreglo | `fix(historia): Se corrigió una opción que llevaba a una escena que no existe` |
| `docs` | Documentación | `docs(historia): Se actualizó la tabla de capítulos` |
| `test` | Pruebas | `test(finales): Se agregaron pruebas de la pantalla de finales` |
| `chore` | Configuración | `chore(setup): Se actualizó la versión de pygame-ce` |

Mensajes que no sirven: «cambios», «avance», «ya quedó», «arreglos varios». Dentro de un mes nadie va a saber qué traen.

### 5. Antes de subir, revisa que nada se rompió

```
py -m pytest
```

```
py -m juego.validador
```

El primero corre las pruebas y tiene que terminar sin fallas. El segundo revisa la historia: los **errores** hay que arreglarlos antes de subir; los **avisos** son normales mientras falten capítulos. Lo que revisa cada uno está en [06-plan-y-reparto.md](06-plan-y-reparto.md).

### 6. Sube tu rama

La primera vez que subes una rama:

```
git push -u origin feat/historia/capitulo-4
```

Las siguientes veces, en esa misma rama, basta con:

```
git push
```

Subir la rama no es lo mismo que abrir el Pull Request. Puedes subirla al final de cada día aunque no hayas terminado; así tu trabajo queda respaldado y el otro puede verlo.

### 7. Abre el Pull Request

Cuando la tarea esté terminada:

1. Entra al repo en GitHub. Arriba sale un aviso amarillo con el botón **Compare & pull request**.
2. Revisa que diga `base: main` y que la otra rama sea la tuya.
3. El título lleva el mismo formato que un commit: `feat(historia): Se agregó el capítulo 4`.
4. En la descripción copia esto y llénalo:

```markdown
## Qué hace
Dos o tres líneas de lo que queda funcionando.

## Cómo probarlo
Qué hay que hacer para verlo. Por ejemplo: abrir el juego y llegar al capítulo 4.

## Notas
Lo que quedó pendiente o algo que quieras que revise con cuidado.
```

5. A la derecha, en **Reviewers**, elige al otro. Así le llega la notificación de que tiene algo que revisar.
6. Da clic en **Create pull request** y avísale por mensaje, para que no dependa de que vea el correo.

Todavía no se mergea. Falta que el otro lo apruebe.

### 8. La aprobación y el merge

**Si te toca revisar el Pull Request del otro:**

1. Ábrelo en GitHub y lee la descripción.
2. Entra a la pestaña **Files changed**. Ahí sale en verde lo que se agregó y en rojo lo que se quitó.
3. Si quieres probarlo en tu computadora antes de decidir:

```
git fetch
```

```
git checkout feat/historia/capitulo-4
```

```
py main.py
```

4. Arriba a la derecha da clic en **Review changes** y elige una de estas:

| Opción | Cuándo |
|---|---|
| **Approve** | Está bien y se puede mergear |
| **Request changes** | Hay algo que arreglar antes. Escribe qué es |
| **Comment** | Tienes una duda o una sugerencia, pero no lo frenas |

5. Da clic en **Submit review**.

Revisar no es buscar errores a fuerza. Es comprobar que el juego abre, que lo que dice la descripción sí pasa y que no se tocó algo que no venía al caso. Si algo no te gusta, dilo aunque funcione: para eso es la revisión.

Para dejar un comentario sobre una línea en particular, pasa el cursor sobre ella en **Files changed** y da clic en el **+** azul que aparece a la izquierda.

**Si te pidieron cambios en el tuyo:** arréglalo en la misma rama, haz commit y push. El Pull Request se actualiza solo, no hay que abrir otro. Después avisa para que lo vuelvan a revisar.

**Cuando ya está aprobado:** cualquiera de los dos da clic en **Merge pull request** y luego en **Confirm merge**. Lo normal es que lo haga quien lo abrió, porque sabe si todavía le faltaba subir algo.

GitHub no deja que apruebes tu propio Pull Request, pero sí deja mergearlo sin aprobación. No lo hagas, aunque sea un cambio chico o haya prisa: la regla 4 es justo para esos casos.

### Después del merge

Vuelve al paso 1. Tu rama ya cumplió y la siguiente tarea empieza desde `main` actualizado, en una rama nueva.

## Qué archivos toca cada quien

Mientras cada quien se quede en sus archivos, no hay choques.

| | Archivos |
|---|---|
| **Edson** | `historia/capitulo_4.json`, `capitulo_5.json` y `capitulo_6.json`. Las dos pantallas de finales, dentro de `juego/pantallas/` |
| **Enrique** | `historia/prologo.json` y `capitulo_1.json` a `capitulo_3.json`. El resto de `juego/` |
| **Los dos** | `historia/capitulo_7.json` y `docs/`. Antes de tocarlos, avisa |

Si necesitas cambiar un archivo que no es tuyo, avisa primero. Casi siempre es más rápido que lo cambie quien lo escribió.

## Qué no se sube

El archivo `.gitignore` ya deja fuera lo que no debe subirse, así que normalmente no hay que hacer nada. Por si acaso:

- **PDF y Word.** Los entregables traen nuestros ID de alumno.
- **La carpeta `guardado/`.** Son las partidas de cada quien.
- **`.venv/` y `__pycache__/`.** Se generan solos en cada computadora.
- **Contraseñas o tokens**, nunca, en ningún archivo.

## Cuando algo sale mal

**Empecé a trabajar y estaba en `main`.** Si todavía no haces commit, no pasa nada: crea la rama en ese momento y tus cambios se van con ella.

```
git checkout -b feat/historia/capitulo-4
```

**Hice commit en `main`.** No hagas push. Avísale al otro y se arregla entre los dos en un par de minutos.

**No sé en qué rama estoy.**

```
git branch --show-current
```

**`main` cambió mientras yo trabajaba y quiero traer lo nuevo a mi rama.** Primero haz commit de lo que tengas. Después:

```
git checkout main
```

```
git pull
```

```
git checkout feat/historia/capitulo-4
```

```
git merge main
```

**Al hacer `merge` o `pull` dice `CONFLICT`.** Los dos cambiamos las mismas líneas. No borres nada ni fuerces nada: manda captura de lo que salió en la terminal y lo resolvemos juntos.

**`git push` dice `rejected`.** Alguien subió cambios a esa misma rama antes que tú. Haz `git pull` y vuelve a intentar. Nunca uses `git push --force`.

**Quiero deshacer lo que cambié en un archivo y todavía no hice commit.**

```
git restore historia/capitulo_4.json
```

Ojo: eso borra tus cambios de ese archivo y no se pueden recuperar.

**No sé qué hice y ya no entiendo nada.** No sigas probando comandos. Corre `git status`, manda captura y lo vemos.

## Resumen para tener a la mano

```
git checkout main
git pull
git checkout -b tipo/area/descripcion
        ... trabajar ...
git status
git add archivo
git commit -m "tipo(area): Se agregó tal cosa"
py -m pytest
py -m juego.validador
git push -u origin tipo/area/descripcion
        ... abrir el Pull Request, poner al otro en Reviewers y avisarle ...
        ... el otro lo aprueba ...
        ... se mergea ...
```
