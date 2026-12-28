# CLAUDE.md — GALA.ICONS

Mapa para Claude. Este repo son **las librerías de iconos de GALA** y la galería web donde se
consultan. Cada librería se dibuja por código, se compila en una fuente con ligaduras (se escribe
`coche` y aparece el icono) y se publica sola en GitHub Pages al cambiar `main`.

## Relación con GALA.REPO

- **GALA.REPO es el cerebro de GALA** y la fuente de marca. Antes de diseñar un icono o una librería se
  leen allí `CLAUDE.md`, `contexto/design.md` y `contexto/marca.md`. Nada visual fuera de `design.md`
  ni nada verbal fuera de `marca.md`: si falta, se pregunta.
- **Dónde está GALA.REPO:** en `D:\repositorios\GALA.REPO` (PC de Rodri). Antes de empezar se
  actualiza con `git -C D:\repositorios\GALA.REPO pull --ff-only` y se lee de ahí; desde este repo
  solo se lee. Si no se puede, se dice y se lee desde GitHub.
- Este repo **no tiene Project de Claude propio**: se trabaja desde el Project «GALA», conectando los
  dos repos (decisión del usuario, 01-12-2026; registrada en GALA.REPO, `contexto/decisiones.md`).
- Copia de tokens de `design.md` que usa la galería (`web/galeria.js`): `negro-gala` `#1A1A1A`,
  `amarillo-gala` `#FDC300`, `blanco` `#FFFFFF`, `hueso` `#F5F5F3`, `grafito` `#424242`. Si cambian en
  `design.md`, se actualizan aquí por PR.
- La obra (fuentes compiladas, exportaciones para el equipo) va en Drive:
  `GALA AI Labs/proyectos/herramientas-internas/iconos/` (sin año; GALA.REPO, CLAUDE.md).
- **Qué iconos usa GALA** (decisión del usuario, 02-12-2026; GALA.REPO, `contexto/decisiones.md` y
  `contexto/design.md`, «Iconos Lucide»): lo corporativo (web, señalética, carteles, flyers, informes)
  usa **Lucide**, librería externa de código abierto. «Pizarra» queda, de momento, para uso interno y
  la plantilla de redes `carrusel-caliope`. Los iconos que le falten a Lucide se dibujan en su estilo
  y viven aquí, en la librería `lucide` (decisión del usuario, 10-12-2026). Los iconos de Lucide no
  se copian: si Lucide entero entra en la galería sigue por decidir. No se empieza otra librería
  propia sin que el usuario lo pida.

## Estructura

```
CLAUDE.md                 Este mapa.
AGENTS.md, GEMINI.md      Para Codex y Gemini: remiten a este mapa y dicen dónde está GALA.REPO.
README.md                 Qué es el repo y cómo se usa, para personas.
requirements.txt          Dependencias de Python para compilar.
librerias/<clave>/        Una carpeta por librería. Hoy: pizarra/ y lucide/ (propios en estilo Lucide).
  iconos.py               Catálogo (geometría, nombres, etiquetas, categorías), estilo, validar() y
                          los datos de la librería (CLAVE, TITULO, DESCRIPCION, FUENTE).
  reglas.md               Reglas de diseño de la librería. Se leen antes de dibujar.
  correcciones.md         Cada corrección del usuario, convertida en regla.
  plan.md                 Lista de iconos previstos y dibujados.
herramientas/
  tamano_claude_md.py     Falla si este CLAUDE.md pasa de 16 KB (lo lanza el CI).
  comprobar.py            Lanza los pasos del CI con una línea PASS/FAIL por paso (y test_comprobar.py).
  construir.py            Construye la web (_site/) con todas las librerías.
  fuente.py               Compila una librería en .otf y .woff2 con ligaduras.
web/
  galeria.js              La galería (plantilla: construir.py le añade las librerías y la versión).
  index.html              Página de la galería en GitHub Pages.
.github/workflows/publicar.yml   Compila en cada PR; compila y publica en cada cambio de main.
```

## Cómo se trabaja

- **Añadir o corregir un icono:** leer `reglas.md` y `correcciones.md` de su librería; dibujar en
  `iconos.py`; renderizar a 120 y 24 px y compararlo con sus vecinos; pasar el checklist de
  `reglas.md`. El nombre (minúsculas, guiones, sin tildes) es también su ligadura en la fuente.
- **Corrección del usuario:** va a `correcciones.md` de la librería como regla; si vale para todos sus
  iconos, también a `reglas.md`.
- **Librería nueva:** carpeta `librerias/<clave>/` con un `iconos.py` que exponga lo mismo que el de
  `pizarra` (CLAVE igual al nombre de la carpeta, TITULO, DESCRIPCION, FUENTE, LADO, INTENSIDAD,
  ICONOS, CATEGORIAS, `categoria()`, `svg()`, `validar()`), más sus `reglas.md`, `correcciones.md` y
  `plan.md`. La galería la añade sola a su selector y abre con la primera: una librería va detrás si
  declara `ORDEN` (hoy, `lucide`). Su estilo y su nombre los decide el usuario.
- **Comprobar antes de subir:** `python3 herramientas/comprobar.py`. Lanza los pasos del CI, leídos
  de `.github/workflows/publicar.yml`, con una línea `PASS`/`FAIL`/`SKIP` por paso, y su salida va en
  el PR. Entre ellos está `construir.py`, que se niega a construir si `validar()` encuentra problemas
  en cualquier librería.
- **Un fallo se arregla en dos pasos:** primero se demuestra en rojo (una prueba, o `validar()` o
  `comprobar.py` en `FAIL`) y después se arregla y se enseña en verde. Si solo se ve en el dibujo, se
  enseñan las capturas de antes y después (decisión del usuario, 14-12-2026; GALA.REPO,
  `contexto/decisiones.md`).
- **Quien hace el trabajo no lo revisa.** Si se puede, revisa el otro proveedor (Claude o GPT), siempre
  en una sesión nueva. Antes de dar un PR por listo se sigue la puerta 3 de `working-system` (GALA.REPO,
  `skills/working-system/SKILL.md`, §5): quién revisa en cada caso, qué es un cambio mínimo y cuándo se para.
- **Publicar:** fusionar en `main`. El workflow publica en
  https://rodrigojimenezgala.github.io/GALA.ICONS/ en un par de minutos.

## La galería en otras webs

Siempre dentro de un iframe: el código para pegar está en `web/incrustar.html` y en el README. El
marco aísla la galería de la web que la incluye (decisión del usuario, 01-12-2026, por seguridad: un
script cargado directamente correría con los permisos de la web y de sus sesiones de administración).
Dentro del marco la galería avisa de su altura con `postMessage` y el script del marco solo acepta ese
mensaje de `rodrigojimenezgala.github.io`. No se ofrece el script directo para webs con sesiones.

En la web de GALA Autoescuela va en un módulo «Código» de Divi, en
https://autoescuelagala.com/iconos-gala/. Lecciones del montaje en Divi (30-11-2026): todo el CSS va
acotado a `#gala-iconos`, con `!important` donde el tema pisa (botones, campos, barra de tamaño), y
los dibujos son máscaras CSS. El script inline de `incrustar.html` va en una línea y sin `&`, `<` ni
`>`, porque WordPress y Divi reescriben esos caracteres al guardar.

## Convenciones

- Todo en español; los mensajes de commit, en inglés (Conventional Commits).
- Todo cambio por rama y pull request (skill `github-workflow`); nunca directo a `main`.
- Las decisiones de estilo, nombres y marca son del usuario: Claude propone con su recomendación.
- Repo público: sin datos personales, contraseñas ni tokens.
