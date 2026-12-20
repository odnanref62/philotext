# -*- coding: utf-8 -*-
"""filo_pipeline.py — núcleo reutilizable del procesador filológico.

FASE 0 (spike). Este módulo es el "motor" de análisis lingüístico. Es
independiente del notebook: aquí dentro viven las funciones que, más
adelante, el editor web (ProseMirror + FastAPI) consumirá tal cual.

Qué hace ahora mismo:
  1. Carga (con caché) un modelo spaCy por idioma.
  2. Anota un texto: token, lema, POS, rasgos morfológicos y dependencia.
  3. Calcula n-gramas (formas o lemas) con NLTK.

Idiomas soportados: es, it, en, fr, de, pt, ru (modelos oficiales) más
latín (LatinCy) y griego clásico (OdyCy), modelos comunitarios de spaCy.
Sumar un idioma nuevo = añadir una entrada en LANGUAGE_MODELS; el resto
del código no cambia.
"""

from __future__ import annotations

import sys
from collections import Counter
from dataclasses import asdict, dataclass
from typing import Iterable

import spacy
from nltk.util import ngrams as _nltk_ngrams

from normalizacion import corregir

# ---------------------------------------------------------------------------
# 1. Registro de idiomas -> modelo spaCy
# ---------------------------------------------------------------------------
LANGUAGE_MODELS: dict[str, str] = {
    "es": "es_core_news_sm",
    "it": "it_core_news_sm",
    "en": "en_core_web_sm",
    "fr": "fr_core_news_sm",
    "de": "de_core_news_sm",
    "pt": "pt_core_news_sm",
    "pl": "pl_core_news_sm",
    "ru": "ru_core_news_sm",
    # Modelos comunitarios spaCy (Fase 0.1), alojados en HuggingFace:
    "la": "la_core_web_lg",       # LatinCy
    "grc": "grc_odycy_joint_sm",  # OdyCy (griego antiguo)
}

LANGUAGE_NAMES: dict[str, str] = {
    "es": "español",
    "it": "italiano",
    "en": "inglés",
    "fr": "francés",
    "de": "alemán",
    "pt": "portugués",
    "pl": "polaco",
    "ru": "ruso",
    "la": "latín",
    "grc": "griego clásico",
}

_nlp_cache: dict[str, "spacy.Language"] = {}


def load_nlp(lang: str) -> "spacy.Language":
    """Carga (con caché) el modelo spaCy de un idioma.

    La caché evita recargar el modelo en cada llamada, algo clave cuando
    el módulo se use desde un servicio web con varias peticiones.
    """
    model = LANGUAGE_MODELS.get(lang)
    if model is None:
        raise ValueError(f"Idioma no registrado en LANGUAGE_MODELS: {lang!r}")

    if lang not in _nlp_cache:
        try:
            _nlp_cache[lang] = spacy.load(model)
        except OSError as exc:  # modelo no descargado
            raise OSError(
                f"No se encontró el modelo '{model}'. Instálalo con: "
                f"python -m spacy download {model}"
            ) from exc
    return _nlp_cache[lang]


# ---------------------------------------------------------------------------
# 2. Análisis con spaCy
# ---------------------------------------------------------------------------
@dataclass
class TokenInfo:
    """Una fila de la tabla de análisis de un único token."""

    i: int          # posición en el documento
    idx: int        # offset inicial UTF-16 (para el editor)
    end: int        # offset final UTF-16 (para el editor)
    text: str       # forma superficial (tal como aparece)
    lemma: str      # lema (forma de diccionario)
    pos: str        # categoría (NOUN, VERB, ADJ, DET...)
    pos_detail: str  # etiqueta fina específica del idioma
    morph: str      # rasgos morfológicos (género, número, tiempo...)
    dep: str        # relación sintáctica (nsubj, obj, root...)
    is_punct: bool
    is_stop: bool
    corregido: bool = False  # corregido por la capa de normalización
    nota: str = ""            # motivo de la corrección


def _a_utf16(text: str, idx_codepoints: int) -> int:
    """Convierte un índice en code points (spaCy/Python) a índice UTF-16.

    ProSeMirror/JavaScript indexan por unidades de código UTF-16, mientras que
    spaCy y Python lo hacen por code points. Para texto con caracteres fuera del
    plano básico (U+10000+), difieren en 1 por cada carácter de ese tipo.
    """
    return idx_codepoints + sum(1 for ch in text[:idx_codepoints] if ord(ch) > 0xFFFF)


def analyze(text: str, lang: str) -> list[TokenInfo]:
    """Anota un texto con spaCy y devuelve la lista de tokens (con normalización histórica)."""
    nlp = load_nlp(lang)
    doc = nlp(text)
    tokens = [
        TokenInfo(
            i=tok.i,
            idx=_a_utf16(text, tok.idx),
            end=_a_utf16(text, tok.idx + len(tok.text)),
            text=tok.text,
            lemma=tok.lemma_,
            pos=tok.pos_,
            pos_detail=tok.tag_,
            morph=str(tok.morph),
            dep=tok.dep_,
            is_punct=tok.is_punct,
            is_stop=tok.is_stop,
        )
        for tok in doc
    ]
    return corregir(tokens, lang)


def formas(tokens: Iterable[TokenInfo], incluir_stop: bool = True) -> list[str]:
    """Formas superficiales (texto) sin puntuación, para n-gramas."""
    return [t.text for t in tokens if not t.is_punct and (incluir_stop or not t.is_stop)]


def lemas(tokens: Iterable[TokenInfo], incluir_stop: bool = True) -> list[str]:
    """Lemas sin puntuación, para n-gramas normalizados."""
    return [t.lemma for t in tokens if not t.is_punct and (incluir_stop or not t.is_stop)]


# ---------------------------------------------------------------------------
# 3. n-gramas con NLTK
# ---------------------------------------------------------------------------
def ngramas(secuencia: list[str], n: int) -> list[tuple[str, ...]]:
    """Genera la lista de n-gramas de una secuencia de strings."""
    return list(_nltk_ngrams(secuencia, n))


def ngramas_frecuentes(
    secuencia: list[str], n: int, top: int = 10
) -> list[tuple[tuple[str, ...], int]]:
    """Devuelve los n-gramas más frecuentes: [(n-grama, frecuencia), ...]."""
    return Counter(_nltk_ngrams(secuencia, n)).most_common(top)


# ---------------------------------------------------------------------------
# 4. Pipeline completo, listo para serializar a JSON (futuro API)
# ---------------------------------------------------------------------------
def analizar_completo(
    text: str, lang: str, n: int = 2, top: int = 10, incluir_stop: bool = True
) -> dict:
    """Ejecuta el pipeline completo y devuelve un dict serializable a JSON.

    Este es el contrato que, en la Fase 2, el endpoint FastAPI devolverá
    al editor web. Mantenerlo aquí centraliza la lógica y permite probarla
    sin interfaz.

    Devuelve n-gramas de **formas** (`ngramas_<n>`) y de **lemas**
    (`ngramas_<n>_lemas`). `incluir_stop=False` excluye las palabras vacías
    (stopwords) del modelo, útil para n-gramas con contenido léxico.
    """
    tokens = analyze(text, lang)
    formas_lista = formas(tokens, incluir_stop)
    lemas_lista = lemas(tokens, incluir_stop)
    return {
        "lang": lang,
        "lengua": LANGUAGE_NAMES.get(lang, lang),
        "n_tokens": len(tokens),
        "tokens": [asdict(t) for t in tokens],
        f"ngramas_{n}": [
            {"ngrama": " ".join(g), "frecuencia": c}
            for g, c in ngramas_frecuentes(formas_lista, n, top)
        ],
        f"ngramas_{n}_lemas": [
            {"ngrama": " ".join(g), "frecuencia": c}
            for g, c in ngramas_frecuentes(lemas_lista, n, top)
        ],
    }


# ---------------------------------------------------------------------------
# 5. Modo CLI (para validar sin notebook)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import json

    if len(sys.argv) < 3:
        print("Uso: python filo_pipeline.py <lang> <texto> [n]")
        print("Ejemplo: python filo_pipeline.py es 'En un lugar de la Mancha...' 2")
        sys.exit(1)

    _lang = sys.argv[1]
    _texto = sys.argv[2]
    _n = int(sys.argv[3]) if len(sys.argv) > 3 else 2

    resultado = analizar_completo(_texto, _lang, _n)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
