# GALA.ICONS

Librerías de iconos de GALA y su galería web.

**Galería:** https://rodrigojimenezgala.github.io/GALA.ICONS/ · también en
https://autoescuelagala.com/iconos-gala/

## Librerías

| Librería | Iconos | Fuente | Estilo |
| --- | --- | --- | --- |
| Pizarra | 100 | GALA Iconos-Pizarra | Trazo de rotulador, intensidad de mano «media» |
| Lucide (propios) | 1 | GALA Iconos-Lucide | Estilo Lucide: lienzo de 24, trazo de 2. Solo lo que Lucide no tiene |

«Pizarra» es, de momento, para uso interno y para la plantilla de redes de carruseles. Para lo
corporativo (web, señalética, carteles, flyers, informes) GALA usa [Lucide](https://lucide.dev),
librería de iconos de código abierto (decisión del 02-12-2026).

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

Dentro de un marco (iframe). El navegador aísla el marco: el código de la galería no puede tocar la
página que lo incluye ni sus sesiones, aunque algún día cambiara. Se pega tal cual (está también en
`web/incrustar.html`):

```html
<iframe id="gala-iconos-marco" src="https://rodrigojimenezgala.github.io/GALA.ICONS/" title="Galería de iconos GALA" style="width:100%;height:1600px;border:0;display:block" allow="clipboard-write" sandbox="allow-scripts allow-same-origin allow-downloads allow-popups"></iframe>
<script>window.addEventListener("message",function(e){if(e.origin!=="https://rodrigojimenezgala.github.io"||!e.data||e.data.tipo!=="gala-iconos-altura"){return;}document.getElementById("gala-iconos-marco").style.height=Number(e.data.altura)+"px";});</script>
```

- La galería avisa de su altura y el script ajusta el marco: no aparece un segundo scroll. El script
  solo atiende mensajes de `rodrigojimenezgala.github.io` y solo cambia la altura.
- `sandbox` impide además que el marco cambie la página que lo contiene; deja ejecutar la galería,
  copiar el nombre (`clipboard-write`) y descargar la fuente y los SVG.
- Se actualiza sola cuando cambia este repo. Con `?libreria=<clave>` al final de la dirección del
  marco, abre con esa librería.
- Dentro del marco la barra de búsqueda no queda fija al hacer scroll (decisión del usuario,
  01-12-2026, a cambio del aislamiento).

## Construir en local

```bash
pip install -r requirements.txt
python3 herramientas/construir.py   # deja la web en _site/
```

Para comprobar lo mismo que el CI antes de abrir un PR: `python3 herramientas/comprobar.py`
(necesita PyYAML). Escribe una línea por paso:

```
PASS pip install -r requirements.txt (2.0 s)
PASS python herramientas/construir.py _site (12.4 s)
PASS comprobar: 2 de 2 en verde
```
