"""Construye la web de GALA.ICONS a partir de todas las librerías de librerias/.

    python3 herramientas/construir.py [_site]

Por cada librería (librerias/<clave>/iconos.py) comprueba sus reglas (validar()) y genera en la carpeta
de salida:
    librerias/<clave>/datos.js          iconos para la galería (nombre, búsqueda y dibujo)
    librerias/<clave>/<archivo>.otf     fuente para instalar (+ .woff2 y glifos.csv)
    librerias/<clave>/<archivo>-svg.zip todos los SVG editables (color: currentColor)
Y para todas:
    galeria.js                          la galería que cargan las webs (web/galeria.js rellenada)
    index.html                          página de la galería en GitHub Pages

Lo ejecuta el workflow de .github/workflows/publicar.yml en cada cambio de main.
"""

from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import pathlib
import sys
import unicodedata
import zipfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "herramientas"))
import fuente  # noqa: E402


def normal(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")


def librerias() -> list:
    libs = []
    for ruta in sorted((RAIZ / "librerias").glob("*/iconos.py")):
        spec = importlib.util.spec_from_file_location(f"libreria_{ruta.parent.name}", ruta)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        assert mod.CLAVE == ruta.parent.name, f"{ruta}: CLAVE ({mod.CLAVE}) no coincide con su carpeta"
        libs.append(mod)
    # La primera es la que abre la galería. Una librería puede pedir ir detrás con ORDEN (0 si no lo dice).
    return sorted(libs, key=lambda m: (getattr(m, "ORDEN", 0), m.CLAVE))


def datos_galeria(lib) -> dict:
    iconos = []
    for nombre, d in sorted(lib.ICONOS.items()):
        svg = lib.svg(nombre, lib.INTENSIDAD).replace("currentColor", "#000000")
        clave = lib.categoria(nombre)
        cat = lib.CATEGORIAS[clave]
        terminos = [nombre, *d["etiquetas"], clave, *cat["sinonimos"]]
        iconos.append({"n": nombre, "c": clave, "b": " ".join(dict.fromkeys(normal(x) for x in terminos)),
                       "m": base64.b64encode(svg.encode()).decode()})
    return {"iconos": iconos}


def construir(salida: pathlib.Path) -> None:
    libs = librerias()
    problemas = [f"[{lib.CLAVE}] {p}" for lib in libs for p in lib.validar()]
    if problemas:
        sys.exit("No se publica: hay iconos con problemas.\n" + "\n".join(problemas))

    salida.mkdir(parents=True, exist_ok=True)
    (salida / ".nojekyll").write_text("", encoding="utf-8")
    manifiesto, huella = [], hashlib.sha256()
    for lib in libs:
        carpeta = salida / "librerias" / lib.CLAVE
        carpeta.mkdir(parents=True, exist_ok=True)
        datos = json.dumps(datos_galeria(lib), ensure_ascii=False, separators=(",", ":"))
        (carpeta / "datos.js").write_text(f'window.GALAIconosRegistrar("{lib.CLAVE}",{datos});\n', encoding="utf-8")
        huella.update(datos.encode())
        fuente.construir(lib, carpeta)
        archivo = lib.FUENTE["archivo"]
        with zipfile.ZipFile(carpeta / f"{archivo}-svg.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for nombre in sorted(lib.ICONOS):
                z.writestr(f"{archivo}-svg/{nombre}.svg", lib.svg(nombre, lib.INTENSIDAD))
        base = f"librerias/{lib.CLAVE}/"
        manifiesto.append({"clave": lib.CLAVE, "titulo": lib.TITULO, "descripcion": lib.DESCRIPCION,
                           "familia": lib.FUENTE["familia"], "datos": base + "datos.js",
                           "otf": base + f"{archivo}.otf", "zip": base + f"{archivo}-svg.zip"})
        print(f"  {lib.TITULO}: {len(lib.ICONOS)} iconos")

    galeria = (RAIZ / "web" / "galeria.js").read_text(encoding="utf-8")
    galeria = galeria.replace("__LIBRERIAS__", json.dumps(manifiesto, ensure_ascii=False)).replace("__VERSION__", huella.hexdigest()[:10])
    (salida / "galeria.js").write_text(galeria, encoding="utf-8")
    (salida / "index.html").write_text((RAIZ / "web" / "index.html").read_text(encoding="utf-8"), encoding="utf-8")
    print("web →", salida)


if __name__ == "__main__":
    construir(pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else RAIZ / "_site"))
