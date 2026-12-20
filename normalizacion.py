# -*- coding: utf-8 -*-
"""normalizacion.py — capa de normalización para textos históricos.

Los modelos spaCy están entrenados con lengua moderna y degradan en formas
arcaicas o poéticas (rocín→VERB, Ojczyzno→ADV, della→PROPN...). Esta capa aplica
**correcciones curadas** sobre el resultado del análisis, sobrescribiendo el
lema y el POS cuando existe una corrección conocida.

Es un diccionario explícito y transparente (no un modelo): se amplía a medida
que se detectan errores. Añadir una corrección = añadir una línea.

Limitación conocida: la corrección es por forma superficial (insensible a
mayúsculas) y sin contexto; una forma polisémica corregida se aplica siempre.
Para un uso filológico sobre textos históricos esto suele ser lo deseado.
"""

# forma_superficial (en minúsculas) -> {lemma, pos, nota}
CORRECCIONES: dict[str, dict[str, dict[str, str]]] = {
    "es": {
        "rocín": {"lemma": "rocín", "pos": "NOUN", "nota": "sustantivo (forma arcaica)"},
        "galgo": {"lemma": "galgo", "pos": "NOUN", "nota": "sustantivo común"},
        "lentejas": {"lemma": "lenteja", "pos": "NOUN", "nota": "sustantivo (plural)"},
        "salpicón": {"lemma": "salpicón", "pos": "NOUN", "nota": "sustantivo"},
        "carnero": {"lemma": "carnero", "pos": "NOUN", "nota": "sustantivo"},
        "vaca": {"lemma": "vaca", "pos": "NOUN", "nota": "sustantivo femenino"},
        "resto": {"lemma": "resto", "pos": "NOUN", "nota": "sustantivo"},
        "della": {"lemma": "de ella", "pos": "ADP", "nota": "contracción antigua de 'de ella'"},
        "mesmo": {"lemma": "mismo", "pos": "ADJ", "nota": "variante antigua de 'mismo'"},
        "entresemana": {"lemma": "entresemana", "pos": "NOUN", "nota": "sustantivo"},
        "vellorí": {"lemma": "vellorí", "pos": "NOUN", "nota": "sustantivo (paño)"},
        "acordarme": {"lemma": "acordar", "pos": "VERB", "nota": "infinitivo con pronombre enclítico"},
    },
    "it": {
        "cammin": {"lemma": "cammino", "pos": "NOUN", "nota": "forma apocopada"},
        "diritta": {"lemma": "diritto", "pos": "ADJ", "nota": "adjetivo"},
        "via": {"lemma": "via", "pos": "NOUN", "nota": "sustantivo (no adverbio)"},
        "ritrovai": {"lemma": "ritrovare", "pos": "VERB", "nota": "pasado remoto de 'ritrovare'"},
        "ché": {"lemma": "che", "pos": "SCONJ", "nota": "grafía antigua de 'che'"},
    },
    "en": {
        "thou": {"lemma": "thou", "pos": "PRON", "nota": "pronombre (inglés isabelino)"},
        "art": {"lemma": "be", "pos": "VERB", "nota": "2ª persona de 'be' (thou art)"},
        "thee": {"lemma": "thou", "pos": "PRON", "nota": "pronombre acusativo"},
    },
    "pl": {
        "ojczyzno": {"lemma": "ojczyzna", "pos": "NOUN", "nota": "vocativo de 'ojczyzna'"},
        "litwo": {"lemma": "litwa", "pos": "NOUN", "nota": "vocativo de 'Litwa'"},
        "tęsknię": {"lemma": "tęsknić", "pos": "VERB", "nota": "verbo 'tęsknić'"},
    },
}


def corregir(tokens, lang: str):
    """Aplica las correcciones históricas a una lista de TokenInfo (in place)."""
    correcciones = CORRECCIONES.get(lang, {})
    for t in tokens:
        c = correcciones.get(t.text.lower())
        if c:
            t.lemma = c["lemma"]
            t.pos = c["pos"]
            t.corregido = True
            t.nota = c.get("nota", "")
    return tokens
