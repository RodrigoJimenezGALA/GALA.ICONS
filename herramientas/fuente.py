"""Compila una librería en una fuente OpenType con ligaduras: se escribe `coche` y aparece el icono.

Lo llama construir.py con el módulo de cada librería (librerias/<clave>/iconos.py). Salidas:
- <archivo>.otf    para instalar en el ordenador (Illustrator, InDesign, Word…);
- <archivo>.woff2  para la web;
- glifos.csv       nombre, código Unicode (área de uso privado) y etiquetas de cada icono.

Cómo funciona:
- Las fuentes no tienen trazos: cada SVG se convierte a contornos (picosvg) y los contornos se unen
  (skia-pathops) para que no queden solapes.
- Cada icono es un glifo con un código del área de uso privado (U+E000…), para insertarlo desde el
  panel de glifos, y una ligadura con su nombre (`liga` y `rlig`).
- Las letras a–z, las cifras y el guion existen para poder escribir los nombres, pero están vacías:
  mientras se escribe no se ve nada; al completar un nombre válido aparece el icono.

Requisitos: pip install fonttools picosvg skia-pathops brotli
"""

from __future__ import annotations

import csv
import pathlib
import sys

import pathops
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.misc.transform import Transform
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from picosvg.svg import SVG


VERSION = "1.000"
# Nombre, archivo y nombre PostScript de cada fuente: en FUENTE de su librería. El nombre PostScript va
# sin espacios ni guiones, porque el guion separa el estilo.
UPM = 1000                        # unidades por eme
BASE = -160                       # el icono va de -160 a 840: centrado ópticamente con el texto
AVANCE_ICONO = UPM
AVANCE_LETRA = 400
PUA = 0xE000

LETRAS = {chr(c): chr(c) for c in range(ord("a"), ord("z") + 1)}
CIFRAS = {str(i): n for i, n in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"])}
SIGNOS = {"-": "hyphen"}
CARACTERES = {**LETRAS, **CIFRAS, **SIGNOS}


def nombre_glifo(icono: str) -> str:
    return "i_" + icono.replace("-", "_")


def contorno(lib, icono: str) -> pathops.Path:
    """SVG con trazos → un solo contorno relleno, sin solapes, en coordenadas de la rejilla."""
    svg = lib.svg(icono, lib.INTENSIDAD).replace("currentColor", "#000000")
    pico = SVG.fromstring(svg).topicosvg()
    union = pathops.Path()
    for forma in pico.shapes():
        p = pathops.Path()
        parse_path(forma.as_path().d, p.getPen())
        union = pathops.op(union, p, pathops.PathOp.UNION)
    union.simplify()
    return union


def charstring(lib, icono: str):
    pen = T2CharStringPen(AVANCE_ICONO, None)
    escala = UPM / lib.LADO
    t = Transform(escala, 0, 0, -escala, 0, lib.LADO * escala + BASE)  # el SVG crece hacia abajo; la fuente, hacia arriba
    contorno(lib, icono).draw(TransformPen(pen, t))
    return pen.getCharString()


def vacio(avance: int):
    return T2CharStringPen(avance, None).getCharString()


def ligaduras(nombres: list[str]) -> str:
    reglas = []
    # De más largo a más corto: `llave-inglesa` antes que `llave`, `casco-moto` antes que `casa`.
    for n in sorted(nombres, key=len, reverse=True):
        secuencia = " ".join(CARACTERES[c] for c in n)
        reglas.append(f"    sub {secuencia} by {nombre_glifo(n)};")
    cuerpo = "\n".join(reglas)
    return ("languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n\n"
            f"lookup iconos {{\n{cuerpo}\n}} iconos;\n\n"
            "feature liga { lookup iconos; } liga;\nfeature rlig { lookup iconos; } rlig;\n")


def construir(lib, carpeta: pathlib.Path) -> pathlib.Path:
    familia, archivo, postscript = lib.FUENTE["familia"], lib.FUENTE["archivo"], lib.FUENTE["postscript"]
    problemas = lib.validar()
    if problemas:
        sys.exit("No se compila la fuente con iconos con problemas:\n" + "\n".join(problemas))
    for n in lib.ICONOS:
        fuera = set(n) - set(CARACTERES)
        if fuera:
            sys.exit(f"{n}: caracteres que la fuente no puede escribir: {fuera}")

    nombres = sorted(lib.ICONOS)
    orden = [".notdef", "space"] + list(CARACTERES.values()) + [nombre_glifo(n) for n in nombres]
    cmap = {0x20: "space", **{ord(c): g for c, g in CARACTERES.items()}}
    cmap.update({PUA + i: nombre_glifo(n) for i, n in enumerate(nombres)})

    trazos = {".notdef": vacio(AVANCE_ICONO), "space": vacio(AVANCE_LETRA)}
    trazos.update({g: vacio(AVANCE_LETRA) for g in CARACTERES.values()})
    trazos.update({nombre_glifo(n): charstring(lib, n) for n in nombres})
    metricas = {g: (AVANCE_ICONO if g.startswith("i_") or g == ".notdef" else AVANCE_LETRA, 0) for g in orden}

    fb = FontBuilder(UPM, isTTF=False)
    fb.setupGlyphOrder(orden)
    fb.setupCharacterMap(cmap)
    fb.setupCFF(postscript, {"FullName": familia, "version": VERSION}, trazos, {})
    fb.setupHorizontalMetrics(metricas)
    fb.setupHorizontalHeader(ascent=UPM + BASE, descent=BASE)
    fb.setupNameTable({"familyName": familia, "styleName": "Regular", "uniqueFontIdentifier": f"{archivo}-{VERSION}",
                       "fullName": familia, "psName": postscript + "-Regular", "version": f"Version {VERSION}",
                       "description": f"GALA.ICONS, librería {lib.TITULO}. Escribe el nombre del icono (p. ej. coche) y aparece el dibujo."})
    fb.setupOS2(sTypoAscender=UPM + BASE, sTypoDescender=BASE, usWinAscent=UPM + BASE, usWinDescent=-BASE,
                fsType=0, achVendID="GALA")
    fb.setupPost()
    addOpenTypeFeaturesFromString(fb.font, ligaduras(nombres))

    carpeta.mkdir(parents=True, exist_ok=True)
    otf = carpeta / f"{archivo}.otf"
    fb.font.save(otf)
    fb.font.flavor = "woff2"
    fb.font.save(carpeta / f"{archivo}.woff2")
    with open(carpeta / "glifos.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["nombre", "unicode", "etiquetas"])
        for i, n in enumerate(nombres):
            w.writerow([n, f"U+{PUA + i:04X}", " ".join(lib.ICONOS[n]["etiquetas"])])
    return otf
