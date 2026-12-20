# -*- coding: utf-8 -*-
"""exportar.py — exportación del documento anotado a HTML autocontenido.

Genera un HTML con el texto coloreado por categoría gramatical, con lema y
morfología en el tooltip, las correcciones de normalización marcadas y una
leyenda. El HTML se puede abrir en el navegador e imprimir a PDF (Ctrl+P).
"""

from html import escape

from filo_pipeline import LANGUAGE_NAMES, analyze

COLORES_POS = {
    "NOUN": "#d4e9ff", "VERB": "#ffe1c2", "ADJ": "#d8f5d8",
    "PROPN": "#f0d9ff", "ADV": "#ffe9f0", "DET": "#eef2f7",
    "PRON": "#fff3d4", "ADP": "#f7f7f7", "CCONJ": "#f7f7f7",
    "SCONJ": "#f7f7f7", "PART": "#f7f7f7", "AUX": "#f7f7f7",
}

ETIQUETAS_POS = {
    "NOUN": "sustantivo", "VERB": "verbo", "ADJ": "adjetivo",
    "PROPN": "nombre propio", "ADV": "adverbio", "DET": "determinante",
    "PRON": "pronombre", "ADP": "preposición", "CCONJ": "conjunción",
    "SCONJ": "conj. subordinante", "PART": "partícula", "AUX": "auxiliar",
}


def _span_token(t) -> str:
    if t.is_punct:
        return f'<span class="punct">{escape(t.text)}</span>'
    clase = f"pos-{t.pos}" + (" corregido" if t.corregido else "")
    titulo = f"lema: {t.lemma} · POS: {t.pos}"
    if t.morph:
        titulo += f" · {t.morph}"
    if t.corregido:
        titulo += f" · corregido: {t.nota}"
    return f'<span class="{clase}" title="{escape(titulo)}">{escape(t.text)}</span>'


def generar_html(texto: str, lang: str) -> str:
    """Devuelve un documento HTML autocontenido con el texto anotado."""
    tokens = analyze(texto, lang)

    partes: list[str] = []
    for t in tokens:
        if not t.text.strip():
            continue
        if t.is_punct:
            partes.append(_span_token(t))
        else:
            if partes:
                partes.append(" ")
            partes.append(_span_token(t))
    cuerpo = "".join(partes)

    pos_presentes = sorted({t.pos for t in tokens if not t.is_punct})
    fichas = []
    for p in pos_presentes:
        color = COLORES_POS.get(p, "#eee")
        etiqueta = ETIQUETAS_POS.get(p, p)
        fichas.append(
            f'<span class="ficha"><span class="muestra" style="background:{color}"></span>'
            f" {p} — {etiqueta}</span>"
        )
    if any(t.corregido for t in tokens):
        fichas.append('<span class="ficha"><span class="muestra corregido"></span> corregido</span>')
    leyenda = "".join(fichas)

    nombre_lengua = LANGUAGE_NAMES.get(lang, lang)

    css = (
        "body{font-family:Georgia,'Times New Roman',serif;max-width:820px;margin:2.5rem auto;"
        "padding:0 1.5rem;line-height:2;color:#1a1a1a;}"
        ".cabecera{border-bottom:2px solid #333;margin-bottom:1.2rem;padding-bottom:.6rem;}"
        ".cabecera h1{margin:0;font-size:1.4rem;}"
        ".cabecera .meta{color:#666;font-size:.9rem;}"
        ".texto{font-size:1.1rem;text-align:justify;}"
        ".punct{color:#444;}"
        ".pos-NOUN{background:#d4e9ff;border-bottom:2px solid #2b7cd3;}"
        ".pos-VERB{background:#ffe1c2;border-bottom:2px solid #e07b00;}"
        ".pos-ADJ{background:#d8f5d8;border-bottom:2px solid #2f9e44;}"
        ".pos-PROPN{background:#f0d9ff;border-bottom:2px solid #8e44ad;}"
        ".pos-ADV{background:#ffe9f0;border-bottom:2px solid #d6336c;}"
        ".pos-DET{background:#eef2f7;}"
        ".pos-PRON{background:#fff3d4;}"
        ".pos-ADP,.pos-CCONJ,.pos-SCONJ,.pos-PART,.pos-AUX{background:#f7f7f7;}"
        ".corregido{border-bottom:2px dotted #2f9e44 !important;}"
        ".leyenda{margin-top:2.2rem;padding-top:1rem;border-top:1px solid #ddd;"
        "font-size:.82rem;color:#555;line-height:1.7;}"
        ".ficha{display:inline-block;margin-right:1.1rem;white-space:nowrap;}"
        ".muestra{display:inline-block;width:.9rem;height:.9rem;border-radius:2px;"
        "vertical-align:-1px;border-bottom:2px solid #666;}"
        ".muestra.corregido{background:#fff;border-bottom:2px dotted #2f9e44;}"
        ".pie{margin-top:2rem;font-size:.78rem;color:#999;text-align:right;}"
        "@media print{body{max-width:none;margin:1rem;}}"
    )

    return (
        '<!DOCTYPE html>\n'
        f'<html lang="{lang}">\n<head>\n<meta charset="utf-8">\n'
        f"<title>philotext — documento anotado ({nombre_lengua})</title>\n"
        f"<style>{css}</style>\n</head>\n<body>\n"
        '<div class="cabecera">\n'
        "  <h1>Documento anotado</h1>\n"
        f'  <div class="meta">Idioma: {nombre_lengua} · Generado con philotext</div>\n'
        "</div>\n"
        f'<div class="texto">{cuerpo}</div>\n'
        f'<div class="leyenda">{leyenda}</div>\n'
        '<div class="pie">philotext · deepGnome</div>\n'
        "</body>\n</html>\n"
    )
