<p align="center">
  <img src="assets/cinematica/intro_01.jpg" alt="Los Ángeles de noche, con lluvia y anuncios gigantes" width="100%">
</p>

<h1 align="center">Baseline</h1>

<p align="center">
  Juego de decisiones hecho en Python con Pygame<br>
  Programación en Python · Ing. en Sistemas Computacionales · UAA<br>
  <b>Enrique Dueñas</b> y <b>Edson Sánchez</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white" alt="Python 3.14">
  <img src="https://img.shields.io/badge/pygame--ce-2.5-F19A4C" alt="pygame-ce 2.5">
  <img src="https://img.shields.io/badge/pruebas-188%20pasan-2EA043" alt="188 pruebas">
</p>

El jugador es **L**, un blade runner replicante creado para este juego, y vive el caso de la película *Blade Runner 2049*: unos huesos enterrados bajo un árbol seco prueban que una replicante dio a luz, y a L le toca encontrar al hijo antes de que lo haga alguien más. Lo que decide en el camino cambia lo que pasa después y lo lleva a uno de 12 finales.

| Decisiones | Finales | Logros | Capítulos |
|:---:|:---:|:---:|:---:|
| **341** | **12** | **23** | **Prólogo y 7** |

## Cómo se ve

<p align="center">
  <img src="docs/capturas/decision.jpg" alt="Una decisión del capítulo 1 en la oficina de Joshi" width="100%">
</p>

Arriba van las cinco estadísticas de L, en medio las opciones numeradas y abajo el texto de la escena. Cada opción mueve las estadísticas y algunas dejan una marca que se revisa capítulos después.

## Qué tiene

- Una cinemática que presenta la historia al empezar cada partida nueva.
- Un prólogo y 7 capítulos, con 20 escenarios pintados y retratos de los personajes.
- Cinco estadísticas que se ven siempre: humanidad, lealtad, desviación, pistas y rastro.
- 12 finales que dependen de todo lo que hizo el jugador, cada uno con su imagen.
- 23 logros que no se ven hasta ganarlos.
- 3 ranuras de guardado, con guardado automático al empezar cada capítulo.
- Un botón de instrucciones en el menú y en la pausa que explica cada estadística y los controles.

## Cómo jugarlo

### Con el ejecutable, sin instalar Python

1. Bajar `BASELINE.exe` de la [última versión](https://github.com/HarimDuenas/Proyecto_Juego_RPG/releases/latest). También está en la carpeta [`ejecutable/`](ejecutable/) del repositorio.
2. Abrirlo con doble clic. Si Windows muestra «Windows protegió tu PC», elegir «Más información» y luego «Ejecutar de todas formas»; sale porque el ejecutable no está firmado.

La primera vez tarda unos segundos en abrir. Las partidas y los logros se guardan en una carpeta `guardado` que se crea junto al ejecutable.

### Con Python

Se probó con Python 3.14 en Windows.

1. Instalar lo necesario:

```
py -m pip install -r requirements.txt
```

2. Abrir el juego:

```
py main.py
```

| Tecla | Qué hace |
|---|---|
| `1` a `4` | Elegir una opción |
| Flechas y `Enter` | Moverse entre las opciones y elegir |
| `Enter`, `Espacio` o clic | Pasar al siguiente texto |
| `Esc` | Pausa: guardar, volver al menú o salir |
| `I` o el botón `?` | Instrucciones: qué significa cada estadística |
| `F11` o `Alt` + `Enter` | Pantalla completa |

### Armar el ejecutable

Se arma con PyInstaller y la receta `Baseline.spec`. Tarda unos segundos y queda en `dist\BASELINE.exe`:

```
py -m pip install pyinstaller
```

```
py -m PyInstaller Baseline.spec
```

## Cómo comprobar que todo está bien

El validador revisa la historia completa, cuenta las decisiones por capítulo y debe terminar con «Sin errores»:

```
py -m juego.validador
```

Las pruebas automáticas están en `tests/` y deben pasar las 188:

```
py -m pytest -q
```

## Documentación

Lo que se entrega para revisar está en [docs/entrega/](docs/entrega/): la explicación de cómo está programado, con el archivo y la línea de cada estructura que pide la lista de cotejo, en [Markdown](docs/entrega/09-explicacion-tecnica.md) y en [PDF](docs/entrega/09-explicacion-tecnica.pdf), y el [esquema de decisiones](docs/entrega/esquema-de-decisiones.html) con todas las rutas y finales.

| Archivo | Qué trae |
|---|---|
| [01-historia.md](docs/01-historia.md) | De qué trata el juego, los personajes y los capítulos |
| [02-arbol-de-decisiones.md](docs/02-arbol-de-decisiones.md) | El árbol: decisiones clave, estadísticas y cómo se llega a cada final |
| [03-finales.md](docs/03-finales.md) | Los 12 finales y la condición de cada uno. **Tiene spoilers de todo** |
| [04-pantallas.md](docs/04-pantallas.md) | Menú, ranuras, cargar partida, pantalla de Logros y cinemática inicial |
| [05-assets.md](docs/05-assets.md) | Las imágenes del juego, con su nombre y tamaño |
| [06-plan-y-reparto.md](docs/06-plan-y-reparto.md) | Fases, quién hizo qué y cómo se escribe un capítulo |
| [07-como-trabajamos-en-github.md](docs/07-como-trabajamos-en-github.md) | Ramas, commits y Pull Request paso a paso |
| [08-logros.md](docs/08-logros.md) | Los 23 logros y cómo se gana cada uno. **Tiene spoilers** |
| [09-explicacion-tecnica.md](docs/entrega/09-explicacion-tecnica.md) | Cómo está programado y dónde revisar cada criterio |
| [esquema-de-decisiones.html](docs/entrega/esquema-de-decisiones.html) | El esquema de rutas: se abre en el navegador y muestra cada decisión y a dónde lleva |

## Cómo está organizado

```
main.py            abre el juego
juego/             el código: bucle principal, partida, guardado, logros y pantallas
historia/          la historia en JSON, un archivo por capítulo
assets/            cinemática, fondos, finales y retratos
tests/             las pruebas automáticas
herramientas/      el simulador de finales y el script que limpia los retratos
docs/              la documentación
ejecutable/        el juego ya armado como .exe
Baseline.spec      la receta para armar el .exe
```

La historia no está escrita dentro del código: cada capítulo es un JSON con sus escenas y opciones, y el mismo código sirve para todos.

## Sobre la historia

El juego sigue el caso de *Blade Runner 2049* (Denis Villeneuve, 2017), pero el protagonista es nuestro: L, que ocupa el lugar de K. El profesor aceptó usar una obra con derechos y cambiarla para tener varios finales. Las imágenes se generaron con Gemini y ningún personaje está hecho para parecerse a los actores.

Última actualización: 30 de noviembre de 2026.
