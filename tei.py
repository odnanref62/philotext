# -*- coding: utf-8 -*-
"""tei.py — serialización a TEI XML (Fase 1).

Convierte el análisis morfosintáctico en un documento TEI (Text Encoding
Initiative), el estándar de la edición digital académica. Es el "modelo de
documento canónico" del procesador: lo que el editor guardará y publicará.

Modelo mínimo (ampliable):
  <s xml:id="s1">               oración
    <w lemma pos msd>palabra</w>   núcleos léxicos
    <pc>signo</pc>                  puntuación
  </s>

Simplificación (Fase 1): los espacios se reconstruyen como un único espacio
entre palabras (no se preserva el espaciado exacto del original).
"""

from html import escape

from filo_pipeline import load_nlp

TEI_NS = "http://www.tei-c.org/ns/1.0"


def _atributo(nombre: str, valor: str) -> str:
    if not valor:
        return ""
    return f' {nombre}="{escape(str(valor))}"'


def _token_a_xml(tok) -> str:
    if tok.is_punct:
        return f"<pc>{escape(tok.text)}</pc>"
    msd = str(tok.morph)
    return (
        f"<w{_atributo('lemma', tok.lemma_)}"
        f"{_atributo('pos', tok.pos_)}"
        f"{_atributo('msd', msd)}>{escape(tok.text)}</w>"
    )


def a_tei(texto: str, lang: str) -> str:
    """Devuelve el documento TEI XML del texto anotado (string)."""
    nlp = load_nlp(lang)
    doc = nlp(texto)

    oraciones = []
    for i, sent in enumerate(doc.sents, start=1):
        partes = []
        for tok in sent:
            if tok.is_space:
                continue
            if tok.is_punct:
                partes.append(f"<pc>{escape(tok.text)}</pc>")
            else:
                if partes:
                    partes.append(" ")  # espacio entre palabra y palabra
                msd = str(tok.morph)
                partes.append(
                    f"<w{_atributo('lemma', tok.lemma_)}"
                    f"{_atributo('pos', tok.pos_)}"
                    f"{_atributo('msd', msd)}>{escape(tok.text)}</w>"
                )
        oraciones.append(f'<s xml:id="s{i}">{"".join(partes)}</s>')

    cuerpo = " ".join(oraciones)  # un espacio entre oraciones

    return (
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<TEI xmlns="{TEI_NS}">\n'
        f"  <teiHeader>\n"
        f"    <fileDesc>\n"
        f"      <titleStmt><title>Texto anotado ({lang})</title></titleStmt>\n"
        f"      <publicationStmt><p>Generado por philotext (Fase 1).</p></publicationStmt>\n"
        f"      <sourceDesc><p>Anotación automática con spaCy.</p></sourceDesc>\n"
        f"    </fileDesc>\n"
        f"  </teiHeader>\n"
        f"  <text>\n"
        f"    <body>\n"
        f"      <p>\n"
        f"{cuerpo}\n"
        f"      </p>\n"
        f"    </body>\n"
        f"  </text>\n"
        f"</TEI>\n"
    )


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3:
        print("Uso: python tei.py <lang> <texto>")
        sys.exit(1)
    print(a_tei(sys.argv[2], sys.argv[1]))
