"""Falla si CLAUDE.md pasa de 16 KB (decisión del usuario, 14-12-2026; GALA.REPO,
contexto/decisiones.md). Claude lo lee entero al empezar cada sesión: lo que no hace falta
siempre va a otro archivo, con un enlace. Es el mismo tope en los tres repos de GALA con CI.

    python3 herramientas/tamano_claude_md.py
"""

import pathlib
import sys

TOPE_BYTES = 16 * 1024
CLAUDE_MD = pathlib.Path(__file__).resolve().parent.parent / "CLAUDE.md"


def main() -> int:
    tamano = CLAUDE_MD.stat().st_size
    if tamano > TOPE_BYTES:
        print(f"CLAUDE.md pesa {tamano} bytes y el tope es {TOPE_BYTES}. Saca lo que no haga falta "
              "en cada sesión a otro archivo y deja un enlace.")
        return 1
    print(f"CLAUDE.md pesa {tamano} bytes (tope {TOPE_BYTES}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
