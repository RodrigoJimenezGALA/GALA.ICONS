# Reglas de los iconos propios en estilo Lucide

Cómo se dibuja un icono de GALA para que conviva con los de Lucide. Se lee antes de dibujar uno
nuevo, junto con `correcciones.md`. La referencia es la guía de diseño de Lucide
(https://lucide.dev/guide/design/icon-design-guide) y GALA.REPO, `contexto/design.md`, «Iconos Lucide».

## 1. Cuándo entra un icono aquí

- **Solo lo que Lucide no tiene.** Antes de dibujar se comprueba en la versión actual de Lucide, por
  nombre y por sinónimos. Si existe, se usa el suyo.
- **Los iconos de Lucide no se copian a esta librería.** Si uno necesita un cambio, se propone al
  usuario como icono propio, con otro nombre.
- **Cada icono entra con el encargo o el sistema que lo pidió** (`plan.md`).

## 2. Dibujo (obligatorio)

- Lienzo de 24 × 24. Trazo de 2, con remates y uniones redondos. Un solo color (`currentColor`).
- 1 de margen: los ejes de los trazos viven entre 2 y 22.
- 2 de aire entre piezas que no se tocan. Si no cabe, se quitan piezas; no se afina el trazo.
- Solo `<path>` y `<circle>`, sin estilos propios. El único relleno permitido es el punto
  (`<circle r="1" fill="currentColor"/>`), que es como Lucide dibuja las cabezas.
- **Personas:** la cabeza es el punto de Lucide, en `cy="4"`, y los hombros empiezan en `y=8`, como
  en `person` y `person-wheelchair` (`correcciones.md`, 10-12-2026).

## 3. Nombre

Minúsculas, guiones, sin tildes ni ñ, en español. Es también su ligadura en la fuente.

## 4. Antes de subir

1. Renderizarlo a 120 y 24 px junto a iconos de Lucide de su misma familia (para una persona,
   `person` y `person-wheelchair`).
2. Verlo en su uso real (para señalética, dentro del cuadro de la señal).
3. `python3 herramientas/construir.py`.

## Comprobaciones automáticas

`validar()` en `iconos.py`: nombre en norma, una sola categoría, al menos tres etiquetas, formas solo
`<path>` y `<circle>` sin estilos propios, y nada fuera del margen (2–22).
