<p align="center">
  <img src="assets/logo.png" alt="tarpit-guard logo" width="120">
</p>

<h1 align="center">tarpit-guard</h1>

<p align="center"><strong>Detecta el tarpit, detente y no quemes tokens.</strong></p>

<p align="center">
  <a href="https://github.com/ManiraM-1/tarpit-guard/actions/workflows/ci.yml"><img src="https://github.com/ManiraM-1/tarpit-guard/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://pypi.org/project/tarpit-guard/"><img src="https://img.shields.io/pypi/v/tarpit-guard" alt="PyPI"></a>
  <a href="https://pypi.org/project/tarpit-guard/"><img src="https://img.shields.io/pypi/pyversions/tarpit-guard" alt="Python"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License: MIT"></a>
</p>

<p align="center">
  <img src="assets/demo.gif" alt="Demo: tarpit-guard deja pasar dos archivos normales y marca como tarpit un archivo endurecido con BLA" width="720">
</p>

<p align="center"><strong>Encuéntralo en</strong></p>

<p align="center">
  <a href="https://mcprush.com/to/tarpit-guard-mcp?ref=badge"><img src="https://mcprush.com/badge/tarpit-guard-mcp/card.svg" alt="Tarpit Guard MCP on mcprush" height="130"></a>
  <a href="https://glama.ai/mcp/servers/ManiraM-1/tarpit-guard"><img src="https://glama.ai/mcp/servers/ManiraM-1/tarpit-guard/badges/card.svg" alt="tarpit-guard MCP server on Glama" height="130"></a>
</p>

<p align="center">
  <a href="https://registry.modelcontextprotocol.io/v0/servers?search=io.github.ManiraM-1/tarpit-guard"><img src="https://img.shields.io/badge/MCP%20Registry-listed-0A66C2?style=for-the-badge&amp;logo=modelcontextprotocol&amp;logoColor=white" alt="Official MCP Registry: listed"></a>
  <a href="https://alternativeto.net/software/tarpit-guard/about/?utm_source=badge&amp;utm_medium=referral"><img src="https://alternativeto.net/static/badges/badge-compact-color.svg" alt="tarpit-guard | AlternativeTo" height="28"></a>
  <a href="https://maniram.hashnode.dev/why-i-built-tarpit-guard-spotting-ai-tarpits-before-your-agent-burns-tokens"><img src="https://img.shields.io/badge/Hashnode-why%20I%20built%20it-2962FF?style=for-the-badge&amp;logo=hashnode&amp;logoColor=white" alt="Hashnode: why I built it"></a>
</p>

[English](README.md) | **Español**

> Esta es una traducción del [README en inglés](README.md), que es la fuente oficial. Puede quedarse atrás frente al original; si algo no coincide, vale lo que diga la versión en inglés.

**Un control previo para agentes de IA que analizan código.** Le pone un puntaje a un archivo o a un repositorio según las señales de *endurecimiento contra el análisis* hecho a propósito, es decir, los trucos de ofuscación y de "quema de tokens" que herramientas como [BLA](https://github.com/qybaihe/bla) aplican para que la ingeniería inversa con IA salga cara. Y le dice al agente, **antes de que gaste su presupuesto**, si el archivo es un tarpit (una trampa hecha para gastar tokens) y qué le conviene hacer.

> Una revisión de ~1K tokens que evita un error de 60K tokens.

**Probado con 219 archivos reales:** detecta 132 de 132 archivos ofuscados y no marca por error ninguna de 87 bibliotecas normales. [Mira la comparación](#comparación).

**Las contribuciones son bienvenidas**, en especial muestras reales que amplíen el corpus de pruebas. Consulta [Cómo contribuir](#cómo-contribuir) o toma un [good first issue](https://github.com/ManiraM-1/tarpit-guard/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22).

---

## Contenido

- [El problema](#el-problema)
- [Qué es y hasta dónde llega](#qué-es-y-hasta-dónde-llega)
- [Cómo funciona](#cómo-funciona)
- [Señales](#señales)
- [Huellas de herramientas](#huellas-de-herramientas)
- [Puntaje y umbrales](#puntaje-y-umbrales)
- [Instalación](#instalación)
- [Uso por línea de comandos](#uso-por-línea-de-comandos)
- [Uso en CI](#uso-en-ci)
- [Uso en Claude](#uso-en-claude)
- [Uso por MCP (para agentes)](#uso-por-mcp-para-agentes)
- [Ejemplo de salida](#ejemplo-de-salida)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Limitaciones y falsos positivos](#limitaciones-y-falsos-positivos)
- [Hoja de ruta](#hoja-de-ruta)
- [Preguntas frecuentes](#preguntas-frecuentes)
- [Cómo contribuir](#cómo-contribuir)
- [Política de privacidad](#política-de-privacidad)
- [Licencia](#licencia)

---

## El problema

Las herramientas de endurecimiento de código protegen el software volviéndolo hostil al análisis estático. Un archivo fuente pequeño y legible se transforma en uno grande y confuso a propósito, que se sigue comportando exactamente igual:

| | Original | Endurecido |
|---|---|---|
| Tamaño | 418 B | 184 KB (**~440x**) |
| Líneas | 15 | 2.998 |
| Texto secreto legible | sí | no (cifrado) |
| Salida al ejecutarlo | idéntica | idéntica |

El archivo endurecido rellena la lógica real con funciones señuelo, esconde las ramas detrás de cálculos de predicados opacos, cifra los textos literales detrás de bucles que los decodifican en tiempo de ejecución y siembra "canarios" de jerga escritos justamente para despistar al agente que lo lee.

Para un agente de IA, la trampa es el costo. Si lee y rastrea todo, quema tokens de entrada en la lectura y tokens de razonamiento en callejones sin salida, y muchas veces igual llega a una conclusión equivocada. La defensa barata consiste en **detectar el tarpit primero y detenerse**, sin intentar ganarle a la ofuscación analizando más: no leerlo, no rastrearlo, saltarlo o pasárselo a una persona. Una revisión de ~1K tokens reemplaza un callejón sin salida de 60K tokens.

`tarpit-guard` es ese paso de detección.

---

## Qué es y hasta dónde llega

**Es** un detector y un filtro de triaje. Responde una sola pregunta: *¿esto parece endurecido a propósito y, si es así, cuál es el camino más barato?* Devuelve un puntaje, las señales que se activaron y una estrategia recomendada.

**No es** un desofuscador, ni un crackeador, ni un extractor de secretos. Nunca revierte la protección de nadie ni recupera valores ocultos. Esa es justamente la ingeniería inversa que estas herramientas de endurecimiento buscan impedir, y construirla convertiría este proyecto en aquello sobre lo que quiere advertir. El límite es deliberado y permanente: `tarpit-guard` lee la *forma*, nunca el *significado*.

---

## Cómo funciona

El motor usa solo la biblioteca estándar de Python. Sin dependencias, sin red y sin nada que instalar para el núcleo. Corre por completo sobre texto local.

1. **Barrido del repositorio** (modo directorio): recorre el árbol, salta `node_modules`, `.git`, `dist`, `build` y similares, y busca huellas de herramientas.
2. **Análisis por archivo**: para cada archivo candidato calcula un conjunto de señales estructurales y estadísticas baratas a partir del texto crudo. Sin ejecutar nada y sin analizar sintácticamente código no confiable.
3. **Puntaje ponderado**: combina las señales en un puntaje de 0 a 100 y una confianza que depende de cuántas señales independientes se activaron.
4. **Veredicto**: por encima del umbral, el archivo es un tarpit. El motor devuelve la evidencia y una estrategia recomendada, sin una pila de datos extraídos.

Como cada señal es un conteo o una proporción sobre el texto, la revisión cuesta órdenes de magnitud menos que el análisis que protege.

---

## Señales

La detección se basa en señales que el código benigno, incluso el muy minificado, prácticamente nunca produce. Esto es deliberado. Notar que un archivo fue *generado por una máquina* es fácil, y los bundles minificados también lo son; lo difícil es distinguir la ofuscación *hostil* de la minificación *ordinaria*. El tamaño y el largo de las líneas, a propósito, **no** son señales principales, porque eso es exactamente lo que dispara la minificación.

| Señal | Peso | Qué detecta |
|---|---:|---|
| `opaque_predicate_density` | 0.28 | cadenas de tautologías con `Math.imul` que esconden ramas reales detrás de cálculos siempre verdaderos (BLA) |
| `hex_identifier_array` | 0.28 | arreglos densos de identificadores `_0x...` (familia javascript-obfuscator) |
| `decoder_loops` | 0.22 | bucles con `fromCharCode` + `charCodeAt` que reconstruyen textos literales cifrados en tiempo de ejecución (solo suma al puntaje; las bibliotecas de texto, zip y criptografía también los usan) |
| `obfuscator_control_tricks` | 0.12 | trucos de autodefensa y de flujo de control (`!![]`, despacho con `.split('\|')`) |
| `decoy_vocabulary_density` | 0.06 | grupos de jerga sembrada (enclave / attestation / TPM / canary) para despistar al lector |
| `garbled_identifier_ratio` | 0.04 | nombres alterados como `encodeFrozenScopeV4ue7` |

Además del puntaje ponderado, cuatro **marcadores categóricos** imponen un piso decisivo, porque son firmas prácticamente imposibles en código escrito a mano o solo minificado: un arreglo denso de identificadores `_0x`, valores booleanos y `undefined` escritos como literales hexadecimales (`!0x1`, `void 0x0`, la marca de js-confuser), cadenas de predicados opacos con `Math.imul` o trucos de autodefensa `!![]` repetidos. Con uno solo presente, el archivo pasa la línea.

En cambio, un archivo **dominado por identificadores de 1 o 2 caracteres** (la marca de la minificación: del 60 al 70 % en las versiones de jQuery y Lodash, frente a cerca del 10 % en los archivos hostiles) y **sin ninguno** de esos marcadores se reconoce como minificación benigna y su puntaje se limita a un valor bajo, con la estrategia "lee el código original o un source map, no el bundle".

El bloque `evidence` muestra los conteos crudos (`Math.imul`, identificadores hexadecimales, pares decodificadores, apariciones de señuelos, proporción de identificadores cortos, etc.) para que una persona o un agente pueda comprobar *por qué* un archivo obtuvo ese puntaje.

---

## Huellas de herramientas

Algunos artefactos son, por sí solos, una evidencia casi segura de endurecimiento deliberado, sin importar el contenido de los archivos. Los escaneos de directorio los reportan aparte como una señal fuerte e independiente:

| Huella | Herramienta |
|---|---|
| directorio `.bla-hardened/` | BLA |
| `.blarc` | BLA |
| `bla-harden-summary.json` | BLA |
| Directorio `pyarmor_runtime_[0-9a-fA-F]{6}/` | PyArmor |
| `pyarmor_runtime.pyd` | PyArmor |
| Directorio `pytransform/` (runtime heredado) | PyArmor |

El mapa de huellas es una tabla simple en `detector.py` y está pensado para crecer a medida que se cataloguen más herramientas de endurecimiento.

---

## Puntaje y umbrales

- **Puntaje**: de 0 a 100, la suma ponderada de las señales.
- **Confianza**: sube con el número de señales independientes que pasan su propio punto medio. Cuatro o más significan confianza total.
- **Umbral**: **55** por defecto. Desde ese valor, `hardened` es verdadero. Se ajusta con `--threshold` (CLI) o con el argumento `threshold` (MCP).

### Evaluación

`eval_corpus.py` puntúa un corpus etiquetado (`corpus/`) de código fuente limpio, bundles minificados reales y ofuscación hostil, y reporta falsos positivos y falsos negativos. También sirve como prueba de regresión (sale con un código distinto de cero ante cualquier fallo).

Resultados de la v0.2 (umbral 55):

| Grupo | Archivo | Puntaje | Veredicto |
|---|---|---:|---|
| limpio | jquery.source.js / lodash.source.js | 0.0 | ok |
| limpio | detector.py (contiene la lista de palabras señuelo) | 9.5 | ok |
| minificado | jquery.min.js | 0.0 | ok |
| minificado | lodash.min.js | 0.0 | ok |
| minificado | pako.min.js (usa mucho `fromCharCode`) | 22.0 | ok |
| ofuscado | bla_hardened_app.js | 78.0 | **TARPIT** |
| ofuscado | js-confuser_sample.js | 78.0 | **TARPIT** |
| ofuscado | js-obfuscator_sample.js | 85.0 | **TARPIT** |
| ofuscado | pyarmor_sample.py | 85.0 | **TARPIT** |

**0 falsos positivos, 0 falsos negativos.** El puntaje benigno más alto es 22.0 y el hostil más bajo es 78.0, un margen de **+56**. Para una prueba mucho más grande con bibliotecas reales, consulta [benchmark/](benchmark/). (Para comparar, la v0.1 dependía del tamaño del archivo y le daba a jQuery minificado un puntaje *mayor* que a un archivo ofuscado real. Este corpus existe para evitar que esa regresión vuelva.)

### Comparación

<p align="center">
  <img src="assets/benchmark.png" alt="Benchmark: tarpit-guard detecta 132 de 132 archivos ofuscados con 0 de 87 falsas alarmas; obfuscation-detector detecta 96 de 132 con 47 de 87 falsas alarmas" width="720">
</p>

Ambas herramientas analizaron los mismos 219 archivos JavaScript con su configuración por defecto: 132 archivos generados por tres ofuscadores reales y 87 archivos normales de bibliotecas populares de npm. El método completo, las advertencias y cómo repetirlo con un solo comando están en [benchmark/](benchmark/).

---

## Instalación

Desde PyPI:

```bash
pip install tarpit-guard          # core CLI, standard library only
pip install "tarpit-guard[mcp]"   # adds the FastMCP server (fastmcp>=2.0)
```

O ejecútalo sin instalar (necesita pipx):

```bash
pipx run tarpit-guard path/to/code
```

Para desarrollo (desde un clon):

```bash
git clone https://github.com/ManiraM-1/tarpit-guard.git
cd tarpit-guard
pip install -e ".[mcp]"
```

Requiere Python 3.9 o superior.

---

## Uso por línea de comandos

```bash
tarpit-guard path/to/file.js            # score a single file
tarpit-guard path/to/repo               # scan a tree + report fingerprints
tarpit-guard path/to/repo --quiet       # only show flagged files
tarpit-guard path/to/repo --json        # machine-readable report
tarpit-guard path/to/repo --threshold 45
tarpit-guard --mcp                      # start the MCP server instead (needs the [mcp] extra)

python -m tarpit_guard.cli path/to/file.js   # if the console script is not on PATH
```

Consulta [`SCHEMA.md`](SCHEMA.md) para ver el contrato fijo del esquema de salida de `--json` y de MCP.

**Los códigos de salida** lo vuelven un filtro de CI listo para usar:

| Código | Significado |
|---:|---|
| `0` | no se marcó nada |
| `1` | se encontró al menos un tarpit |
| `2` | no se encontró la ruta |

```yaml
# e.g. fail a job if a dependency ships hardened artifacts
- run: tarpit-guard ./vendor --quiet
```

## Uso en CI

En el modo normal (sin JSON), la CLI sale con `1` cuando marca al menos un archivo y con `0` cuando no marca ninguno, así que puede frenar un build directamente. `--quiet` solo cambia lo que se imprime (muestra los archivos marcados) y no cambia el código de salida. `--json` siempre sale con `0`, así que un job en modo JSON tiene que leer por su cuenta el conteo `flagged` si necesita hacer fallar el build.

```yaml
name: tarpit-guard
on: [pull_request]
jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pipx run tarpit-guard . --quiet
```

---

## Uso en Claude

**Claude Desktop (un clic y nada más que instalar).** Descarga `tarpit-guard-<version>.mcpb` del [último release](https://github.com/ManiraM-1/tarpit-guard/releases/latest) y haz doble clic, o arrástralo a la ventana de Claude Desktop. También puedes abrir **Settings > Extensions > Advanced settings > Install Extension...** y elegir el archivo. Claude Desktop instala Python y las dependencias por ti.

**Claude Code.** Instala el plugin desde este repositorio. Agrega una skill `tarpit-check` que le indica a Claude que ejecute la CLI de `tarpit-guard` antes de leer código sospechoso:

```
/plugin install tarpit-guard --marketplace ManiraM-1/tarpit-guard
```

La extensión le da a Claude las tres herramientas MCP de abajo; la skill del plugin hace las mismas revisiones por medio de la CLI. Después pide, por ejemplo, "revisa si vendor/app.min.js es un tarpit antes de leerlo". Para armar la extensión tú mismo, ejecuta `mcpb/build.sh` (necesita Node.js y Python 3.11 o superior).

---

## Uso por MCP (para agentes)

Instálalo con el extra de MCP y luego ejecuta el servidor por stdio:

```bash
pip install "tarpit-guard[mcp]"
tarpit-guard-mcp            # or: tarpit-guard --mcp, or: python -m tarpit_guard.mcp_server
```

Para agregarlo a un cliente MCP como Claude Desktop, Cursor o VS Code, usa esta configuración. Necesita [uv](https://docs.astral.sh/uv/) y no hace falta instalar nada antes:

```json
{
  "mcpServers": {
    "tarpit-guard": {
      "command": "uvx",
      "args": ["--from", "tarpit-guard[mcp]", "tarpit-guard-mcp"]
    }
  }
}
```

O ejecútalo en Docker, montando en solo lectura el código que quieres revisar:

```bash
docker build -t tarpit-guard .
docker run -i --rm -v "$PWD:/work:ro" tarpit-guard
```

Expone tres herramientas de solo lectura:

| Herramienta | Uso |
|---|---|
| `check_file(path)` | puntúa un archivo antes de leerlo |
| `check_source(text, label)` | puntúa un fragmento de texto sin tocar el disco |
| `scan_repo(root, threshold)` | recorre un árbol buscando huellas y archivos tarpit |

**El ciclo esperado del agente:**

```
encounter unfamiliar file
        |
        v
  check_file(path)
        |
  hardened? --no--> analyze normally
        |
       yes
        |
        v
  stop: don't read or trace it,
  skip the file, or flag it
  for a human
```

El filtro convierte "leer todo y cruzar los dedos" en una decisión deliberada y con presupuesto.

---

## Ejemplo de salida

```
$ tarpit-guard ./BLA

Tool fingerprints found (strong signal of deliberate hardening):
  [bla] dir: ./BLA/.bla-hardened
  [bla] file: ./BLA/.blarc
  [bla] file: ./BLA/.bla-hardened/bla-harden-summary.json

[TARPIT] score=   78 conf=1.00  ./BLA/.bla-hardened/app.js
         182865B / 2998 lines, Math.imul x246, decoder_pairs=8, garbled_idents=190, decoy_hits=487
         fired: opaque_predicate_density, decoder_loops, decoy_vocabulary_density
         -> Treat as a tarpit. Stop here: do not read, trace, or try to deobfuscate
            this file. Skip it and move on, or flag it for a human.
[ok] score=  0.0 conf=0.00  ./BLA/app.js
```

---

## Estructura del proyecto

```
tarpit-guard/
|- pyproject.toml
|- README.md
|- LICENSE
|- .gitignore
|- eval_corpus.py         # scores corpus/, reports false positives/negatives
|- corpus/                # labelled samples: clean / minified / obfuscated
|- tarpit_guard/
   |- __init__.py         # public API: analyze_file, analyze_text, repo_fingerprints
   |- detector.py         # scoring engine (stdlib only)
   |- cli.py              # command-line entry point
   |- mcp_server.py       # FastMCP wrapper
|- mcpb/                  # Claude Desktop extension: manifest, icon, build.sh
|- plugin/                # Claude plugin: tarpit-check skill (Markdown only)
```

---

## Limitaciones y falsos positivos

Esta es una heurística v0.2, y ser honestos sobre sus límites importa más que una presentación impecable:

- **Probado, pero con un conjunto finito.** El [benchmark](benchmark/) cubre 92 archivos reales de bibliotecas y 114 archivos ofuscados con cuatro herramientas (BLA, javascript-obfuscator, js-confuser, PyArmor), sin falsas alarmas ni omisiones con el umbral por defecto. Dos de las reglas se ajustaron al construir ese benchmark, así que tómalo como evidencia sólida, no como prueba. Ofuscadores que nunca ha visto todavía pueden pasar, y las nuevas falsas alarmas son bienvenidas como issues.
- **Distinguir lo minificado de lo endurecido está cubierto, pero no resuelto.** La v0.2 deja pasar correctamente jQuery y Lodash minificados y marca los dos ofuscadores, usando el predominio de identificadores cortos más los marcadores categóricos. Un bundler exótico o un ofuscador que imite la minificación a propósito todavía podría engañarlo, y contra eso protege hacer crecer el corpus.
- **Solo estático.** Lee el archivo como texto. No ejecuta, ni debe ejecutar, nada de lo que escanea.
- **Los umbrales son empíricos.** 55 es el valor por defecto, con un margen estable entre cerca de 10 y cerca de 77 en el corpus actual, pero se ajustó con pruebas y no se dedujo de una fórmula. Cuenta con revisarlo según el lenguaje y el proyecto.

---

## Hoja de ruta

- [x] Corpus de falsos positivos: muestras normales, minificadas y ofuscadas para calibrar (`corpus/`, `eval_corpus.py`).
- [x] Detectar una segunda familia de herramientas de endurecimiento (javascript-obfuscator) además de BLA.
- [x] Separar la ofuscación hostil de la minificación ordinaria.
- [ ] Más huellas de herramientas (firmas de webpack/terser, variantes de obfuscator.io).
- [ ] Hacer crecer el corpus (más bundles reales, más ofuscadores) y fijar los umbrales con base en él.
- [ ] Perfiles de señales por lenguaje (JS/TS, Python, código de enlace de WASM).

---

## Preguntas frecuentes

**¿Esto rompe o vence a BLA?** No. Detecta que hay endurecimiento y recomienda una estrategia más barata. Nunca revierte la protección ni extrae secretos.

**¿Es real eso de "quemar todos los tokens de la IA"?** En parte. El endurecimiento sí sube el costo del análisis *estático* y sí esconde los textos secretos. No siempre agota un presupuesto, pero sí lo desperdicia casi siempre: un agente que lee y rastrea un archivo endurecido gasta mucho y muchas veces igual llega a la conclusión equivocada. `tarpit-guard` existe para que el agente lo note temprano y se detenga.

**¿Por qué el núcleo usa solo la biblioteca estándar?** Por portabilidad y para que se pueda auditar. Lo que inspecciona código no confiable debe ser pequeño, sin dependencias y fácil de leer.

---

## Cómo contribuir

Las contribuciones son muy bienvenidas. El proyecto está empezando, y la ayuda más valiosa son los **datos**, tanto como el código. Un detector es tan bueno como el corpus con el que se prueba. Consulta [`CONTRIBUTING.md`](CONTRIBUTING.md) para la guía completa.

**Buenas primeras contribuciones:**

- **Agregar una muestra al corpus.** Pon un archivo real en `corpus/clean/`, `corpus/minified/` o `corpus/obfuscated/` y ejecuta `python eval_corpus.py`. Si clasifica mal tu muestra, es un error real y útil. Abre un issue o un PR con el archivo y su etiqueta correcta.
- **Agregar una huella de herramienta.** Si conoces los artefactos que delatan a otro ofuscador (archivos de configuración, carpetas de salida, patrones de identificadores), agrégalos a `FINGERPRINT_FILES` / `FINGERPRINT_DIRS` o como una señal nueva en `detector.py`.
- **Reportar un falso positivo.** Si `tarpit-guard` marca código legítimo (un bundler en particular, un lenguaje que maneja mal), eso es justo lo que queremos saber: una muestra y el puntaje que obtuvo.
- **Perfiles por lenguaje.** Hoy las señales están pensadas para JS. Python, el código de enlace de WASM y otros podrían tener su propio ajuste.

¿Es tu primera vez aquí? Revisa los [good first issues](https://github.com/ManiraM-1/tarpit-guard/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22). Lee también el [Código de conducta](CODE_OF_CONDUCT.md). Para reportar un problema de seguridad en privado, consulta [SECURITY.md](SECURITY.md). Las notas de cada versión están en [CHANGELOG.md](CHANGELOG.md).

**Regla base:** esto es un *detector* y no un desofuscador. Los PR que reviertan, quiten o extraigan secretos de código endurecido están fuera del alcance y no se van a fusionar. La herramienta lee la forma, nunca el significado.

**Flujo de trabajo:** haz un fork, crea una rama, asegúrate de que `python eval_corpus.py` siga saliendo limpio (0 falsos positivos y 0 falsos negativos) y abre un PR que describa qué cambiaste y por qué. Todo comportamiento de detección nuevo debe venir con una muestra del corpus que lo demuestre.

---

## Política de privacidad

tarpit-guard no recolecta datos. Corre en local, no hace peticiones de red mientras se ejecuta y no guarda nada. Al instalarlo se descargan paquetes de PyPI. Política completa: [PRIVACY.md](PRIVACY.md).

---

## Licencia

MIT (consulta [`LICENSE`](LICENSE)).
