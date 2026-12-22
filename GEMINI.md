# GEMINI.md — GALA.ICONS

Reglas para Gemini CLI en este repo.

Las reglas de trabajo son las mismas para todos los agentes y viven en dos archivos:

- `CLAUDE.md`: las reglas del repo. Es la única fuente; léelo entero antes de cualquier tarea y
  síguelo como si estuviera escrito para ti.
- `AGENTS.md`: dónde está GALA.REPO (el repo central, que solo se lee) y las costumbres de trabajo
  con varios agentes (actualizar desde GitHub, una rama por tarea, pull request en borrador, no
  aflojar comprobaciones).

Este archivo no copia ninguna regla. Si algo no cuadra, manda `CLAUDE.md`.

Las dos líneas siguientes hacen que Gemini CLI cargue los dos archivos siempre, en cada sesión:

@./CLAUDE.md
@./AGENTS.md
