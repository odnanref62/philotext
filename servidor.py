# -*- coding: utf-8 -*-
"""servidor.py — backend del editor (Fase 1 + asistente IA coevolutivo).

Endpoints:
  GET  /                              -> editor (index.html)
  GET  /api/analizar?texto&lang       -> JSON (análisis completo)
  GET  /api/tei?texto&lang            -> TEI XML
  POST /api/chat                      -> asistente DeepSeek (SSE en streaming);
                                         con `analisis:true` inyecta el análisis
                                         morfosintáctico como contexto.

Configuración (variables de entorno o archivo .env):
  DEEPSEEK_API_KEY   (obligatoria para el chat)
  DEEPSEEK_BASE_URL  (por defecto https://api.deepseek.com)
  DEEPSEEK_MODEL     (por defecto deepseek-chat)

Ejecutar:
  source .venv/bin/activate
  uvicorn servidor:app --host 127.0.0.1 --port 8001
"""

import json
import os
from pathlib import Path

import httpx
from fastapi import FastAPI, Query
from fastapi.responses import FileResponse, HTMLResponse, PlainTextResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles

from conceptos import construir_grafo_coocurrencia, datos_cytoscape
from exportar import generar_html
from filo_pipeline import analizar_completo, analyze
from tei import a_tei


def _cargar_dotenv(path: Path) -> None:
    """Carga un .env simple (CLAVE=VALOR) sin sobrescribir el entorno."""
    if not path.exists():
        return
    for linea in path.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        os.environ.setdefault(clave.strip(), valor.strip().strip('"').strip("'"))


_cargar_dotenv(Path(__file__).parent / ".env")

DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com").rstrip("/")
DEEPSEEK_MODEL = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")

SYSTEM_PROMPT = (
    "Eres un asistente filológico y lingüístico integrado en un procesador de textos "
    "académico. Ayudas con etimologías, comentario y análisis de texto, morfosintaxis, "
    "variantes textuales, aparato crítico y cuestiones de edición. Trabajas con español, "
    "italiano, inglés, francés, alemán, portugués, ruso, latín y griego clásico. "
    "Responde con precisión y concisión, citando lemas y formas cuando corresponda. "
    "Cuando el usuario adjunte un documento o su análisis, úsalo como contexto. "
    "Habla en el idioma del usuario.\n"
    "Cuando te pidan REVISAR el análisis morfosintáctico adjunto, responde con una "
    "explicación breve y, al final, un bloque de código JSON delimitado por ```json que "
    "contenga {\"marcas\": [{\"lema\": \"...\", \"tipo\": \"...\", \"nota\": \"...\"}]}. "
    "Cada marca señala un lema o forma concreta tal como aparece en el análisis (usa el "
    "lema o la forma EXACTOS). 'tipo' clasifica la observación (p. ej. 'pos_dudosa', "
    "'lema_dudoso', 'variante', 'normalizacion')."
)

app = FastAPI(title="philotext")

EDITOR_DIR = Path(__file__).parent / "editor"
app.mount("/static", StaticFiles(directory=EDITOR_DIR), name="static")


@app.get("/", response_class=HTMLResponse)
def index():
    return FileResponse(EDITOR_DIR / "index.html")


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    # Silencia la petición automática del navegador (el icono real va en el <link>).
    return Response(status_code=204)


@app.post("/api/analizar")
def analizar(payload: dict):
    """Análisis completo en JSON (incluye offsets de caracteres por token)."""
    return analizar_completo(
        str(payload.get("texto", "")), str(payload.get("lang", "es")),
        n=2, top=10, incluir_stop=False,
    )


@app.post("/api/tei", response_class=PlainTextResponse)
def tei(payload: dict):
    """Serialización TEI XML del texto anotado."""
    return a_tei(str(payload.get("texto", "")), str(payload.get("lang", "es")))


@app.post("/api/exportar", response_class=HTMLResponse)
def exportar(payload: dict):
    """Documento HTML autocontenido con el texto anotado."""
    return generar_html(str(payload.get("texto", "")), str(payload.get("lang", "es")))


@app.post("/api/conceptos")
def conceptos(payload: dict):
    """Grafo de coocurrencias (mapa conceptual) listo para cytoscape.js."""
    texto = str(payload.get("texto", ""))
    lang = str(payload.get("lang", "es"))
    min_freq = int(payload.get("min_freq", 1))
    ventana = int(payload.get("ventana", 5))
    top = int(payload.get("top", 0))
    tokens = analyze(texto, lang)
    G = construir_grafo_coocurrencia(tokens, ventana=ventana, min_freq=min_freq)
    datos = datos_cytoscape(G)
    if top > 0:
        nodos = sorted(datos["nodos"], key=lambda n: n["grado"], reverse=True)[:top]
        ids = {n["id"] for n in nodos}
        datos["nodos"] = nodos
        datos["aristas"] = [a for a in datos["aristas"] if a["source"] in ids and a["target"] in ids]
    return datos


def _analisis_compacto(texto: str, lang: str) -> str:
    """Representación compacta del análisis (forma → lema · POS), para el prompt."""
    lineas = []
    for t in analyze(texto, lang):
        if t.is_punct:
            continue
        lineas.append(f"{t.text} → {t.lemma} · {t.pos}")
    return "\n".join(lineas)


def _mensajes(
    mensaje: str, texto: str, historial: list[dict], analisis_contexto: str = ""
) -> list[dict]:
    """Construye la lista de mensajes para la API (con documento y análisis)."""
    msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
    if texto:
        msgs.append({"role": "user", "content": f"Documento actual:\n<<<\n{texto[:12000]}\n>>>"})
    if analisis_contexto:
        msgs.append(
            {
                "role": "user",
                "content": (
                    "Análisis morfosintáctico del documento (forma → lema · POS):\n"
                    f"{analisis_contexto[:12000]}"
                ),
            }
        )
    if texto or analisis_contexto:
        msgs.append(
            {"role": "assistant", "content": "Entendido; he leído el documento y su análisis. ¿En qué te ayudo?"}
        )
    for m in historial[-20:]:
        rol = "assistant" if m.get("rol") == "assistant" else "user"
        contenido = str(m.get("contenido", ""))
        if contenido:
            msgs.append({"role": rol, "content": contenido})
    msgs.append({"role": "user", "content": mensaje})
    return msgs


def _sse(dato: dict) -> str:
    return f"data: {json.dumps(dato, ensure_ascii=False)}\n\n"


@app.post("/api/chat")
async def chat(payload: dict):
    mensaje = str(payload.get("mensaje", "")).strip()
    texto = str(payload.get("texto", "")).strip()
    lang = str(payload.get("lang", "es"))
    historial = payload.get("historial", []) or []
    incluir_analisis = bool(payload.get("analisis", False))

    analisis_contexto = ""
    if incluir_analisis and texto:
        try:
            analisis_contexto = _analisis_compacto(texto, lang)
        except Exception:
            analisis_contexto = ""

    async def generar():
        if not mensaje:
            yield _sse({"error": "Mensaje vacío."})
            yield _sse({"done": True})
            return
        if not DEEPSEEK_API_KEY:
            yield _sse({"error": "DEEPSEEK_API_KEY no configurada. Crea .env o expórtala (ver README)."})
            yield _sse({"done": True})
            return
        try:
            timeout = httpx.Timeout(connect=10.0, read=300.0, write=10.0, pool=10.0)
            async with httpx.AsyncClient(timeout=timeout) as client:
                async with client.stream(
                    "POST",
                    f"{DEEPSEEK_BASE_URL}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": DEEPSEEK_MODEL,
                        "messages": _mensajes(mensaje, texto, historial, analisis_contexto),
                        "stream": True,
                        "temperature": 0.3,
                    },
                ) as resp:
                    if resp.status_code != 200:
                        cuerpo = (await resp.aread()).decode(errors="replace")
                        yield _sse({"error": f"DeepSeek respondió {resp.status_code}: {cuerpo[:300]}"})
                        yield _sse({"done": True})
                        return
                    async for linea in resp.aiter_lines():
                        if not linea.startswith("data:"):
                            continue
                        dato = linea[5:].strip()
                        if dato == "[DONE]":
                            break
                        try:
                            trozo = json.loads(dato)
                            delta = trozo["choices"][0]["delta"].get("content", "")
                        except Exception:
                            continue
                        if delta:
                            yield _sse({"delta": delta})
                    yield _sse({"done": True})
        except Exception as exc:  # noqa: BLE001
            yield _sse({"error": f"Error al llamar a DeepSeek: {exc}"})
            yield _sse({"done": True})

    return StreamingResponse(generar(), media_type="text/event-stream")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8001)
