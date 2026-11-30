# 04 · Pantallas

## Cómo se pasa de una pantalla a otra

```mermaid
flowchart TD
    M["Menú principal"]
    M -->|"Jugar"| RAN["Elegir ranura"]
    RAN -->|"Primera vez que se juega"| CIN["Cinemática inicial"]
    RAN -->|"Ya se vio la cinemática"| J["Juego"]
    CIN --> J
    M -->|"Cargar partida"| CAR["Cargar partida"]
    CAR --> J
    M -->|"Logros"| FIN["Logros"]
    FIN --> M
    M -->|"Salir"| X(["Cierra el juego"])
    J -->|"Esc"| PAU["Pausa"]
    PAU -->|"Continuar"| J
    PAU -->|"Guardar"| J
    PAU -->|"Salir al menú"| M
    M -->|"Botón ?"| INS["Instrucciones"]
    PAU -->|"Botón ?"| INS
    INS -->|"Esc"| M
    INS -->|"Esc"| PAU
    J -->|"Llega a un final"| PF["Pantalla del final"]
    PF --> M
```

## Menú principal

Cuatro opciones, en este orden:

1. **Jugar.** Empieza una partida nueva. Primero se elige en cuál de las 3 ranuras se va a guardar.
2. **Cargar partida.** Si no hay ninguna partida guardada, la opción sale apagada.
3. **Logros.** Abre la pantalla de logros. Sale apagada mientras esa pantalla no exista.
4. **Salir.**

Se maneja con el ratón y también con flechas y Enter.

## Cinemática inicial

Sale después de elegir la ranura de la partida nueva y antes del prólogo, **solo la primera vez que se juega**. En las partidas nuevas que vengan después ya no sale y se pasa directo al prólogo. Presenta la ciudad y a los personajes.

Que ya se vio queda anotado en el mismo archivo donde se guardan los logros (`guardado/progreso.json`), no en la ranura. Por eso borrar una partida no la hace salir otra vez.

Se hace con imágenes fijas, no con video: unas 6 ilustraciones que entran con un fundido y un movimiento lento, cada una con una o dos líneas de texto. Pygame no reproduce video por sí solo y meter una librería extra para eso complica la instalación en la otra máquina.

- Se puede saltar con Enter o Esc.
- Dura alrededor de un minuto.

## Juego

Es la pantalla de la historia, tipo novela visual:

- Fondo del lugar donde pasa la escena.
- El personaje que habla, de la cintura para arriba.
- Caja de texto abajo, de 3 renglones. El nombre de quien habla va en una pestaña encima de la caja; si es narración, la pestaña no sale.
- Las opciones aparecen como botones cuando hay una decisión. Son de dos a cuatro.
- Las cinco estadísticas se ven en una barra chica arriba. **Por confirmar:** si se muestran siempre o solo en la pausa, para que el jugador no decida mirando los números.

## Pausa

Se abre con Esc y se cierra con Esc otra vez. Tiene Continuar, Guardar, Pantalla completa y Salir al menú. Guardar escribe en la ranura que se eligió al empezar la partida.

Salir al menú no guarda solo: lo que no se haya guardado se pierde, y la pausa lo avisa.

## Instrucciones

Explica qué significa cada una de las cinco estadísticas de la barra de arriba y los controles. Mucha gente no sabía para qué servían esos números.

Se abre con un botón redondo con un «?» arriba a la derecha, que está en el menú y en la pausa, o con la tecla **I**. El botón es una esfera que da un salto de vez en cuando y suelta dos ondas al caer, para que se note que se puede presionar. Se cierra con Esc, Enter o un clic y regresa a donde se abrió.

Los textos están en `juego/pantallas/instrucciones.py` y no adelantan nada de la historia. Si se agrega una estadística, una prueba falla hasta que se le escriba su explicación.

## Ranuras y cargar partida

- Hay **3 ranuras**. La ranura se elige al empezar una partida nueva y esa partida se guarda siempre ahí.
- Si la ranura elegida ya tiene una partida, el juego pregunta antes de reemplazarla.
- Se guarda a mano desde la pausa y además solo: al empezar la partida, al empezar cada capítulo y al llegar a un capítulo que todavía no está escrito.
- En Cargar partida cada ranura muestra el capítulo, la fecha y la hora. Las vacías dicen «Vacía» y no se pueden elegir.
- Cada ranura es un archivo en la carpeta `guardado/`, que no se sube a GitHub. Si un archivo se daña, la ranura dice «No se pudo leer» y el juego sigue funcionando.

## Logros

Antes era la pantalla de «finales desbloqueados». Ahora muestra los 23 logros: los 12 finales y 11 más. La lista y cómo se gana cada uno están en [08-logros.md](08-logros.md).

- Arriba dice cuántos lleva el jugador y cuántos son: **Logros 3 / 23**.
- Abajo hay una tarjeta por cada logro, las 23.
- Las que ya se ganaron muestran su nombre y su frase. Las de final muestran además su imagen.
- Las que faltan muestran **????**. No dicen el nombre ni dan pistas.

Así se ve con tres desbloqueados:

```
Logros 3 / 23

[ Hay para dos ]  [ ???? ]  [ ???? ]      [ ???? ]  [ ???? ]  [ ???? ]
[ ???? ]          [ ???? ]  [ ???? ]      [ ???? ]  [ La nieve ]  [ ???? ]
[ ???? ]          [ ???? ]  [ ???? ]      [ ???? ]  [ ???? ]  [ ???? ]
[ ???? ]          [ ???? ]  [ Constante ] [ ???? ]
```

Los logros se guardan en un archivo aparte de las partidas. Empezar una partida nueva o reemplazar una ranura no los quita.

## Aviso de logro

Cuando el jugador gana un logro, el juego se detiene y sale al centro una ficha de expediente con el nombre, la frase y un sello de «DESBLOQUEADO». Sale en el momento en que se gana y se cierra con Enter, con clic o sola a los 4 segundos. El detalle está en [08-logros.md](08-logros.md).

## Pantalla del final

Al llegar a un final sale su imagen, su nombre y el texto de cierre. Si es la primera vez que se ve, sale la ficha de logro desbloqueado. Después regresa al menú.

## Tamaño de la ventana

El juego tiene dos modos:

- **Ventana**, de 1280 × 720. Es como abre.
- **Pantalla completa.** Se cambia con **F11** o con **Alt + Enter** en cualquier pantalla, o desde la pausa. El juego recuerda el modo y la siguiente vez abre igual.

El juego siempre se dibuja a 1280 × 720 y en pantalla completa esa imagen se estira hasta llenar el monitor, sin deformarse. En un monitor que no sea 16:9 quedan franjas negras a los lados o arriba y abajo. Por eso todas las imágenes se siguen pidiendo a 1280 × 720. Ver [05-assets.md](05-assets.md).