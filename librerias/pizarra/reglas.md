# Reglas de los iconos a mano

Cómo se diseña un icono de GALA para que conviva con los demás. Se lee antes de dibujar uno nuevo,
junto con `correcciones.md`. Las cifras salen de `iconos.py` y de la revisión de los 100 primeros
iconos (30-11 y 01-12-2026). Base de método: «Anatomía de un icono» V1.1, sin la segunda tinta.

Niveles: **obligatorio** (si no se cumple, el icono no entra), **recomendado** (por defecto; se
rompe con un motivo de significado), **prohibido**.

## 1. Orden de construcción

**Significado → silueta → detalle mínimo → mano.** Primero se decide qué es el encargo:

| Tipo | Qué se dibuja | Ejemplos |
| --- | --- | --- |
| Objeto | El objeto reconocible, nada más | `casa`, `llave`, `extintor` |
| Objeto + atributo | Objeto neutro + un símbolo que cambia su significado | `punto-recarga` (surtidor + rayo), `aprobado` (medalla + check) |
| Objeto + acción | Objeto + verbo visual | `descarga` (flecha que entra en la bandeja), `clase-practica` (coche + cono) |
| Persona | Busto o figura simple, sin cara ni ropa | `usuario`, `profesor`, `alumno` |

La complejidad la pide el significado, nunca un número de trazos. Mediana de la biblioteca: 4 trazos
por icono; ninguno pasa de 10.

## 2. Medidas (obligatorio)

| Medida | Valor |
| --- | --- |
| Rejilla | `viewBox 0 0 48 48` |
| Zona de la geometría | 3–45 en ambos ejes (`MARGEN` en `iconos.py`). Deja sitio al medio trazo y al pulso de la mano |
| Zona habitual del dibujo | 4–44. El lado mayor del dibujo, entre 26 (`cerrar`) y 42 (`ordenador`) |
| Trazo | 3,2 u (≈ 6,7 % del lado), el grosor relativo del círculo de la dirección «Apunte» |
| Remates y uniones | Redondos |
| Color | `currentColor`: el icono toma el color del texto. Un solo color |
| Rellenos | Solo piezas pequeñas con `punto()` (radio 1,5–2,6): puntos del calendario, botón del móvil, cabeza de la `i` |

## 3. La mano (obligatorio)

Intensidad **media** (decisión del usuario, 30-11-2026). No se dibuja «a mano» a ojo: se dibuja la
geometría limpia y la mano la pone el código con semilla fija.

- Cada vértice se desplaza hasta 0,65 u: los ángulos no salen perfectos.
- La línea se curva con una onda larga (26–52 u). **Prohibido** ondular: se descartó en las flechas
  de «Apunte» (30-11-2026).
- Las formas cerradas no cierran exactas: se pasan un 5 % y la cola se abre un poco hacia fuera.
- Cada trazo gira hasta 1,5°.
- Las curvas (círculos, arcos) no se dentan: se achatan un poco. Por eso se marcan con `circulo()`
  o `tramo()`, nunca con muchos vértices sueltos.
- Las esquinas redondeadas de `rect()` se mueven en bloque.

## 4. Silueta y detalle

1. **Se reconoce por la silueta** (obligatorio). Si al ver solo el contorno no se adivina el objeto,
   falta un rasgo o sobra uno.
2. **Prueba de 24 px** (obligatorio). Cada icono se mira a 24 px: lo que se emborrona se quita.
3. **Hueco mínimo** (obligatorio). Todo hueco cerrado deja al menos ≈ 3 u libres por dentro,
   descontado el trazo (unas 6,5 u de centro a centro). Si no cabe, se quita o se convierte en
   un `punto()`. Ejemplo: las ventanillas de 4–5 u de `camion` y `ambulancia` eran manchas y se
   quitaron.
4. **Sin marcos dentro de marcos** (obligatorio, corrección del usuario en `carnet`). Si un elemento
   interior se entiende solo, se quita su contenedor.
5. **Vista que explica el objeto** (recomendado). Vehículos de lado; señales y pantallas de frente;
   herramientas en diagonal de abajo a la izquierda a arriba a la derecha (`lapiz`, `martillo`,
   `llave-inglesa`, `destornillador`). La diagonal es parte del objeto: no se endereza.
6. **Detalle indicativo** (recomendado). Dos o tres líneas sugieren texto o datos (`carnet`,
   `certificado`, `pizarra`). Sin letras reales, salvo cuando la letra es el símbolo (`aparcamiento`,
   `placa-l`, `velocidad-maxima`).

## 5. Equilibrio óptico (obligatorio, automático)

Un icono alargado se ve más pequeño que uno cuadrado aunque ocupe el mismo ancho. `equilibrar()` en
`iconos.py` lo corrige al generar, sin tocar el dibujo ni el grosor del trazo:

- Si un lado mide 1,6 veces el otro o más, el lado mayor se estira hasta 41,5 u (el máximo que deja
  el margen de 3–45).
- Todo icono se centra en la rejilla si su centro se aparta más de 1 u de (24, 24).

Se dibuja la geometría donde resulte cómodo; el centrado y la escala los pone el código. Límite
conocido: los vehículos muy anchos (`coche`) siguen viéndose algo más ligeros que los cuadrados,
porque el ancho no da más de sí (01-12-2026).

## 6. Ruedas, cabezas y patas: lo que se confunde

Lecciones de la revisión de los lotes 1 a 5. Cada una costó un redibujo:

| Riesgo | Pasó en | Cómo se evita |
| --- | --- | --- |
| Círculos en fila a la altura del suelo se leen como ruedas | `clase-teorica` (cabezas) | Las personas llevan hombros (`tramo` de arco bajo la cabeza) |
| Líneas que bajan de un objeto se leen como patas | `diploma` (cintas) | Nada cuelga hacia abajo si no son patas |
| Rayas paralelas entre dos líneas se leen como escalera | `paso-peatones` | Añadir el sujeto (el peatón) y dejar las rayas como suelo |
| Círculo con mango se lee como lupa | `llave-inglesa` | La boca de la herramienta tiene que verse abierta |
| Círculo con rayitas alrededor se lee como sol | `neumatico` | Llanta concéntrica y tornillos, sin rayos |
| Rectángulo con una línea dentro se lee como barra | `retrovisor` | Reflejos en diagonal |
| Superficie con patas se lee como mesa | `camilla` | Añadir lo que la define (el paciente) |

## 7. Personas

Bustos o figuras de palo: cabeza (`circulo`) y hombros (`tramo` de arco), o cuerpo de líneas para una
acción (`paso-peatones`, `cinturon`). Sin cara, pelo, ropa ni género marcado. En grupo, la del centro
un poco mayor (`grupo`).

## 8. Símbolos con cuidado

- **Cruz sanitaria:** la cruz roja sobre blanco es un emblema protegido. Lo sanitario se dibuja con
  objetos (`botiquin`, `estetoscopio`). La cruz negra dentro de un objeto (maletín, ambulancia) es
  el símbolo genérico de primeros auxilios (si se mantiene en `ambulancia`: por confirmar con el usuario).
- **Marcas de terceros** (WhatsApp, redes): no se dibujan; están en GALA.REPO, `contexto/iconos/redes/`.
- **Señales de tráfico:** forma y lectura de la señal real (DGT), sin su color. Comprobar el término
  en GALA.REPO, `contexto/vocabulario-vial.md`.
- **Prohibido** calcar o partir de iconos de otras librerías (Font Awesome Whiteboard incluida): el
  estilo inspira, el dibujo es propio.

## 9. Nombres y etiquetas (obligatorio)

- Nombre en minúsculas, con guiones y sin tildes ni ñ: `senal-peligro`, `casco-moto`.
- El nombre dice qué se ve (`llave`), no para qué se usa; los usos van en las etiquetas
  (`llave-coche`, `entrega`).
- Variantes de un mismo concepto: sufijo `-alt` (`casa-alt`), convención del usuario (30-11-2026).
- Al menos 3 etiquetas de búsqueda, en español, con las palabras que usaría el equipo (`permiso-b`,
  `cap`, `tes`, `dgt`).
- Una sola categoría en `CATEGORIAS` (vehículos, tráfico, conducción, autoescuela, formación, oficios,
  sanidad, contacto, acciones). La guía busca también por la categoría y sus sinónimos.

## 10. Cómo se añade un icono

1. Leer estas reglas y `correcciones.md`. Buscar en el catálogo un icono parecido y reutilizar sus
   proporciones (o sus trazos: `COCHE`, `CORAZON`, `mover()`).
2. Dibujar la geometría limpia en `iconos.py` con los ayudantes (`linea`, `forma`, `rect`, `circulo`,
   `tramo`, `arco`, `poligono`, `diagonal`, `girar`, `flecha_arco`, `engranaje`, `punto`).
3. Renderizar con intensidad «media» a 120 px y a 24 px, junto a sus vecinos de la biblioteca.
4. Pasar el checklist (sección 11). Lo que falle se redibuja antes de enseñarlo.
5. El usuario revisa en la guía. Cada corrección suya se escribe en `correcciones.md` como regla; si
   vale para todos los iconos, también aquí.
6. Marcar el icono en `plan.md` (si estaba previsto) y comprobar con `python3 herramientas/construir.py`.
   Al fusionar en `main`, la galería y la fuente se publican solas. El nombre del icono pasa a ser su ligadura: solo puede llevar
   a–z, 0–9 y guion.

## 11. Checklist

- ¿Se reconoce por la silueta, sin el detalle?
- ¿Se entiende a 24 px?
- ¿Algún hueco cerrado tiene menos de ≈ 3 u libres por dentro?
- ¿Hay un marco dentro de otro marco?
- ¿Se puede confundir con otra cosa (sección 6)?
- ¿Tiene el mismo peso visual que sus vecinos al mismo tamaño?
- ¿Usa solo trazo y, como mucho, puntos pequeños rellenos?
- ¿Nombre y etiquetas cumplen la sección 9?

## 12. Comprobaciones automáticas

`validar()` en `iconos.py` comprueba nombre, número de etiquetas, que el icono esté en una sola categoría y que la geometría, ya equilibrada,
esté dentro de 3–45. `herramientas/construir.py` se niega a construir si encuentra un problema.

## Pendiente

- Niveles «aprobado» y «canónico».
