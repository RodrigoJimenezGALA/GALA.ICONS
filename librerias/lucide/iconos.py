"""Librería «Lucide (propios)»: iconos de GALA dibujados en el estilo de Lucide.

Lo corporativo de GALA usa Lucide (GALA.REPO, contexto/design.md, «Iconos Lucide»). Aquí viven solo los
iconos que Lucide no tiene, dibujados con sus reglas para que convivan con los suyos. Los iconos de
Lucide no se copian aquí: se toman de su librería.

A diferencia de «Pizarra», el dibujo no pasa por ninguna «mano»: cada icono es su SVG, tal cual.
Reglas: reglas.md. Expone lo mismo que las demás librerías (CLAUDE.md, «Librería nueva»).
"""

from __future__ import annotations

import re

CLAVE = "lucide"
TITULO = "Lucide (propios)"
DESCRIPCION = "Iconos propios de GALA en estilo Lucide, para lo que Lucide no tiene."
FUENTE = dict(familia="GALA Iconos-Lucide", archivo="gala-iconos-lucide", postscript="GALAIconosLucide")

LADO = 24
TRAZO = 2
ORDEN = 1  # detrás de «Pizarra»: la galería abre con la primera librería
INTENSIDAD = "original"  # no hay intensidades: el parámetro existe porque lo pide la interfaz común

# Cada icono: etiquetas de búsqueda y sus formas, con la sintaxis de Lucide (solo <path> y <circle>).
ICONOS = {
    # Aseos de hombre y mujer. Aprobado por el usuario el 10-12-2026 para el sistema de señalética
    # (GALA.REPO, sistemas/senaletica/README.md, «Pictograma de aseos»).
    "aseos": dict(etiquetas=["bano", "banos", "wc", "servicios", "lavabo", "hombre", "mujer", "senaletica"], formas=[
        '<circle cx="6" cy="4" r="1" fill="currentColor"/>',
        '<path d="M2 12v-2a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>',
        '<path d="M4 15v7"/>',
        '<path d="M8 15v7"/>',
        '<circle cx="18" cy="4" r="1" fill="currentColor"/>',
        '<path d="M14 15l1.6-5.5A2 2 0 0 1 17.5 8h1a2 2 0 0 1 1.9 1.5L22 15"/>',
        '<path d="M16 18v4"/>',
        '<path d="M20 18v4"/>',
    ]),
}


def svg(nombre: str, intensidad: str = INTENSIDAD, id_raiz: bool = False) -> str:
    attrs = f' id="{nombre}"' if id_raiz else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg"{attrs} viewBox="0 0 {LADO} {LADO}" fill="none" stroke="currentColor" '
            f'stroke-width="{TRAZO}" stroke-linecap="round" stroke-linejoin="round">' + "".join(ICONOS[nombre]["formas"]) + "</svg>")


# ---------- categorías ----------

CATEGORIAS = {
    "senaletica": dict(titulo="Señalética", sinonimos=["senal", "senales", "cartel", "orientacion", "sede", "edificio"],
                       iconos=["aseos"]),
}


def categoria(nombre: str) -> str:
    return next(c for c, d in CATEGORIAS.items() if nombre in d["iconos"])


# ---------- validación ----------
# Lo que se puede comprobar sin criterio humano (reglas.md, «Comprobaciones automáticas»).

MARGEN = (2, 22)  # los ejes de los trazos viven aquí: 1 de margen de Lucide más medio trazo
FORMA = re.compile(r'<(path d="[^"<>]+"|circle cx="[\d.]+" cy="[\d.]+" r="[\d.]+"( fill="currentColor")?)/>')


def _caja(forma: str) -> tuple[float, float, float, float]:
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.svgLib.path import parse_path

    if forma.startswith("<circle"):
        cx, cy, r = (float(v) for v in re.findall(r'(?:cx|cy|r)="([\d.]+)"', forma))
        return cx - r, cy - r, cx + r, cy + r
    pen = BoundsPen(None)
    parse_path(re.search(r'd="([^"]+)"', forma).group(1), pen)
    return pen.bounds


def validar() -> list[str]:
    problemas = []
    for nombre, d in ICONOS.items():
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", nombre):
            problemas.append(f"{nombre}: nombre fuera de norma (minúsculas, guiones, sin tildes ni ñ)")
        if sum(nombre in c["iconos"] for c in CATEGORIAS.values()) != 1:
            problemas.append(f"{nombre}: tiene que estar en una sola categoría (CATEGORIAS)")
        if len(d.get("etiquetas", [])) < 3:
            problemas.append(f"{nombre}: menos de 3 etiquetas de búsqueda")
        for forma in d["formas"]:
            if not FORMA.fullmatch(forma):
                problemas.append(f"{nombre}: forma fuera de norma (solo <path d> y <circle>, sin estilos propios): {forma}")
                continue
            x0, y0, x1, y1 = _caja(forma)
            if min(x0, y0) < MARGEN[0] - 1e-6 or max(x1, y1) > MARGEN[1] + 1e-6:
                problemas.append(f"{nombre}: una forma se sale de {MARGEN[0]}–{MARGEN[1]}: {forma}")
    return problemas
