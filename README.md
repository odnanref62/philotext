# Procesador filológico para estudios lingüísticos — Fase 1 (+ IA)

Procesador de textos a medida para tareas filológicas y lingüísticas, pensado
para dialogar con NLTK, spaCy, n-gramas, mapas conceptuales y, ahora, un
**asistente de IA (DeepSeek)**.

> Arquitectura en 3 capas: texto canónico en **TEI XML**, motor de análisis en
> **Python (spaCy + NLTK + networkx)**, editor web sobre **ProseMirror +
> FastAPI**. El editor lleva un **panel de chat** que llama a la API de DeepSeek
> con el documento como contexto.

## Qué cubre

- **Análisis morfosintáctico** (spaCy) en **10 idiomas**: es, it, en, fr, de,
  pt, pl, ru, **latín** (LatinCy) y **griego clásico** (OdyCy).
- **Reconocimiento de escritura** (cirílico, hebreo, árabe, griego, latino) +
  **romanización orientativa** (etimologías).
- **n-gramas** (formas y lemas, con/sin stopwords) y **mapas conceptuales** por
  coocurrencias.
- **Modelo de documento TEI** (`tei.py`): serialización académica del análisis.
- **Editor** (ProseMirror + FastAPI) con **asistente IA** (chat con DeepSeek: explicar selección, etimología, revisar análisis, normalizar variantes, resumir y aparato crítico) e **interfaz en 8 idiomas** (es/it/en/fr/de/pt/pl/ru).
- **Persistencia y edición viva**: abrir (.txt/.tei) y guardar (TEI/TXT), y re-anotación automática al editar (con debounce).
- **Mapa conceptual interactivo** (cytoscape.js): nodos por lema, aristas por coocurrencia, arrastrable y con detalle al pulsar.
- **Capa de normalización histórica** (`normalizacion.py`): correcciones curadas de lema/POS para formas arcaicas (rocín→NOUN, Ojczyzno→NOUN…), marcadas en el editor.
- **Exportación HTML/PDF**: documento anotado autocontenido (colores, lemas, correcciones y leyenda), imprimible a PDF.

## Estructura

```
philotext/
├── .venv/                 # entorno virtual (Python 3.12, uv)
├── .python-version        # fija la versión de Python
├── requirements.txt       # dependencias (pip/uv)
├── .env.example           # plantilla para DEEPSEEK_API_KEY (copia a .env)
├── setup_models.sh        # descarga e instala TODOS los modelos
├── filo_pipeline.py       # MOTOR spaCy (análisis + n-gramas, 10 idiomas)
├── normalizacion.py       # capa de normalización para textos históricos
├── escritura.py           # reconocimiento de escritura + romanización
├── conceptos.py           # mapas conceptuales (grafo de coocurrencias)
├── tei.py                 # serialización a TEI XML (modelo de documento)
├── exportar.py            # exportación del documento anotado a HTML
├── servidor.py            # backend FastAPI (/api/analizar, /api/tei, /api/chat)
├── editor/                # frontend (ProseMirror + panel de chat)
│   ├── index.html         # carga bundle.js
│   ├── app.js             # fuente (ES modules)
│   ├── bundle.js          # empaquetado con esbuild (generado)
│   ├── favicon.svg
│   └── package.json       # prosemirror-* + esbuild
├── fase0_spike.ipynb      # notebook de validación (ya ejecutado)
└── corpus/                # textos de prueba (dominio público)
    └── … (10 idiomas + párrafo para el mapa)
```

## Instalación

```bash
cd philotext
uv venv --python 3.12 .venv          # ya creado
uv pip install -r requirements.txt

source .venv/bin/activate
bash setup_models.sh                 # descarga los 9 modelos

# Para el asistente IA: copia .env.example a .env y pon tu clave,
# o expórtala en tu shell:
#   cp .env.example .env  &&  edita .env con DEEPSEEK_API_KEY=sk-...
```

> **Nota sobre los modelos clásicos:** latín = **LatinCy** (`la_core_web_lg`),
> griego antiguo = **OdyCy** (`grc_odycy_joint_sm`), ambos de HuggingFace. OdyCy
> fue entrenado en spaCy 3.7.4 y se carga en 3.8 con un aviso `W095` inofensivo.

> **Nota de entorno (gotcha):** evita librerías que arrastren `scipy`/`numpy`
> antiguos (p. ej. CLTK): rompen `nltk`. Mantén `numpy>=2` y `scipy>=1.13`.

## Uso

**Editor web (con asistente IA):**

```bash
source .venv/bin/activate
uvicorn servidor:app --host 127.0.0.1 --port 8001
# abre http://127.0.0.1:8001
```

El panel derecho es el **asistente DeepSeek**. Escribe o usa los botones
*Explicar selección* / *Etimología de la selección* / *Revisar análisis*. Este último
envía el **análisis morfosintáctico** como contexto; la IA devuelve un bloque JSON
de marcas que se dibujan sobre el editor (pasa el ratón por encima para ver la nota).

Arriba tienes **Abrir** (.txt/.tei), **Guardar TEI**, **Guardar TXT** y **Mapa
conceptual** (grafo de coocurrencias interactivo); la re-anotación es automática
al editar (con un pequeño retardo).

> **Reconstruir el frontend** (solo si editas `editor/app.js`):
> `cd editor && npx esbuild app.js --bundle --format=iife --outfile=bundle.js`

Configuración del asistente (variables de entorno o `.env`):
`DEEPSEEK_API_KEY` (obligatoria), `DEEPSEEK_BASE_URL` (por defecto
`https://api.deepseek.com`), `DEEPSEEK_MODEL` (por defecto `deepseek-chat`).

**Motor / TEI por línea de comandos:**

```bash
python filo_pipeline.py es "En un lugar de la Mancha..."
python tei.py es "En un lugar de la Mancha..."
```

## El contrato del motor, el documento y la IA

- `filo_pipeline.analizar_completo(texto, lang, n, top, incluir_stop)` → JSON con
  tokens anotados (incluye `idx`/`end`) + n-gramas de formas y lemas.
- `tei.a_tei(texto, lang)` → documento **TEI XML** (`<s>`, `<w lemma pos msd>`, `<pc>`).
- `servidor.py` expone (POST, con el texto en el cuerpo JSON): `/api/analizar`,
  `/api/tei`, `/api/exportar`, `/api/conceptos` y `/api/chat` (SSE en streaming).
- `conceptos.construir_grafo_coocurrencia(...)` + `conceptos_clave`, export y dibujo.

## Hallazgos de calibración (acumulados)

1. Una sola ruta cubre 10 idiomas; los **lemas** agrupan flexión (`libros`→`libro`).
2. La **centralidad por coocurrencia** extrae los conceptos reales de un pasaje.
3. **Los modelos modernos degradan en texto histórico** (`rocín`→VERB,
   `ἀνεξέταστος`→VERB): mitigado con la **capa de normalización** (`normalizacion.py`).
4. El editor alinea anotaciones por offset (code points → UTF-16 + saltos de
   párrafo), válido para uno o varios párrafos.

## Hoja de ruta

- **Fase 0**: motor spaCy + NLTK, escrituras, 10 idiomas, lemas/stopwords, mapas. ✅
- **Fase 1**: modelo TEI + editor + **asistente IA (DeepSeek)**. ✅
- **Fase 2** (en curso): ✅ acciones de IA sobre el análisis, persistencia,
  re-anotación en vivo, mapa conceptual interactivo y **capa de normalización
  histórica**. Pendiente: historial/git.
- **Fase 3** (en curso): ✅ exportación HTML/PDF del documento anotado. Pendiente:
  material didáctico y versión descargable.

## Distribución (GitHub y uso compartido)

El proyecto está preparado para subirse a GitHub y distribuirse.

**Opción A — instalador de un comando** (Linux/macOS):

```bash
bash instalar.sh
# crea .venv, instala dependencias y descarga los modelos
```

**Opción B — Docker** (cualquier SO con Docker):

```bash
docker build -t philotext .
docker run -p 8001:8001 -e DEEPSEEK_API_KEY=sk-... philotext
```

**Subir a GitHub** (la primera vez):

```bash
git init
git add .
git commit -m "philotext: procesador filológico con IA"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/philotext.git
git push -u origin main
```

> El repositorio incluye `editor/bundle.js` ya compilado: los alumnos no
> necesitan Node/npm; solo Python (instalador) o Docker. Si editas
> `editor/app.js`, recompila con `cd editor && npx esbuild app.js --bundle
> --format=iife --outfile=bundle.js` y vuelve a subir el cambio.

## Citar / difusión académica

El software es citable como producto de investigación. Los metadatos completos
(resumen ES/EN, palabras clave y cita) están en [METADATOS.md](METADATOS.md) y la
cita estructurada en [CITATION.cff](CITATION.cff).

Cita sugerida (APA):

> Martínez de Carnero Calzada, F. (2026). *philotext: procesador filológico con
> asistencia de IA* (v0.1.0) [Software]. https://github.com/odnanref62/philotext

Para obtener un **DOI** (recomendado): conecta el repositorio a
[Zenodo](https://zenodo.org) y publica una *release*; Zenodo la archiva y asigna
el DOI, que luego referencias en ORCID, IRIS, ResearchGate y el CV.
