# GALA.ICONS

Librerías de iconos de GALA y su galería web.

**Galería:** https://rodrigojimenezgala.github.io/GALA.ICONS/ · también en
https://autoescuelagala.com/iconos-gala/

## Librerías

| Librería | Iconos | Fuente | Estilo |
| --- | --- | --- | --- |
| Pizarra | 100 | GALA Iconos-Pizarra | Trazo de rotulador, intensidad de mano «media» |

## Usar los iconos

- **En la galería:** pasa el ratón para ver el nombre y haz clic para copiarlo. Busca por nombre,
  etiqueta o grupo («vehículo» encuentra todos los vehículos). Cambia el tamaño, el fondo y el color
  del icono.
- **Con la fuente:** descárgala desde la galería («Descargar fuente»), instálala y escribe el nombre
  del icono en minúsculas con esa fuente: `coche`, `llave-inglesa`, `senal-peligro`. El icono toma el
  color y el tamaño del texto. También se puede insertar desde el panel de glifos (códigos en
  `glifos.csv`). Las ligaduras tienen que estar activas: Illustrator e InDesign las traen activas.
- **En SVG:** «Descargar SVG» baja un .zip con todos los iconos de la librería, editables.

## Poner la galería en una web

```html
<div id="gala-iconos"></div>
<script src="https://rodrigojimenezgala.github.io/GALA.ICONS/galeria.js" defer></script>
```

Se actualiza sola cuando cambia este repo.

## Construir en local

```bash
pip install -r requirements.txt
python3 herramientas/construir.py   # deja la web en _site/
```
