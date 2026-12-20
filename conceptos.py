# -*- coding: utf-8 -*-
"""conceptos.py — mapas conceptuales a partir de coocurrencias (Fase 0.2).

Construye un grafo no dirigido de lemas que coocurren dentro de una ventana de
texto, calcula su centralidad y lo exporta a GraphML/JSON/PNG. Es la estructura
de datos del futuro panel de "mapas conceptuales" del editor (que lo renderizará
con cytoscape.js / D3). Aquí solo producimos el grafo y una vista rápida.
"""

from __future__ import annotations

from collections import Counter

import networkx as nx

# Categorías con contenido léxico (filtro por defecto para el mapa).
POS_SIGNIFICATIVAS = {"NOUN", "PROPN", "ADJ", "VERB"}


def lemas_significativos(
    tokens, incluir_stop: bool = False, pos: set[str] | None = None
) -> list[str]:
    """Lemas normalizados (minúsculas), sin puntuación y sin stopwords si se pide.

    `pos` es el conjunto de categorías a conservar (``None`` = todas).
    """
    resultado: list[str] = []
    for t in tokens:
        if t.is_punct:
            continue
        if not incluir_stop and t.is_stop:
            continue
        if pos is not None and t.pos not in pos:
            continue
        resultado.append(t.lemma.lower())
    return resultado


def construir_grafo_coocurrencia(
    tokens,
    ventana: int = 5,
    min_freq: int = 2,
    incluir_stop: bool = False,
    pos: set[str] | None = POS_SIGNIFICATIVAS,
) -> "nx.Graph":
    """Grafo de coocurrencias: nodos = lemas, aristas = coocurrencia en ventana.

    - ``ventana``: número de lemas a la derecha con los que se coocurre.
    - ``min_freq``: frecuencia mínima de un lema para entrar en el grafo
      (evita el ruido de hápax).
    """
    lemmas = lemas_significativos(tokens, incluir_stop, pos)
    frecuencias = Counter(lemmas)
    admitidos = {w for w, c in frecuencias.items() if c >= min_freq}

    G = nx.Graph()
    for w in admitidos:
        G.add_node(w, frecuencia=frecuencias[w])

    for i, wi in enumerate(lemmas):
        if wi not in admitidos:
            continue
        for wj in lemmas[i + 1 : i + 1 + ventana]:
            if wj not in admitidos or wj == wi:
                continue
            if G.has_edge(wi, wj):
                G[wi][wj]["peso"] += 1
            else:
                G.add_edge(wi, wj, peso=1)
    return G


def conceptos_clave(G: "nx.Graph", top: int = 10) -> list[tuple[str, int]]:
    """Lemas más centrales por grado ponderado, de mayor a menor."""
    grado = dict(G.degree(weight="peso"))
    return sorted(grado.items(), key=lambda kv: kv[1], reverse=True)[:top]


def exportar_graphml(G: "nx.Graph", path: str) -> str:
    """Exporta a GraphML (Gephi, Cytoscape, yEd)."""
    nx.write_graphml(G, path)
    return path


def exportar_json(G: "nx.Graph", path: str | None = None) -> dict:
    """Estructura JSON lista para el futuro editor web (o cytoscape.js)."""
    datos = {
        "nodos": [{"lema": n, **d} for n, d in G.nodes(data=True)],
        "aristas": [
            {"origen": u, "destino": v, **d} for u, v, d in G.edges(data=True)
        ],
    }
    if path is not None:
        import json

        with open(path, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)
    return datos


def datos_cytoscape(G: "nx.Graph") -> dict:
    """Datos en formato listo para cytoscape.js (nodos + aristas)."""
    grado = dict(G.degree(weight="peso"))
    return {
        "nodos": [
            {
                "id": n,
                "label": n,
                "frecuencia": d.get("frecuencia", 0),
                "grado": grado.get(n, 0),
            }
            for n, d in G.nodes(data=True)
        ],
        "aristas": [
            {"source": u, "target": v, "peso": d.get("peso", 1)}
            for u, v, d in G.edges(data=True)
        ],
    }


def dibujar(G: "nx.Graph", path: str, top: int = 40, figsize=(12, 12)) -> str:
    """Renderiza una vista rápida con matplotlib (spring layout) a PNG."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if len(G) > top:
        centrales = [n for n, _ in conceptos_clave(G, top=top)]
        H = G.subgraph(centrales).copy()
    else:
        H = G

    pos = nx.spring_layout(H, seed=42, weight="peso", k=0.5)
    grados = [d for _, d in H.degree(weight="peso")]
    max_grado = max(grados) if grados else 1

    plt.figure(figsize=figsize)
    nx.draw_networkx_edges(H, pos, alpha=0.25, width=1.0)
    nx.draw_networkx_nodes(
        H,
        pos,
        node_size=[300 + 2500 * (g / max_grado) for g in grados],
        node_color=grados,
        cmap="viridis",
        alpha=0.9,
    )
    nx.draw_networkx_labels(H, pos, font_size=9)
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    return path
