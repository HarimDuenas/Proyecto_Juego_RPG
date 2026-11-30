# Juego RPG de Blade Runner 2049

Juego de decisiones hecho en Python con Pygame para la materia Programación en Python.
Equipo: Enrique Dueñas y Edson Sánchez.

El jugador es L, un blade runner replicante creado para este juego, y vive el caso de la película *Blade Runner 2049*. Sus decisiones lo llevan a uno de 12 finales y desbloquean logros.

## Estado

Ya funcionan el menú, las 3 ranuras de guardado, la pausa, los logros, la pantalla de Logros, la cinemática inicial, el prólogo, los capítulos 1 a 7 y los 12 finales. Donde todavía falta un fondo, el juego dibuja un recuadro gris; si falta el retrato de un personaje, no dibuja nada.

Para instalar lo necesario y abrir el juego:

```
py -m pip install -r requirements.txt
```

```
py main.py
```

La carpeta [docs/](docs/) trae la documentación de lo que se va a hacer. El profesor no la pide: es para que los dos sepamos qué se va a hacer y cómo.

## Qué leer y en qué orden

| Archivo | Qué trae |
|---|---|
| [01-historia.md](docs/01-historia.md) | De qué trata el juego, los personajes y los capítulos |
| [02-arbol-de-decisiones.md](docs/02-arbol-de-decisiones.md) | El árbol: decisiones clave, estadísticas y cómo se llega a cada final |
| [03-finales.md](docs/03-finales.md) | Los 12 finales y la condición de cada uno. Tiene spoilers de todo |
| [04-pantallas.md](docs/04-pantallas.md) | Menú, ranuras, cargar partida, pantalla de Logros y cinemática inicial |
| [05-assets.md](docs/05-assets.md) | Lista de imágenes que hay que generar, con nombre y tamaño |
| [06-plan-y-reparto.md](docs/06-plan-y-reparto.md) | Fases con fechas, quién hace qué y cómo se escribe un capítulo |
| [07-como-trabajamos-en-github.md](docs/07-como-trabajamos-en-github.md) | Ramas, commits y Pull Request paso a paso, y qué hacer cuando algo sale mal |
| [08-logros.md](docs/08-logros.md) | Los 23 logros, cómo se gana cada uno y cómo se escriben. Tiene spoilers |

## Qué ya está decidido

- El juego sigue el caso de la película *Blade Runner 2049*, pero el protagonista es nuestro: L (Louis), que ocupa el lugar de K. El profesor aceptó usar una obra con derechos y cambiarla para tener varios finales.
- El profesor pide 300 decisiones como mínimo en todo el juego, no por partida. Tiene 341.
- Se hace con Pygame y todo se maneja por GitHub.
- Los assets los genera Enrique.
- El menú lleva Jugar, Cargar partida, Logros y Salir.
- Hay 23 logros: los 12 finales y 11 más. El jugador no ve los que le faltan.
- Hay 3 ranuras de guardado. La cinemática inicial sale después de elegir ranura y solo la primera vez que se juega.
- La entrega es el lunes 30 de noviembre de 2026.

## Qué falta confirmar

Lo que está marcado como **por confirmar** o **propuesta** dentro de cada archivo se puede cambiar. Lo más importante:

- El título del juego.
- Los nombres y las condiciones de los 12 finales.
- El reparto del trabajo entre los dos.
- Las fechas de cada fase.

Última actualización: 15 de noviembre de 2026.
