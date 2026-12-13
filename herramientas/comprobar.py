"""Lanza, en orden, las mismas comprobaciones que el CI, con una línea por cada una.

Uso, desde la raíz del repo: python3 herramientas/comprobar.py

Cada paso escribe PASS, FAIL o SKIP. Se para en el primero que falla y enseña su salida. Sale
con código 0 solo si ninguno falla. La lista de pasos no se escribe aquí: se lee del flujo del CI
(FLUJO), así que este comando y el CI no se pueden separar. Si el flujo tiene un paso que este
comando no sabe lanzar igual que el CI, falla antes de empezar y lo nombra.

Necesita bash y PyYAML (pip install pyyaml). En Windows, sin bash, no funciona.
Copia de pruebas/comprobar/comprobar.py de GALA.REPO: si cambia una, se cambia la otra.
"""

import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
FLUJO = RAIZ / ".github" / "workflows" / "publicar.yml"

# Claves de un paso que se reproducen igual que en el CI. Un paso con cualquier otra clave (if,
# env, shell, working-directory…) se comportaría distinto aquí: se nombra en vez de lanzarlo.
CLAVES_LANZABLES = {"name", "run"}
# El intérprete que usa GitHub Actions para «run» en Linux.
BASH = ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c"]

Ejecutar = Callable[[str], tuple[int, str]]


def leer_pasos(flujo: dict) -> tuple[list[tuple[str, str]], list[str]]:
    """Devuelve los pasos «run» en orden, como (nombre, orden), y los que no sabe lanzar."""
    pasos: list[tuple[str, str]] = []
    no_lanzables: list[str] = []
    for trabajo in (flujo.get("jobs") or {}).values():
        for paso in trabajo.get("steps") or []:
            if "run" not in paso:
                continue  # Pasos «uses» (checkout, setup-python…): preparan la máquina del CI.
            nombre = paso.get("name") or paso["run"].strip().splitlines()[0]
            extra = sorted(set(paso) - CLAVES_LANZABLES)
            if extra:
                no_lanzables.append(f"{nombre} (usa {', '.join(extra)})")
            else:
                pasos.append((nombre, paso["run"]))
    return pasos, no_lanzables


def lanzar(pasos: list[tuple[str, str]], ejecutar: Ejecutar, escribir: Callable[[str], None]) -> bool:
    """Lanza los pasos en orden, escribe una línea por paso y devuelve si todos han pasado."""
    fallo = None
    verdes = 0
    for nombre, orden in pasos:
        if fallo:
            escribir(f"SKIP {nombre} (no se lanza: falló «{fallo}»)")
            continue
        inicio = time.monotonic()
        codigo, salida = ejecutar(orden)
        segundos = f"{time.monotonic() - inicio:.1f}"
        if codigo == 0:
            escribir(f"PASS {nombre} ({segundos} s)")
            verdes += 1
        else:
            fallo = nombre
            escribir(f"FAIL {nombre} ({segundos} s)")
            escribir(f"\n--- salida de «{nombre}» ---\n{salida.rstrip()}\n---\n")
    escribir(f"{'FAIL' if fallo else 'PASS'} comprobar: {verdes} de {len(pasos)} en verde")
    return fallo is None


def ejecutar_en_bash(orden: str) -> tuple[int, str]:
    hecho = subprocess.run([*BASH, orden], cwd=RAIZ, capture_output=True, text=True, check=False)
    return hecho.returncode, hecho.stdout + hecho.stderr


def main() -> int:
    import yaml

    pasos, no_lanzables = leer_pasos(yaml.safe_load(FLUJO.read_text(encoding="utf-8")))
    if no_lanzables:
        for paso in no_lanzables:
            print(f"FAIL comprobar: el CI tiene un paso que no sé lanzar igual: {paso}")
        print(f"FAIL comprobar: adapta {Path(__file__).name} o el paso del CI")
        return 1
    if not pasos:
        print(f"FAIL comprobar: no hay ningún paso «run» en {FLUJO.relative_to(RAIZ)}")
        return 1
    return 0 if lanzar(pasos, ejecutar_en_bash, lambda linea: print(linea, flush=True)) else 1


if __name__ == "__main__":
    sys.exit(main())
