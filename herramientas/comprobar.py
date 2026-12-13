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
# Ajustes del flujo entero o de un trabajo que cambian cómo corren sus pasos «run». Si están, los
# pasos aquí no correrían igual: se nombran en vez de lanzarlos.
AJUSTES_FLUJO = ("env", "defaults")
AJUSTES_TRABAJO = ("env", "defaults", "if", "strategy", "container", "services", "continue-on-error")
# El intérprete que usa GitHub Actions para «run» en Linux.
BASH = ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c"]

Ejecutar = Callable[[str], tuple[int, str]]
# Un paso: (nombre, orden). La orden es None en los pasos «uses» (checkout, setup-python…), que
# preparan la máquina del CI y aquí no se lanzan, pero se nombran para que no pasen en silencio.
Paso = tuple[str, str | None]


def _ajustes(bloque: dict, claves: tuple[str, ...]) -> list[str]:
    return [clave for clave in claves if clave in bloque]


def leer_pasos(flujo: dict) -> tuple[list[Paso], list[str]]:
    """Devuelve los pasos en orden, como (nombre, orden), y lo que no sabe lanzar igual."""
    pasos: list[Paso] = []
    no_lanzables: list[str] = []
    if ajustes := _ajustes(flujo, AJUSTES_FLUJO):
        no_lanzables.append(f"el flujo (usa {', '.join(ajustes)})")
    for clave_trabajo, trabajo in (flujo.get("jobs") or {}).items():
        pasos_trabajo = trabajo.get("steps") or []
        tiene_run = any("run" in paso for paso in pasos_trabajo)
        if tiene_run and (ajustes := _ajustes(trabajo, AJUSTES_TRABAJO)):
            no_lanzables.append(f"el trabajo «{clave_trabajo}» (usa {', '.join(ajustes)})")
        for paso in pasos_trabajo:
            if "run" not in paso:
                pasos.append((paso.get("name") or str(paso.get("uses", "paso sin run")), None))
                continue
            nombre = paso.get("name") or paso["run"].strip().splitlines()[0]
            extra = sorted(set(paso) - CLAVES_LANZABLES)
            if extra:
                no_lanzables.append(f"{nombre} (usa {', '.join(extra)})")
            elif "${{" in paso["run"]:
                no_lanzables.append(f"{nombre} (usa una expresión ${{{{ }}}})")
            else:
                pasos.append((nombre, paso["run"]))
    return pasos, no_lanzables


def lanzar(pasos: list[Paso], ejecutar: Ejecutar, escribir: Callable[[str], None]) -> bool:
    """Lanza los pasos en orden, escribe una línea por paso y devuelve si todos han pasado."""
    fallo = None
    verdes = 0
    lanzables = sum(orden is not None for _, orden in pasos)
    for nombre, orden in pasos:
        if orden is None:
            escribir(f"SKIP {nombre} (paso «uses» del CI: aquí no se lanza)")
            continue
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
    escribir(f"{'FAIL' if fallo else 'PASS'} comprobar: {verdes} de {lanzables} en verde")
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
    if not any(orden is not None for _, orden in pasos):
        print(f"FAIL comprobar: no hay ningún paso «run» en {FLUJO.relative_to(RAIZ)}")
        return 1
    return 0 if lanzar(pasos, ejecutar_en_bash, lambda linea: print(linea, flush=True)) else 1


if __name__ == "__main__":
    sys.exit(main())
