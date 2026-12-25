# AGENTS.md — GALA.ICONS

Reglas para agentes que no son Claude (Codex y cualquier otro que lea `AGENTS.md`).

## Las reglas están en CLAUDE.md

`CLAUDE.md` es la única fuente de las reglas de este repo. Léelo entero antes de cualquier tarea y
síguelo como si estuviera escrito para ti. Este archivo no las copia ni las cambia; si algo de aquí
no cuadra con `CLAUDE.md`, manda `CLAUDE.md`.

## GALA.REPO, el repo central

La marca y lo común a todo GALA viven en **GALA.REPO**, no aquí. En el PC de Rodri está en
`D:\repositorios\GALA.REPO`. Antes de empezar, actualízalo y léelo de ahí:

```
git -C D:\repositorios\GALA.REPO pull --ff-only
```

Desde este repo **solo se lee**: no se cambia nada en GALA.REPO. Si esa carpeta no existe, no está
en `main` o el `pull` falla, dilo y léelo desde GitHub (`gh repo clone RodrigoJimenezGALA/GALA.REPO`
en una carpeta temporal, o `gh api`), no de memoria.

## Costumbres de trabajo

1. **Actualiza desde GitHub antes de empezar.** GitHub es la única fuente de verdad, no la carpeta
   del PC. Antes de tocar nada: `git fetch origin` y parte siempre de `origin/main` recién traído.
2. **Una rama por tarea, nunca en `main`.** Crea la rama desde `origin/main`
   (`git switch -c <agente>/<tema> origin/main`, por ejemplo `codex/arreglo-filtro`). No hagas
   commit ni push a `main`.
3. **Pull request en borrador.** Al terminar, sube la rama y abre el PR como borrador
   (`gh pr create --draft`). No lo fusiones: lo revisa y lo fusiona el usuario.
4. **Las comprobaciones no se aflojan.** Si una falla, se arregla el cambio, no la comprobación.
   Cambiar lo que mide el CI es decisión del usuario.
5. **No toques `CLAUDE.md`** salvo que el usuario lo pida en la tarea.
6. **Si algo no se puede comprobar, dilo** («no verificado»). No rellenes con suposiciones.

## Cuando te piden revisar

En software, quien hace el trabajo no lo revisa: si se puede, revisa el otro proveedor (Claude o GPT),
siempre en una sesión nueva. La norma completa está en la skill `working-system`, §5,
puerta 3 (en GALA.REPO, `skills/working-system/SKILL.md`). Si el encargo es revisar:

- **No cambies nada**: ni archivos, ni commits, ni ramas, ni comentarios en el PR. Las costumbres de
  arriba sobre crear rama y abrir PR no se aplican.
- Revisa el encargo y los cambios con `skills/quality-gate/references/reviewer-rubric.md` de GALA.REPO y
  responde con su formato, en español. Cada fallo, con su archivo, su línea y su prueba.
- Lo que no puedas leer o ejecutar va en «NOT REVIEWED». No lo des por bueno.

## Con varios agentes a la vez

Cada agente trabaja en su propia rama. Dos agentes no tocan los mismos archivos a la vez. Si una
tarea depende del trabajo de otra rama, espera a que esa rama esté fusionada y vuelve a actualizar
desde GitHub.
