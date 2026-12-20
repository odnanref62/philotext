# -*- coding: utf-8 -*-
"""escritura.py — reconocimiento de escritura, tokenización y romanización.

FASE 0.1. Capa "de escritura" del procesador, independiente del análisis
morfológico (filo_pipeline.py). Sirve para etimologías: reconocer en qué
alfabeto está una palabra/texto (latino, griego, cirílico, hebreo, árabe),
segmentarlo en unidades y ofrecer una romanización de referencia.

Principios:
- El reconocimiento es **determinista por rangos Unicode** (sin ML): robusto
  también para palabras sueltas, donde un detector de idioma fallaría.
- La romanización es **orientativa y simplificada** (no sigue una norma
  oficial ALA-LC / ISO 9): sirve para leer el término, no para edición crítica.
- Todo es **stdlib puro** (sin dependencias), pensando en una futura versión
  descargable y autocontenida.
"""

from __future__ import annotations

import unicodedata

# ---------------------------------------------------------------------------
# 1. Rangos Unicode por escritura
# ---------------------------------------------------------------------------
RANGOS_ESCRITURA: dict[str, list[tuple[int, int]]] = {
    "latin": [
        (0x0041, 0x007A),  # básico (A-Z a-z)
        (0x00C0, 0x024F),  # Latín-1 suplemento + extendido A/B (acentos, etc.)
        (0x1E00, 0x1EFF),  # Latín extendido adicional
    ],
    "greek": [
        (0x0370, 0x03FF),  # griego y copto
        (0x1F00, 0x1FFF),  # griego extendido (politónico)
    ],
    "cyrillic": [
        (0x0400, 0x052F),  # cirílico y suplemento
        (0x2DE0, 0x2DFF),  # cirílico extendido A
        (0xA640, 0xA69F),  # cirílico extendido B
    ],
    "hebrew": [
        (0x0590, 0x05FF),  # hebreo (incluye niqqud)
    ],
    "arabic": [
        (0x0600, 0x06FF),  # árabe (incluye harakat)
        (0x0750, 0x077F),  # árabe suplemento
        (0x08A0, 0x08FF),  # árabe extendido A
        (0xFB50, 0xFDFF),  # formas de presentación A
        (0xFE70, 0xFEFF),  # formas de presentación B
    ],
}

NOMBRE_ESCRITURA: dict[str, str] = {
    "latin": "latina",
    "greek": "griega",
    "cyrillic": "cirílica",
    "hebrew": "hebrea",
    "arabic": "árabe",
}


def _escritura_de_caracter(ch: str) -> str | None:
    cp = ord(ch)
    for esc, rangos in RANGOS_ESCRITURA.items():
        for a, b in rangos:
            if a <= cp <= b:
                return esc
    return None


def _es_letra(ch: str) -> bool:
    return unicodedata.category(ch).startswith("L")


def _es_diacritico_combinado(ch: str) -> bool:
    # Mn/Mc: marcas combinadas (niqqud hebreo, harakat árabe, acentos)
    return unicodedata.category(ch) in ("Mn", "Mc")


# ---------------------------------------------------------------------------
# 2. Reconocimiento
# ---------------------------------------------------------------------------
def escrituras_presentes(texto: str) -> list[str]:
    """Lista de escrituras (en orden de aparición) presentes en el texto."""
    encontradas: list[str] = []
    for ch in texto:
        if not _es_letra(ch):
            continue
        esc = _escritura_de_caracter(ch)
        if esc and esc not in encontradas:
            encontradas.append(esc)
    return encontradas


def detectar_escritura(texto: str) -> str:
    """Devuelve la escritura si es única; 'mixta:<a>,<b>' si hay varias."""
    escs = escrituras_presentes(texto)
    if not escs:
        return "desconocida"
    if len(escs) == 1:
        return escs[0]
    return "mixta:" + ",".join(escs)


def nombre_escritura(esc: str) -> str:
    if esc.startswith("mixta:"):
        return "mixta (" + ", ".join(NOMBRE_ESCRITURA.get(x, x) for x in esc[6:].split(",")) + ")"
    return NOMBRE_ESCRITURA.get(esc, esc)


# ---------------------------------------------------------------------------
# 3. Tokenización por escritura (sin ML)
# ---------------------------------------------------------------------------
def tokenizar(texto: str) -> list[str]:
    """Segmenta en 'palabras' (letras + diacríticos combinados) y signos.

    No hace análisis morfológico; solo reconoce unidades gráficas. Para
    hebreo/árabe mantiene unidos la base y sus marcas (niqqud/harakat).
    """
    tokens: list[str] = []
    actual: list[str] = []
    for ch in texto:
        if _es_letra(ch) or _es_diacritico_combinado(ch):
            actual.append(ch)
        else:
            if actual:
                tokens.append("".join(actual))
                actual = []
            if not ch.isspace():
                tokens.append(ch)  # puntuación como token propio
    if actual:
        tokens.append("".join(actual))
    return tokens


# ---------------------------------------------------------------------------
# 4. Romanización básica (referencia etimológica, stdlib puro)
# ---------------------------------------------------------------------------
def romanizar(texto: str, escritura: str | None = None) -> str:
    """Romaniza a alfabeto latino, según la escritura detectada.

    No es una transliteración normativa: es para poder 'leer' el término
    junto a la forma original en una nota etimológica.
    """
    esc = escritura or detectar_escritura(texto)
    if esc == "latin":
        return texto
    if esc == "cyrillic":
        return _romanizar_cirilico(texto)
    if esc == "greek":
        return _romanizar_griego(texto)
    if esc == "hebrew":
        return _romanizar_hebreo(texto)
    if esc == "arabic":
        return _romanizar_arabe(texto)
    return texto  # 'mixta' o 'desconocida': se devuelve tal cual


# --- Cirílico (orientado a ruso; estilo fonético legible) -------------------
_MAPA_CIRILICO = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d",
    "е": "e", "ё": "yo", "ж": "zh", "з": "z", "и": "i",
    "й": "y", "к": "k", "л": "l", "м": "m", "н": "n",
    "о": "o", "п": "p", "р": "r", "с": "s", "т": "t",
    "у": "u", "ф": "f", "х": "kh", "ц": "ts", "ч": "ch",
    "ш": "sh", "щ": "shch", "ъ": "ʺ", "ы": "y", "ь": "ʹ",
    "э": "e", "ю": "yu", "я": "ya",
}


def _romanizar_cirilico(texto: str) -> str:
    return "".join(_MAPA_CIRILICO.get(ch, ch) for ch in texto.lower())


# --- Griego (incluye politónico: espíritus y acentos) -----------------------
_MAPA_GRIEGO = {
    "α": "a", "β": "b", "γ": "g", "δ": "d", "ε": "e",
    "ζ": "z", "η": "ē", "θ": "th", "ι": "i", "κ": "k",
    "λ": "l", "μ": "m", "ν": "n", "ξ": "x", "ο": "o",
    "π": "p", "ρ": "r", "σ": "s", "ς": "s", "τ": "t",
    "υ": "y", "φ": "ph", "χ": "ch", "ψ": "ps", "ω": "ō",
}


def _romanizar_griego(texto: str) -> str:
    # NFD separa espíritus/acentos de la letra base; así cubrimos todo el politónico.
    decomp = unicodedata.normalize("NFD", texto.lower())
    out: list[str] = []
    for ch in decomp:
        if ch == "\u0313":          # espíritu suave (psili): no aporta sonido
            continue
        if ch == "\u0314":          # espíritu áspero (dasia): "h" ANTES de la vocal
            if out:
                out.insert(len(out) - 1, "h")
            else:
                out.append("h")
            continue
        if ch == "\u0345":          # iota subscrito (ᾳ ῃ ῳ)
            out.append("i")
            continue
        if "\u0300" <= ch <= "\u036F":  # acentos y otras marcas: se omiten
            continue
        out.append(_MAPA_GRIEGO.get(ch, ch))
    return "".join(out)


# --- Hebreo (consonantes + vocales del niqqud; vocalización simplificada) ----
_MAPA_HEBREO = {
    "א": "ʾ", "ב": "b", "ג": "g", "ד": "d", "ה": "h",
    "ו": "w", "ז": "z", "ח": "ḥ", "ט": "ṭ", "י": "y",
    "כ": "k", "ך": "k", "ל": "l", "מ": "m", "ם": "m",
    "נ": "n", "ן": "n", "ס": "s", "ע": "ʿ", "פ": "p",
    "ף": "p", "צ": "ṣ", "ץ": "ṣ", "ק": "q", "ר": "r",
    "ש": "š", "ת": "t",
}

_NIQUD = {
    "\u05B0": "ə",  # shva
    "\u05B1": "ĕ",  # hataf segol
    "\u05B2": "ă",  # hataf patah
    "\u05B3": "ŏ",  # hataf qamats
    "\u05B4": "i",  # hiriq
    "\u05B5": "ē",  # tsere
    "\u05B6": "e",  # segol
    "\u05B7": "a",  # patah
    "\u05B8": "ā",  # qamats
    "\u05B9": "ō",  # holam
    "\u05BA": "ō",  # holam haser
    "\u05BB": "u",  # qubuts
    "\u05C7": "ō",  # qamats qatan
}


def _romanizar_hebreo(texto: str) -> str:
    out: list[str] = []
    shin_pos: int | None = None
    for ch in texto:
        if ch == "\u05C2":  # punto de sin (שׂ = ś)
            if shin_pos is not None and out[shin_pos] == "š":
                out[shin_pos] = "ś"
            continue
        if ch == "\u05C1":  # punto de shin (שׁ = š, ya por defecto)
            continue
        if ch in ("\u05BC", "\u05BD", "\u05BF"):  # dagesh / meteg / rafe: se omiten
            continue
        if ch in _NIQUD:
            out.append(_NIQUD[ch])
            continue
        if ch in _MAPA_HEBREO:
            out.append(_MAPA_HEBREO[ch])
            if ch == "ש":
                shin_pos = len(out) - 1
            continue
        out.append(ch)  # espacios y puntuación se conservan tal cual
    return "".join(out)


# --- Árabe (esqueleto consonántico + vocales largas; sin vocales breves) ----
_MAPA_ARABE = {
    "ا": "ā", "أ": "ʾ", "إ": "ʾ", "آ": "ʾā",
    "ب": "b", "ت": "t", "ث": "th", "ج": "j",
    "ح": "ḥ", "خ": "kh", "د": "d", "ذ": "dh",
    "ر": "r", "ز": "z", "س": "s", "ش": "sh",
    "ص": "ṣ", "ض": "ḍ", "ط": "ṭ", "ظ": "ẓ",
    "ع": "ʿ", "غ": "gh", "ف": "f", "ق": "q",
    "ك": "k", "ل": "l", "م": "m", "ن": "n",
    "ه": "h", "ة": "a", "و": "w", "ي": "y",
    "ى": "ā", "ء": "ʾ", "ئ": "ʾ", "ؤ": "ʾ",
}


def _romanizar_arabe(texto: str) -> str:
    out: list[str] = []
    for ch in texto:
        if "\u064B" <= ch <= "\u0652":  # harakat, shadda, sukun: se omiten
            continue
        if ch == "\u0640":  # tatweel (alargador): se omite
            continue
        if ch == "\u0670":  # alef daga (vocal ā superíndice)
            out.append("ā")
            continue
        if ch == "\u0671":  # wasla: se omite
            continue
        out.append(_MAPA_ARABE.get(ch, ch))
    return "".join(out)


# ---------------------------------------------------------------------------
# 5. Resumen completo de un fragmento
# ---------------------------------------------------------------------------
def resumen_escritura(texto: str) -> dict:
    """Reconocimiento + tokenización + romanización en un solo dict (para JSON)."""
    esc = detectar_escritura(texto)
    return {
        "texto": texto,
        "escritura": esc,
        "nombre": nombre_escritura(esc),
        "n_tokens": len(tokenizar(texto)),
        "tokens": tokenizar(texto),
        "romanizacion": romanizar(texto, esc),
    }


if __name__ == "__main__":
    import json
    import sys

    if len(sys.argv) < 2:
        print("Uso: python escritura.py <texto>")
        sys.exit(1)
    print(json.dumps(resumen_escritura(sys.argv[1]), ensure_ascii=False, indent=2))
