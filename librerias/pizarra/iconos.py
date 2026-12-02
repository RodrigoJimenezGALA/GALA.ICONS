"""Librería «Pizarra» de GALA.ICONS: iconos con trazo de rotulador (creada el 30-11-2026 en GALA.REPO,
sistemas/iconos-a-mano; trasladada aquí el 01-12-2026).

Cada icono se define una vez como geometría limpia (trazos) y el «pulso de la mano» se aplica por
código con una semilla fija por icono y trazo: el dibujo es reproducible y cambia solo si cambian los
parámetros. Mismo enfoque que el círculo de la dirección «Apunte» (GALA.REPO, sistemas/documentos-html/trazos.py).

Rejilla: viewBox 0 0 48 48, zona útil 4–44. Trazo 3,2 u (≈ 6,7 % del lado: el mismo grosor relativo
que el círculo de Apunte, stroke-width .067em), remates y uniones redondos, color currentColor.
"""

from __future__ import annotations

import hashlib
import math
import random

# ---------- datos de la librería (los lee herramientas/construir.py) ----------

CLAVE = "pizarra"
TITULO = "Pizarra"
DESCRIPCION = "Trazo de rotulador sobre pizarra, intensidad de mano «media»."
FUENTE = dict(familia="GALA Iconos-Pizarra", archivo="gala-iconos-pizarra", postscript="GALAIconosPizarra")

LADO = 48
TRAZO = 3.2

INTENSIDAD = "media"  # elegida por el usuario el 30-11-2026 entre limpio, suave, media y marcada

# Intensidades de mano (las cuatro se conservan como referencia; el sistema usa INTENSIDAD). amp: oscilación perpendicular en unidades;
# vertice: cuánto se desplaza cada vértice (ángulos imperfectos); onda: longitud de onda del pulso,
# larga para que la línea se curve sin ondular (las ondas se descartaron en las flechas, 30-11-2026); cola: fracción de perímetro que se pasa de largo
# al cerrar una forma; giro: grados máximos de giro de cada trazo; esquina: suavizado de esquinas.
INTENSIDADES = {
    "limpio":   dict(amp=0.0,  vertice=0.0, onda=(30, 60), cola=0.0,  giro=0.0, esquina=0),
    "suave":    dict(amp=0.25, vertice=0.35, onda=(30, 60), cola=0.03, giro=0.8, esquina=2),
    "media":    dict(amp=0.45, vertice=0.65, onda=(26, 52), cola=0.05, giro=1.5, esquina=2),
    "marcada":  dict(amp=0.70, vertice=1.00, onda=(22, 44), cola=0.07, giro=2.5, esquina=3),
}


# ---------- geometría base ----------

def arco(cx, cy, r, a0, a1, n=None, ry=None):
    """Puntos de un arco de a0 a a1 grados (sentido horario en pantalla)."""
    ry = r if ry is None else ry
    n = n or max(8, int(abs(a1 - a0) / 6))
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def circulo(cx, cy, r):
    return dict(pts=arco(cx, cy, r, -90, 270)[:-1], cerrado=True, liso=True)


def rect(x, y, w, h, r=0):
    if r == 0:
        return dict(pts=[(x, y), (x + w, y), (x + w, y + h), (x, y + h)], cerrado=True)
    p = (arco(x + w - r, y + r, r, -90, 0, 4) + arco(x + w - r, y + h - r, r, 0, 90, 4)
         + arco(x + r, y + h - r, r, 90, 180, 4) + arco(x + r, y + r, r, 180, 270, 4))
    return dict(pts=p, cerrado=True, grupo=5)  # cada esquina redondeada se mueve en bloque


def linea(*pts):
    return dict(pts=list(pts), cerrado=False)


def forma(*pts):
    return dict(pts=list(pts), cerrado=True)


def poligono(cx, cy, r, lados, giro=0):
    return dict(pts=[(cx + r * math.cos(math.radians(giro + 360 * k / lados)),
                      cy + r * math.sin(math.radians(giro + 360 * k / lados))) for k in range(lados)], cerrado=True)


def tramo(pts, cerrado=False):
    """Trazo con curvas mezcladas con rectas: no se desplazan los vértices (las curvas se dentarían)."""
    return dict(pts=pts, cerrado=cerrado, liso=True)


def flecha_arco(cx, cy, r, a0, a1, cabeza=3.6):
    """Arco con punta de flecha al final (sentido de a0 a a1)."""
    a = math.radians(a1)
    px, py = cx + r * math.cos(a), cy + r * math.sin(a)
    s = 1 if a1 > a0 else -1
    tx, ty = -math.sin(a) * s, math.cos(a) * s
    nx, ny = math.cos(a), math.sin(a)
    return [tramo(arco(cx, cy, r, a0, a1)),
            linea((px - cabeza * tx + cabeza * nx, py - cabeza * ty + cabeza * ny), (px, py),
                  (px - cabeza * tx - cabeza * nx, py - cabeza * ty - cabeza * ny))]


def mover(trazos, escala=1.0, dx=0.0, dy=0.0):
    """Reutiliza trazos de otro icono, escalados y desplazados (p. ej. el coche en clase-practica)."""
    out = []
    for t in trazos:
        n = dict(t)
        n["pts"] = [(x * escala + dx, y * escala + dy) for x, y in t["pts"]]
        if "punto" in t:
            n["punto"] = t["punto"] * escala
        out.append(n)
    return out


def diagonal(x0, y0, x1, y1, ancho):
    """Rectángulo girado a lo largo de un eje (lápiz)."""
    l = math.dist((x0, y0), (x1, y1))
    nx, ny = -(y1 - y0) / l * ancho / 2, (x1 - x0) / l * ancho / 2
    return forma((x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny))


def girar(pts, grados, cx, cy, dx=0.0, dy=0.0):
    """Gira puntos alrededor de (cx, cy) y los desplaza: para dibujar en horizontal y colocar en diagonal."""
    a = math.radians(grados)
    return [(cx + dx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a),
             cy + dy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a)) for x, y in pts]


def engranaje(cx, cy, r_ext, r_int, dientes):
    pts = []
    paso = 360 / dientes
    for k in range(dientes):
        a = k * paso
        for da, r in ((-paso * .22, r_ext), (paso * .22, r_ext), (paso * .30, r_int), (paso * .70, r_int)):
            pts.append((cx + r * math.cos(math.radians(a + da)), cy + r * math.sin(math.radians(a + da))))
    return dict(pts=pts, cerrado=True)


CORAZON = [(24, 40), (10, 27), (6, 18), (9.5, 10), (17, 8), (24, 14), (31, 8), (38.5, 10), (42, 18), (38, 27)]


def punto(cx, cy, r=1.9):
    """Pieza pequeña rellena (la única excepción al trazo)."""
    return dict(pts=[(cx, cy)], punto=r)


# ---------- catálogo semilla ----------
# Casos que cubren: objeto simple (calendario), objeto con huecos (carnet), estructura con ruedas
# (coche), forma orgánica cerrada (casco), forma + hueco central (ubicación), señal con atributo.

# Trazos del coche, reutilizados en otros iconos (clase-practica).
COCHE = [
        linea((10, 34), (6, 34), (6, 27), (12, 25), (17, 17), (31, 17), (37, 25), (42, 27), (42, 34), (38, 34)),
        linea((20, 34), (28, 34)),
        forma((19, 24), (21.5, 20), (29, 20), (32, 24)),
        circulo(15, 34, 4.5), circulo(33, 34, 4.5),
]

ICONOS = {
    "coche": dict(etiquetas=["vehiculo", "turismo", "permiso-b", "autoescuela"], trazos=COCHE),
    "casco-moto": dict(etiquetas=["moto", "permiso-a", "proteccion"], trazos=[
        dict(pts=[(12, 39), (7.5, 31), (8, 21), (13, 13), (22, 8.5), (31, 9.5), (38, 15), (41.5, 23), (41.5, 31),
                  (39, 36), (33, 39)], cerrado=True, curva=True),
        forma((22, 21), (41.5, 21), (41.5, 29), (27, 29)),
        linea((13, 33), (25, 33)),
    ]),
    "carnet": dict(etiquetas=["permiso", "identificacion", "dni", "licencia"], trazos=[
        rect(5, 11, 38, 26, 3.5),
        circulo(15.5, 20.5, 3.6),
        dict(pts=[(9.5, 31.5), (11, 28), (15.5, 26.5), (20, 28), (21.5, 31.5)], cerrado=False, curva=True),
        linea((26, 20), (37, 20)), linea((26, 25), (35, 25)), linea((26, 30), (31, 30)),
    ]),
    "calendario": dict(etiquetas=["fecha", "horario", "convocatoria", "agenda"], trazos=[
        rect(6, 10, 36, 31, 3.5),
        linea((6, 18), (42, 18)),
        linea((16, 6), (16, 13)), linea((32, 6), (32, 13)),
        punto(15, 25.5), punto(24, 25.5), punto(33, 25.5), punto(15, 33.5), punto(24, 33.5),
    ]),
    "ubicacion": dict(etiquetas=["mapa", "sede", "direccion", "como-llegar"], trazos=[
        dict(pts=arco(24, 19, 13, 145, 395) + [(24, 44)], cerrado=True, liso=True),
        circulo(24, 19, 4.8),
    ]),
    "senal-peligro": dict(etiquetas=["trafico", "atencion", "aviso", "dgt"], trazos=[
        forma((24, 6), (43.5, 39.5), (4.5, 39.5)),
        linea((24, 17), (24, 28)),
        punto(24, 33.5, 2.1),
    ]),

    # ---- Lote 1 (30-11-2026): vehículos y tráfico ----
    "moto": dict(etiquetas=["motocicleta", "permiso-a", "vehiculo"], trazos=[
        circulo(11, 33, 6.5), circulo(37, 33, 6.5),
        linea((11, 33), (18, 25)), forma((18, 25), (21, 20), (30, 20), (31, 25)),
        linea((32, 15), (37, 33)), linea((28, 15), (34, 15)), linea((12, 21), (20, 21)),
    ]),
    "camion": dict(etiquetas=["transporte", "permiso-c", "mercancias", "cap"], trazos=[
        rect(4, 10, 24, 20, 2),
        linea((28, 30), (28, 16), (36, 16), (43, 23), (43, 30), (28, 30)),
        circulo(12, 34, 4), circulo(36, 34, 4),
    ]),
    "autobus": dict(etiquetas=["permiso-d", "transporte", "viajeros", "cap"], trazos=[
        rect(4, 9, 40, 21, 3),
        rect(8, 13, 32, 8, 1.5), linea((19, 13), (19, 21)), linea((30, 13), (30, 21)),
        circulo(13, 34, 4), circulo(35, 34, 4),
    ]),
    "furgoneta": dict(etiquetas=["vehiculo", "reparto", "transporte"], trazos=[
        linea((10, 34), (5, 34), (5, 16), (8, 13), (30, 13), (37, 20), (43, 23), (43, 34), (40, 34)),
        linea((20, 34), (30, 34)), linea((30, 13), (30, 21), (38, 21)), linea((22, 16), (22, 29)),
        circulo(15, 34, 4.5), circulo(35, 34, 4.5),
    ]),
    "remolque": dict(etiquetas=["permiso-be", "enganche", "carga"], trazos=[
        rect(14, 12, 28, 18, 2), linea((14, 26), (4, 29)), circulo(28, 34.5, 4.5),
    ]),
    "ambulancia": dict(etiquetas=["tes", "emergencias", "sanitario", "fp"], trazos=[
        linea((10, 34), (5, 34), (5, 16), (8, 13), (30, 13), (37, 20), (43, 23), (43, 34), (40, 34)),
        linea((20, 34), (30, 34)), linea((30, 13), (30, 21), (38, 21)),
        linea((16, 18), (16, 28)), linea((11, 23), (21, 23)),
        circulo(15, 34, 4.5), circulo(35, 34, 4.5),
    ]),
    "bicicleta": dict(etiquetas=["bici", "ciclista", "via"], trazos=[
        circulo(11, 31, 7), circulo(37, 31, 7),
        forma((11, 31), (23, 31), (18, 20)), linea((18, 20), (31, 20), (23, 31)),
        linea((30, 15), (37, 31)), linea((27, 15), (33, 14)), linea((18, 20), (17, 16)), linea((13, 16), (21, 16)),
    ]),
    "carretilla-elevadora": dict(etiquetas=["carretillero", "logistica", "almacen", "curso"], trazos=[
        rect(5, 21, 24, 10, 2), linea((9, 21), (11, 11), (23, 11), (25, 21)),
        linea((32, 7), (32, 33), (43, 33)), linea((29, 25), (32, 25)),
        circulo(11, 35, 4), circulo(24, 35, 4),
    ]),
    "senal-stop": dict(etiquetas=["trafico", "detencion", "senal"], trazos=[
        poligono(24, 24, 19.5, 8, 22.5), poligono(24, 24, 14, 8, 22.5),
    ]),
    "senal-prohibido": dict(etiquetas=["trafico", "prohibicion", "senal"], trazos=[
        circulo(24, 24, 19), linea((36, 12), (12, 36)),
    ]),
    "semaforo": dict(etiquetas=["trafico", "cruce", "luces"], trazos=[
        rect(15, 4, 18, 33, 4), circulo(24, 11.5, 3.6), circulo(24, 20.5, 3.6), circulo(24, 29.5, 3.6),
        linea((24, 37), (24, 44)),
    ]),
    "paso-peatones": dict(etiquetas=["peaton", "cebra", "trafico", "via"], trazos=[
        circulo(24, 7.5, 3.6), linea((24, 13), (22.5, 24)), linea((22.5, 24), (17, 32)), linea((22.5, 24), (29, 31.5)),
        linea((23.5, 16), (17.5, 21)), linea((23.5, 16), (30, 19.5)),
        linea((5, 41), (11, 41)), linea((16, 41), (22, 41)), linea((27, 41), (33, 41)), linea((38, 41), (43, 41)),
    ]),
    "cono": dict(etiquetas=["obras", "trafico", "practicas", "pista"], trazos=[
        linea((16, 38), (22, 6), (26, 6), (32, 38)), linea((8, 39), (40, 39)),
        linea((20, 16), (28, 16)), linea((18.3, 26), (29.7, 26)),
    ]),
    "volante": dict(etiquetas=["conducir", "practicas", "clase", "autoescuela"], trazos=[
        circulo(24, 24, 18.5), circulo(24, 24, 4.5),
        linea((5.5, 24), (19.5, 24)), linea((28.5, 24), (42.5, 24)), linea((24, 28.5), (24, 42.5)),
    ]),
    "cinturon": dict(etiquetas=["seguridad", "asiento", "conductor"], trazos=[
        circulo(24, 8.5, 4.5), linea((24, 15.5), (22, 30), (34, 30), (35, 42)),
        linea((14, 13), (15, 33), (30, 35)), linea((17, 15), (28, 29)),
    ]),
    "surtidor": dict(etiquetas=["gasolinera", "combustible", "repostar"], trazos=[
        rect(7, 7, 21, 35, 3), rect(11, 11, 13, 8, 1.2), linea((4, 42), (31, 42)),
        linea((28, 16), (34, 16), (37, 20), (37, 34), (34.5, 37), (32, 34)),
    ]),
    "aparcamiento": dict(etiquetas=["parking", "estacionar", "senal"], trazos=[
        rect(6, 6, 36, 36, 6),
        tramo([(19, 35), (19, 13), (26, 13)] + arco(26, 19, 6, -90, 90) + [(19, 25)]),
    ]),
    "velocimetro": dict(etiquetas=["velocidad", "limite", "cuadro"], trazos=[
        tramo(arco(24, 30, 19, 180, 360)), linea((24, 30), (34, 19)),
        linea((8.5, 21), (11.5, 22.5)), linea((24, 11), (24, 14.5)), linea((39.5, 21), (36.5, 22.5)),
        linea((5, 30), (43, 30)), punto(24, 30, 2.4),
    ]),
    "llave": dict(etiquetas=["llave-coche", "entrega", "acceso"], trazos=[
        circulo(15, 15, 9), circulo(13, 13, 2.6),
        linea((21.5, 21.5), (41, 41)), linea((32, 32), (36, 28)), linea((37, 37), (40.5, 33.5)),
    ]),
    "placa-l": dict(etiquetas=["novel", "conductor-novel", "senal", "permiso-b"], trazos=[
        rect(8, 8, 32, 32, 3.5), linea((19.5, 15), (19.5, 33), (30, 33)),
    ]),

    # ---- Lote 2 (30-11-2026): tráfico, conducción, autoescuela y examen ----
    "rotonda": dict(etiquetas=["glorieta", "trafico", "senal"], trazos=[
        circulo(24, 24, 19.5),
        *flecha_arco(24, 24, 9.5, 30, 110), *flecha_arco(24, 24, 9.5, 150, 230), *flecha_arco(24, 24, 9.5, 270, 350),
    ]),
    "carretera": dict(etiquetas=["via", "trayecto", "viaje", "trafico"], trazos=[
        linea((13, 43), (20, 5)), linea((35, 43), (28, 5)),
        linea((24, 40), (24, 33)), linea((24, 26), (24, 20)), linea((24, 13), (24, 9)),
    ]),
    "ceda-el-paso": dict(etiquetas=["trafico", "senal", "preferencia"], trazos=[
        forma((4.5, 8), (43.5, 8), (24, 41)), forma((14, 13.5), (34, 13.5), (24, 31)),
    ]),
    "velocidad-maxima": dict(etiquetas=["limite", "velocidad", "senal", "trafico"], trazos=[
        circulo(24, 24, 19.5),
        tramo([(22, 15.5), (14.5, 15.5), (14, 22.5)] + arco(18, 27.5, 5.2, -120, 150)),
        tramo(arco(30.5, 24, 4.6, -90, 270, ry=8.5)[:-1], cerrado=True),
    ]),
    "curva-peligrosa": dict(etiquetas=["trafico", "senal", "precaucion", "curva"], trazos=[
        forma((24, 6), (43.5, 39.5), (4.5, 39.5)),
        dict(pts=[(20, 35), (20.5, 28), (27, 23.5), (27.5, 16.5)], cerrado=False, curva=True),
        linea((24.5, 19.5), (27.5, 15.5), (30.5, 19.5)),
    ]),
    "radar": dict(etiquetas=["control", "velocidad", "multa", "trafico"], trazos=[
        rect(6, 12, 22, 14, 3), circulo(19.5, 19, 3.4), linea((14, 26), (14, 43)),
        tramo(arco(31, 19, 5, -45, 45)), tramo(arco(31, 19, 10, -40, 40)),
    ]),
    "punto-recarga": dict(etiquetas=["electrico", "recargar", "coche-electrico", "enchufe"], trazos=[
        rect(7, 7, 21, 35, 3), linea((19.5, 13), (14, 23), (21, 23), (15.5, 33)), linea((4, 42), (31, 42)),
        linea((28, 16), (34, 16), (37, 20), (37, 34), (34.5, 37), (32, 34)),
    ]),
    "retrovisor": dict(etiquetas=["espejo", "mirar", "conducir"], trazos=[
        rect(5, 17, 38, 14, 6), linea((24, 17), (24, 8)), linea((13, 27), (17, 21)), linea((19, 27), (23, 21)),
    ]),
    "neumatico": dict(etiquetas=["rueda", "taller", "mantenimiento"], trazos=[
        circulo(24, 24, 18.5), circulo(24, 24, 10), punto(24, 24, 2.6),
        punto(24, 17.5, 1.5), punto(30.2, 26, 1.5), punto(17.8, 26, 1.5),
    ]),
    "intermitente": dict(etiquetas=["senalizar", "girar", "cuadro", "luces"], trazos=[
        forma((4, 24), (14, 15), (14, 20), (20, 20), (20, 28), (14, 28), (14, 33)),
        forma((44, 24), (34, 15), (34, 20), (28, 20), (28, 28), (34, 28), (34, 33)),
    ]),
    "motor": dict(etiquetas=["mecanica", "taller", "averia"], trazos=[
        rect(11, 15, 25, 20, 2), linea((17, 15), (17, 10), (29, 10), (29, 15)),
        linea((11, 21), (6, 21), (6, 29), (11, 29)), linea((36, 20), (42, 17), (42, 33), (36, 30)),
    ]),
    "patinete": dict(etiquetas=["vmp", "movilidad", "patinete-electrico"], trazos=[
        linea((9, 34), (33, 34)), linea((33, 34), (37, 9)), linea((32, 9), (41, 9)),
        circulo(9, 38, 4), circulo(37, 38, 4),
    ]),
    "tractor": dict(etiquetas=["agricola", "vehiculo", "campo"], trazos=[
        circulo(14, 31, 10), circulo(37, 35, 6),
        linea((7, 21), (9, 8), (22, 8), (24, 21)), linea((24, 21), (24, 29), (31, 29)),
        linea((24, 21), (41, 21), (42, 28)), linea((34, 21), (34, 14)),
    ]),
    "examen-test": dict(etiquetas=["test", "examen-teorico", "preguntas", "dgt"], trazos=[
        rect(9, 5, 30, 38, 3),
        linea((14, 14.5), (16.5, 17), (20.5, 12)), linea((24, 15), (34, 15)),
        linea((14, 24), (16.5, 26.5), (20.5, 21.5)), linea((24, 24.5), (34, 24.5)),
        punto(17, 34), linea((24, 34), (31, 34)),
    ]),
    "aprobado": dict(etiquetas=["apto", "medalla", "exito", "examen"], trazos=[
        circulo(24, 19, 13), linea((18, 19.5), (22.5, 24), (30, 15.5)),
        linea((17, 30), (14, 43), (19.5, 40.5), (22, 32.5)), linea((31, 30), (34, 43), (28.5, 40.5), (26, 32.5)),
    ]),
    "pregunta": dict(etiquetas=["duda", "ayuda", "faq", "consulta"], trazos=[
        circulo(24, 21, 16.5), linea((13.5, 33.5), (9, 43), (19.5, 37)),
        tramo(arco(24, 17, 5.2, 190, 395) + [(24, 25)]), punto(24, 30.5, 2.1),
    ]),
    "cronometro": dict(etiquetas=["tiempo", "duracion", "rapido", "intensivo"], trazos=[
        circulo(24, 27, 16), linea((24, 11), (24, 6.5)), linea((19.5, 5.5), (28.5, 5.5)),
        linea((36, 14), (39, 11)), linea((24, 27), (24, 18.5)), punto(24, 27, 2.2),
    ]),
    "clase-teorica": dict(etiquetas=["aula", "teoria", "clase", "formacion"], trazos=[
        rect(4, 4, 40, 20, 2), linea((10, 11), (28, 11)), linea((10, 17.5), (22, 17.5)),
        *[t for x in (12, 24, 36) for t in (circulo(x, 33.5, 3.2), tramo(arco(x, 47, 7, 205, 335)))],
    ]),
    "profesor": dict(etiquetas=["docente", "formador", "instructor"], trazos=[
        circulo(14, 14, 5.5), tramo(arco(14, 42, 11, 190, 350)),
        rect(29, 6, 15, 13, 2), linea((22, 31), (31, 21)),
    ]),
    "alumno": dict(etiquetas=["estudiante", "alumna", "matricula"], trazos=[
        circulo(24, 10, 5.5), tramo(arco(24, 33, 12, 200, 340)),
        forma((11, 29), (24, 32.5), (37, 29), (37, 40), (24, 43.5), (11, 40)), linea((24, 32.5), (24, 43.5)),
    ]),

    # ---- Lote 3 (01-12-2026): formación y aula, oficios ----
    "libro": dict(etiquetas=["manual", "lectura", "temario", "teoria"], trazos=[
        rect(10, 5, 28, 37, 3), linea((16, 5), (16, 42)), linea((21, 14), (32, 14)), linea((21, 20), (29, 20)),
    ]),
    "cuaderno": dict(etiquetas=["apuntes", "libreta", "notas"], trazos=[
        rect(12, 5, 28, 38, 3), *[linea((7, y), (15, y)) for y in (11, 18, 25, 32, 39)],
        linea((20, 15), (34, 15)), linea((20, 22), (34, 22)), linea((20, 29), (30, 29)),
    ]),
    "lapiz": dict(etiquetas=["escribir", "editar", "inscripcion", "rellenar"], trazos=[
        diagonal(13, 35, 37, 11, 9.5), forma((13 - 3.36, 35 - 3.36), (5.5, 42.5), (13 + 3.36, 35 + 3.36)),
        linea((30.3, 17.7 - 6.7), (30.3 + 6.7, 17.7)),
    ]),
    "birrete": dict(etiquetas=["graduacion", "titulo", "estudios", "fp"], trazos=[
        forma((24, 9), (44, 17.5), (24, 26), (4, 17.5)),
        linea((12, 21.5), (12, 30)), linea((36, 21.5), (36, 30)), tramo(arco(24, 30, 12, 0, 180, ry=5)),
        linea((24, 17.5), (40, 22), (40, 32)),
    ]),
    "diploma": dict(etiquetas=["titulo", "graduacion", "fin-de-curso"], trazos=[
        forma(*girar([(5, 17.5), (41, 17.5), (41, 30.5), (5, 30.5)], -30, 24, 24)),
        tramo(girar(arco(41, 24, 3.5, -90, 270, ry=6.5)[:-1], -30, 24, 24), cerrado=True),
        tramo(girar(arco(41, 24.5, 1.4, 90, 400, ry=2.6), -30, 24, 24)),
        linea(*girar([(21, 17.5), (21, 30.5)], -30, 24, 24)), linea(*girar([(25, 17.5), (25, 30.5)], -30, 24, 24)),
    ]),
    "pizarra": dict(etiquetas=["clase", "explicacion", "aula"], trazos=[
        rect(5, 5, 38, 26, 2), linea((14, 31), (10, 43)), linea((34, 31), (38, 43)),
        linea((11, 13), (27, 13)), linea((11, 20), (20, 20)),
    ]),
    "ordenador": dict(etiquetas=["portatil", "online", "teleformacion", "aula-virtual"], trazos=[
        rect(9, 8, 30, 22, 2.5), rect(3, 33, 42, 5.5, 2.5),
    ]),
    "movil": dict(etiquetas=["telefono", "app", "whatsapp", "llamar"], trazos=[
        rect(14, 4, 20, 40, 4), linea((21, 9.5), (27, 9.5)), punto(24, 38),
    ]),
    "videoclase": dict(etiquetas=["video", "online", "streaming", "clase-en-directo"], trazos=[
        rect(5, 7, 38, 26, 3), forma((20, 14), (30.5, 20), (20, 26)), linea((24, 33), (24, 39)), linea((15, 40.5), (33, 40.5)),
    ]),
    "auriculares": dict(etiquetas=["audio", "escuchar", "atencion", "podcast"], trazos=[
        tramo(arco(24, 27, 16.5, 180, 360)), rect(5, 25, 9, 15, 3.5), rect(34, 25, 9, 15, 3.5),
    ]),
    "idea": dict(etiquetas=["bombilla", "consejo", "truco", "creatividad"], trazos=[
        tramo([(19, 34)] + arco(24, 18, 12, 125, 415) + [(29, 34)]),
        linea((19, 34), (29, 34)), linea((20.5, 39.5), (27.5, 39.5)),
        linea((4.5, 18), (8, 18)), linea((40, 18), (43.5, 18)), linea((9, 5), (11.5, 7.5)), linea((39, 5), (36.5, 7.5)),
    ]),
    "objetivo": dict(etiquetas=["diana", "meta", "aprobar", "proposito"], trazos=[
        circulo(22, 26, 17), circulo(22, 26, 9), punto(22, 26, 2.6),
        linea((22, 26), (38, 10)), linea((38, 10), (38, 4.5)), linea((38, 10), (43.5, 10)),
    ]),
    "grupo": dict(etiquetas=["alumnos", "equipo", "personas", "comunidad"], trazos=[
        circulo(24, 13, 5.5), tramo(arco(24, 42, 12, 200, 340)),
        circulo(10.5, 19, 4), tramo(arco(10.5, 43, 7.5, 212, 328)),
        circulo(37.5, 19, 4), tramo(arco(37.5, 43, 7.5, 212, 328)),
    ]),
    "certificado": dict(etiquetas=["acreditacion", "titulo", "diploma", "certificado-profesionalidad"], trazos=[
        rect(5, 6, 38, 26, 2.5), linea((11, 13), (30, 13)), linea((11, 19.5), (23, 19.5)),
        circulo(34, 30, 5.5), linea((31, 35), (29, 43)), linea((37, 35), (39, 43)),
    ]),
    "clase-practica": dict(etiquetas=["practicas", "conducir", "autoescuela", "circuito"], trazos=[
        *mover(COCHE, 0.82, -1, 7),
        linea((37.5, 42), (40, 29), (41.5, 29), (44, 42)), linea((36, 42.5), (45, 42.5)),
    ]),
    "grua": dict(etiquetas=["remolcar", "asistencia", "averia", "vehiculo"], trazos=[
        linea((28, 30), (28, 16), (36, 16), (43, 23), (43, 30), (28, 30)),
        linea((4, 30), (28, 30)), linea((24, 26), (10, 10)), linea((10, 10), (10, 19)),
        tramo(arco(12.5, 21.5, 2.5, 180, 450)),
        circulo(12, 34, 4), circulo(36, 34, 4),
    ]),
    "casco-obra": dict(etiquetas=["obra", "prl", "seguridad", "construccion", "epi"], trazos=[
        tramo(arco(24, 30, 15, 180, 360)), rect(3, 30, 42, 6, 3), linea((24, 15), (24, 23)),
    ]),
    "chaleco": dict(etiquetas=["epi", "seguridad", "reflectante", "prl"], trazos=[
        forma((14, 6), (19.5, 6), (24, 17), (28.5, 6), (34, 6), (38.5, 14), (38.5, 42), (9.5, 42), (9.5, 14)),
        linea((24, 17), (24, 42)), linea((9.5, 29), (19.5, 29)), linea((28.5, 29), (38.5, 29)),
    ]),
    "guantes": dict(etiquetas=["epi", "proteccion", "prl", "manipulacion"], trazos=[
        dict(pts=[(15, 33), (13.5, 23), (7.5, 17.5), (9.5, 13.5), (15.5, 17), (16.5, 8), (22, 5.5), (27.5, 6.5),
                  (32.5, 9), (33, 33)], cerrado=True, curva=True),
        linea((22, 9), (22, 18)), linea((27.5, 9.5), (27.5, 18)), rect(13, 33, 22, 8, 2),
    ]),
    "llave-inglesa": dict(etiquetas=["herramienta", "taller", "mantenimiento", "reparacion"], trazos=[
        forma(*girar([(2, 21), (30, 21), (32, 17), (45, 17), (45, 21.5), (38, 21.5), (38, 26.5), (45, 26.5), (45, 31),
                      (32, 31), (30, 27), (2, 27)], -45, 24, 24, 0, 0)),
    ]),

    # ---- Lote 4 (01-12-2026): oficios, sanidad, contacto ----
    "martillo": dict(etiquetas=["herramienta", "construccion", "bricolaje", "oficios"], trazos=[
        diagonal(21.2, 11.2, 36.8, 26.8, 8.5), linea((26, 22), (8, 40)),
    ]),
    "destornillador": dict(etiquetas=["herramienta", "electricidad", "montaje", "oficios"], trazos=[
        diagonal(8, 40, 19, 29, 8.5), linea((19, 29), (35, 13)), linea((33, 9), (39, 15)),
    ]),
    "soldadura": dict(etiquetas=["soldador", "metal", "sector-metal", "curso"], trazos=[
        diagonal(7, 41, 20, 28, 7.5), linea((20, 28), (29, 19)),
        linea((34, 14), (40, 8)), linea((35, 19), (42, 19)), linea((29, 13), (29, 6)), punto(39, 25, 1.8),
    ]),
    "engranaje": dict(etiquetas=["configuracion", "mecanica", "proceso", "industria"], trazos=[
        engranaje(24, 24, 19, 14.5, 8), circulo(24, 24, 6),
    ]),
    "extintor": dict(etiquetas=["incendios", "prl", "emergencias", "seguridad"], trazos=[
        rect(14, 15, 17, 29, 6), linea((22.5, 15), (22.5, 9)), linea((16, 8), (28, 8)),
        linea((22.5, 10.5), (34, 10.5), (37.5, 19)), linea((18.5, 25), (26.5, 25)),
    ]),
    "caja": dict(etiquetas=["paquete", "envio", "logistica", "almacen"], trazos=[
        rect(7, 16, 34, 26, 2), forma((5, 16), (10, 7), (38, 7), (43, 16)), linea((24, 7), (24, 24)),
    ]),
    "palet": dict(etiquetas=["logistica", "almacen", "carga", "carretillero"], trazos=[
        rect(13, 6, 22, 14, 2), rect(4, 20, 40, 5.5, 1.5), rect(4, 33, 40, 5.5, 1.5),
        linea((9, 25.5), (9, 33)), linea((24, 25.5), (24, 33)), linea((39, 25.5), (39, 33)),
    ]),
    "almacen": dict(etiquetas=["nave", "logistica", "deposito", "industria"], trazos=[
        linea((4, 18), (24, 6), (44, 18)), linea((7.5, 17), (7.5, 42)), linea((40.5, 17), (40.5, 42)),
        rect(15, 25, 18, 17, 1), linea((15, 30.5), (33, 30.5)), linea((15, 36), (33, 36)), linea((4, 42), (44, 42)),
    ]),
    "escalera": dict(etiquetas=["altura", "trabajos-en-altura", "prl", "mantenimiento"], trazos=[
        linea((14, 43), (19, 5)), linea((34, 43), (29, 5)),
        linea((18.1, 12), (29.9, 12)), linea((17.0, 20), (31.0, 20)), linea((16.0, 28), (32.0, 28)), linea((14.9, 36), (33.1, 36)),
    ]),
    "electricidad": dict(etiquetas=["rayo", "electrico", "energia", "electricista"], trazos=[
        forma((28.5, 4), (12.5, 27), (22.5, 27), (19, 44), (35.5, 19.5), (25.5, 19.5), (30.5, 4)),
    ]),
    "botiquin": dict(etiquetas=["primeros-auxilios", "sanitario", "salud", "tes"], trazos=[
        rect(5, 13, 38, 28, 3), linea((18, 13), (18, 8), (30, 8), (30, 13)),
        linea((24, 20), (24, 34)), linea((17, 27), (31, 27)),
    ]),
    "estetoscopio": dict(etiquetas=["medico", "sanitario", "salud", "fp"], trazos=[
        tramo([(12, 6), (12, 15)] + arco(20, 15, 8, 180, 0) + [(28, 6)]),
        tramo([(20, 23), (20, 31)] + arco(28, 31, 8, 180, 90) + [(29.5, 39)]),
        circulo(34, 38, 4.5),
    ]),
    "corazon-pulso": dict(etiquetas=["salud", "cardio", "constantes", "rcp"], trazos=[
        dict(pts=CORAZON, cerrado=True, curva=True),
        linea((4, 25), (15, 25), (18.5, 19), (22.5, 31), (26.5, 21), (29, 25), (44, 25)),
    ]),
    "termometro": dict(etiquetas=["temperatura", "fiebre", "salud"], trazos=[
        tramo([(19, 31.1), (19, 9)] + arco(24, 9, 5, 180, 360) + [(29, 31.1)] + arco(24, 36, 7, -44.4, 224.4)[1:], cerrado=True),
        linea((24, 34), (24, 17)), linea((29, 15), (33, 15)), linea((29, 21), (33, 21)),
    ]),
    "camilla": dict(etiquetas=["hospital", "paciente", "sanitario", "tes"], trazos=[
        circulo(13, 15, 4), linea((19.5, 17), (39, 17)),
        rect(7, 22, 35, 7, 2), linea((5, 12), (5, 29)), linea((5, 29), (44, 29)),
        linea((11, 29), (11, 38)), linea((38, 29), (38, 38)), punto(11, 41, 2.2), punto(38, 41, 2.2),
    ]),
    "desfibrilador": dict(etiquetas=["dea", "rcp", "emergencias", "salud"], trazos=[
        dict(pts=CORAZON, cerrado=True, curva=True),
        forma((26, 14), (18, 27), (24, 27), (21.5, 35), (30, 22.5), (24.5, 22.5), (28, 14)),
    ]),
    "telefono": dict(etiquetas=["llamar", "contacto", "atencion", "llamada"], trazos=[
        dict(pts=[(9, 6), (16, 5), (19.5, 13.5), (15.5, 18), (21, 27), (30, 32.5), (34.5, 28.5), (43, 32), (42.5, 39),
                  (36, 43), (25, 40), (14, 31), (7.5, 19)], cerrado=True, curva=True),
    ]),
    "email": dict(etiquetas=["correo", "mail", "contacto", "mensaje"], trazos=[
        rect(4, 10, 40, 28, 3), linea((6, 13), (24, 27), (42, 13)),
    ]),
    "web": dict(etiquetas=["internet", "online", "pagina-web", "idioma"], trazos=[
        circulo(24, 24, 19), tramo(arco(24, 24, 8, -90, 270, ry=19)[:-1], cerrado=True),
        linea((5, 24), (43, 24)), linea((8, 14), (40, 14)), linea((8, 34), (40, 34)),
    ]),
    "chat": dict(etiquetas=["mensaje", "conversacion", "whatsapp", "atencion"], trazos=[
        rect(5, 7, 38, 26, 7), linea((13.5, 33), (10, 42), (22, 33)),
        punto(15, 20, 2.2), punto(24, 20, 2.2), punto(33, 20, 2.2),
    ]),

    # ---- Lote 5 (01-12-2026): contacto y sedes, acciones y avisos ----
    "horario": dict(etiquetas=["reloj", "hora", "abierto", "turno"], trazos=[
        circulo(24, 24, 18.5), linea((24, 24), (24, 12.5)), linea((24, 24), (32.5, 28.5)), punto(24, 24, 2.2),
    ]),
    "sede": dict(etiquetas=["edificio", "oficina", "centro", "autoescuela"], trazos=[
        rect(10, 5, 28, 37, 2),
        *[linea((x, y), (x + 4, y)) for y in (12, 19, 26) for x in (16, 28)],
        linea((20, 42), (20, 33), (28, 33), (28, 42)), linea((5, 42), (43, 42)),
    ]),
    "casa": dict(etiquetas=["hogar", "inicio", "portada", "vivienda"], trazos=[
        linea((5, 24), (24, 7), (43, 24)), linea((11, 19.5), (11, 41), (37, 41), (37, 19.5)),
        linea((20, 41), (20, 30), (28, 30), (28, 41)),
    ]),
    "usuario": dict(etiquetas=["persona", "perfil", "cuenta", "portal-del-alumno"], trazos=[
        circulo(24, 15, 7.5), tramo(arco(24, 44, 15.5, 195, 345)),
    ]),
    "buscar": dict(etiquetas=["lupa", "busqueda", "encontrar"], trazos=[
        circulo(20, 20, 12.5), linea((29.5, 29.5), (41.5, 41.5)),
    ]),
    "informacion": dict(etiquetas=["info", "aviso", "detalle", "ayuda"], trazos=[
        circulo(24, 24, 19), punto(24, 15, 2.5), linea((24, 21.5), (24, 34)),
    ]),
    "mapa": dict(etiquetas=["ruta", "plano", "localizacion", "como-llegar"], trazos=[
        forma((5, 10), (17, 6), (31, 10), (43, 6), (43, 38), (31, 42), (17, 38), (5, 42)),
        linea((17, 6), (17, 38)), linea((31, 10), (31, 42)),
    ]),
    "check": dict(etiquetas=["hecho", "correcto", "incluido", "confirmar"], trazos=[
        linea((8, 25), (19, 36), (41, 12)),
    ]),
    "cerrar": dict(etiquetas=["cancelar", "no-incluido", "error", "aspa"], trazos=[
        linea((11, 11), (37, 37)), linea((37, 11), (11, 37)),
    ]),
    # ---- Bajo demanda (02-12-2026): iconos que pide un encargo ----
    "avion-papel": dict(etiquetas=["enviar", "compartir", "mandar", "mensaje", "redes"], trazos=[
        forma((43, 6), (5, 21), (18, 28), (30, 41)), linea((43, 6), (18, 28)), linea((18, 28), (18, 39), (24.5, 33)),
    ]),
    "flecha": dict(etiquetas=["siguiente", "ir", "continuar", "direccion"], trazos=[
        linea((6, 24), (40, 24)), linea((28.5, 12.5), (40.5, 24), (28.5, 35.5)),
    ]),
    "descarga": dict(etiquetas=["descargar", "bajar", "pdf", "archivo"], trazos=[
        linea((24, 5), (24, 29)), linea((14, 20), (24, 30), (34, 20)), linea((6, 30), (6, 41), (42, 41), (42, 30)),
    ]),
    "estrella": dict(etiquetas=["destacado", "favorito", "valoracion", "opinion"], trazos=[
        forma((24.0, 5.5), (28.8, 18.4), (42.5, 19.0), (31.8, 27.5), (35.5, 40.8), (24.0, 33.2), (12.5, 40.8), (16.2, 27.5), (5.5, 19.0), (19.2, 18.4)),
    ]),
    "euro": dict(etiquetas=["precio", "pago", "financiacion", "oferta"], trazos=[
        tramo(arco(27, 24, 14.5, 40, 320)), linea((6, 20), (27, 20)), linea((6, 28.5), (25, 28.5)),
    ]),
    "regalo": dict(etiquetas=["promocion", "navidad", "sorteo", "descuento"], trazos=[
        rect(8, 21, 32, 21, 2), rect(5, 14, 38, 7, 2), linea((24, 14), (24, 42)),
        dict(pts=[(24, 14), (18.5, 6), (13.5, 8.5), (15.5, 13)], cerrado=True, curva=True),
        dict(pts=[(24, 14), (29.5, 6), (34.5, 8.5), (32.5, 13)], cerrado=True, curva=True),
    ]),
}


# ---------- pulso de la mano ----------

def _semilla(*partes) -> int:
    return int(hashlib.md5("|".join(map(str, partes)).encode()).hexdigest()[:8], 16)


def _catmull_denso(pts, cerrado, paso=0.6):
    """Interpola una curva suave que pasa por los puntos (para trazos marcados como curva)."""
    P = pts + pts[:3] if cerrado else [pts[0]] + pts + [pts[-1]]
    out = []
    rango = range(len(pts)) if cerrado else range(len(pts) - 1)
    for i in rango:
        p0, p1, p2, p3 = (P[i - 1] if (cerrado and i == 0) else P[i]), P[i + 1], P[i + 2], P[i + 3]
        if cerrado:
            p0, p1, p2, p3 = P[i - 1 if i else len(pts) - 1], P[i], P[i + 1], P[i + 2]
        seg = math.dist(p1, p2)
        n = max(2, int(seg / paso))
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                   + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not cerrado:
        out.append(pts[-1])
    return out


def _densificar(pts, cerrado, paso=0.6):
    P = pts + [pts[0]] if cerrado else pts
    out = []
    for a, b in zip(P, P[1:]):
        n = max(1, int(math.dist(a, b) / paso))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    if not cerrado:
        out.append(P[-1])
    return out


def _chaikin(pts, veces, cerrado):
    for _ in range(veces):
        P = pts + [pts[0]] if cerrado else pts
        nuevo = [] if cerrado else [P[0]]
        for a, b in zip(P, P[1:]):
            nuevo += [(.75 * a[0] + .25 * b[0], .75 * a[1] + .25 * b[1]), (.25 * a[0] + .75 * b[0], .25 * a[1] + .75 * b[1])]
        if not cerrado:
            nuevo.append(P[-1])
        pts = nuevo
    return pts


def _a_path(pts, cerrado):
    if cerrado:
        pts = pts + [pts[0]]
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(1, len(pts)):
        p0, p1 = pts[i - 1], pts[i]
        pm = pts[i - 2] if i > 1 else p0
        p2 = pts[i + 1] if i + 1 < len(pts) else p1
        c1 = (p0[0] + (p1[0] - pm[0]) / 6, p0[1] + (p1[1] - pm[1]) / 6)
        c2 = (p1[0] - (p2[0] - p0[0]) / 6, p1[1] - (p2[1] - p0[1]) / 6)
        d += f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p1[0]:.1f} {p1[1]:.1f}"
    return d + ("Z" if cerrado else "")


def _mano(trazo, cfg, semilla):
    pts, cerrado = trazo["pts"], trazo["cerrado"]
    rnd = random.Random(semilla)
    if cfg["vertice"] and not (trazo.get("curva") or trazo.get("liso")):
        j, g = cfg["vertice"], trazo.get("grupo", 1)
        desp = [(rnd.uniform(-j, j), rnd.uniform(-j, j)) for _ in range(0, len(pts), g)]
        pts = [(x + desp[i // g][0], y + desp[i // g][1]) for i, (x, y) in enumerate(pts)]
    if trazo.get("liso") and cfg["vertice"]:  # las curvas no se dentan: se achatan un poco, como a mano
        e = 1 + rnd.uniform(-1, 1) * cfg["vertice"] * 0.06
        cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
        pts = [(cx + (x - cx) * e, cy + (y - cy) / e) for x, y in pts]
    if trazo.get("curva"):
        base = _catmull_denso(pts, cerrado)
    elif trazo.get("liso"):
        base = _densificar(pts, cerrado)
    else:  # esquinas: se densifica primero, así el suavizado solo redondea el vértice, no lo corta
        base = _chaikin(_densificar(pts, cerrado), cfg["esquina"], cerrado) if cfg["esquina"] else _densificar(pts, cerrado)
    if cfg["amp"] == 0:
        return _a_path(base, cerrado)
    # La mano no cierra la forma: arranca en un punto al azar y se pasa de largo un poco.
    if cerrado:
        k = rnd.randrange(len(base))
        base = base[k:] + base[:k]
        extra = int(len(base) * cfg["cola"])
        base = base + base[:extra + 1]
    n = len(base)
    largo = sum(math.dist(a, b) for a, b in zip(base, base[1:])) or 1
    ondas = [(rnd.uniform(*cfg["onda"]), rnd.uniform(0, 6.28), rnd.uniform(.5, 1)) for _ in range(3)]
    norm = sum(a for _, _, a in ondas)
    out, s = [], 0.0
    for i, p in enumerate(base):
        if i:
            s += math.dist(base[i - 1], p)
        a, b = base[max(i - 1, 0)], base[min(i + 1, n - 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        l = math.hypot(tx, ty) or 1
        nx, ny = -ty / l, tx / l
        off = cfg["amp"] * sum(a_ * math.sin(2 * math.pi * s / lam + ph) for lam, ph, a_ in ondas) / norm
        if cerrado and s > largo * (1 - cfg["cola"] * 1.2):  # al pasarse de largo, la mano se abre hacia fuera
            off += cfg["amp"] * 1.2 * (s - largo * (1 - cfg["cola"] * 1.2)) / (largo * cfg["cola"] * 1.2 or 1)
        out.append((p[0] + nx * off, p[1] + ny * off))
    # Giro leve de todo el trazo alrededor de su centro.
    g = math.radians(rnd.uniform(-cfg["giro"], cfg["giro"]))
    cx = sum(p[0] for p in out) / n
    cy = sum(p[1] for p in out) / n
    out = [(cx + (x - cx) * math.cos(g) - (y - cy) * math.sin(g), cy + (x - cx) * math.sin(g) + (y - cy) * math.cos(g)) for x, y in out]
    paso = 5  # un punto cada ≈ 3 u basta para la curva y aligera el archivo
    out = out[::paso] + ([out[-1]] if (n - 1) % paso else [])
    return _a_path(out, False)


def svg(nombre: str, intensidad: str = "media", id_raiz: bool = False) -> str:
    cfg = INTENSIDADES[intensidad]
    partes = []
    for i, t in enumerate(equilibrar(ICONOS[nombre]["trazos"])):
        if "punto" in t:
            rnd = random.Random(_semilla(nombre, i, "p"))
            j = cfg["amp"] * 0.3
            x, y = t["pts"][0][0] + rnd.uniform(-j, j), t["pts"][0][1] + rnd.uniform(-j, j)
            partes.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{t["punto"]}" fill="currentColor" stroke="none"/>')
        else:
            partes.append(f'<path d="{_mano(t, cfg, _semilla(nombre, i))}"/>')
    attrs = f' id="{nombre}"' if id_raiz else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg"{attrs} viewBox="0 0 {LADO} {LADO}" fill="none" stroke="currentColor" '
            f'stroke-width="{TRAZO}" stroke-linecap="round" stroke-linejoin="round">' + "".join(partes) + "</svg>")


# ---------- equilibrio óptico ----------
# Un icono alargado (proporción ≥ 1,6) se ve más pequeño que uno cuadrado aunque ocupe el mismo ancho:
# su lado mayor se estira hasta LADO_ALARGADO. Y todo icono se centra en la rejilla. Solo cambian la
# escala y la posición, nunca el dibujo ni el grosor del trazo (reglas.md, «Equilibrio óptico»).

PROPORCION_ALARGADO = 1.6
LADO_ALARGADO = 41.5
TOLERANCIA_CENTRO = 1.0


def caja(trazos):
    P = [p for t in trazos for p in t["pts"]]
    return min(p[0] for p in P), min(p[1] for p in P), max(p[0] for p in P), max(p[1] for p in P)


def equilibrar(trazos):
    x0, y0, x1, y1 = caja(trazos)
    w, h = x1 - x0, y1 - y0
    mayor, menor = max(w, h), max(min(w, h), 1e-6)
    escala = max(1.0, LADO_ALARGADO / mayor) if mayor / menor >= PROPORCION_ALARGADO else 1.0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if escala == 1.0 and abs(cx - LADO / 2) <= TOLERANCIA_CENTRO and abs(cy - LADO / 2) <= TOLERANCIA_CENTRO:
        return trazos
    return mover(trazos, escala, LADO / 2 - cx * escala, LADO / 2 - cy * escala)


# ---------- categorías ----------
# Grupos de la biblioteca (plan-biblioteca.md). La guía busca también por la categoría y sus sinónimos:
# «vehiculo» encuentra todos los vehículos aunque no lo lleven en sus etiquetas.

CATEGORIAS = {
    "vehiculos": dict(titulo="Vehículos y permisos", sinonimos=["vehiculo", "transporte", "permisos", "conducir"],
                  iconos=["coche", "moto", "casco-moto", "camion", "autobus", "furgoneta", "remolque", "ambulancia", "bicicleta", "carretilla-elevadora", "patinete", "tractor", "grua"]),
    "trafico": dict(titulo="Tráfico y vía", sinonimos=["senales", "senal", "via", "dgt", "carretera", "normas"],
                  iconos=["senal-peligro", "senal-stop", "senal-prohibido", "semaforo", "paso-peatones", "cono", "aparcamiento", "rotonda", "carretera", "ceda-el-paso", "velocidad-maxima", "curva-peligrosa", "punto-recarga", "radar"]),
    "conduccion": dict(titulo="Conducción y vehículo", sinonimos=["conducir", "coche", "mecanica", "taller"],
                  iconos=["volante", "cinturon", "surtidor", "velocimetro", "llave", "placa-l", "retrovisor", "neumatico", "intermitente", "motor"]),
    "autoescuela": dict(titulo="Autoescuela y examen", sinonimos=["examen", "carnet", "permiso", "clases"],
                  iconos=["carnet", "calendario", "examen-test", "aprobado", "pregunta", "cronometro", "clase-teorica", "clase-practica", "profesor", "alumno"]),
    "formacion": dict(titulo="Formación y aula", sinonimos=["aula", "curso", "cursos", "estudiar", "clase", "teleformacion"],
                  iconos=["libro", "cuaderno", "lapiz", "birrete", "diploma", "pizarra", "ordenador", "movil", "videoclase", "auriculares", "idea", "objetivo", "grupo", "certificado"]),
    "oficios": dict(titulo="Oficios y cursos", sinonimos=["herramientas", "trabajo", "prl", "industria", "profesional"],
                  iconos=["casco-obra", "chaleco", "guantes", "llave-inglesa", "martillo", "destornillador", "soldadura", "engranaje", "extintor", "caja", "palet", "almacen", "escalera", "electricidad"]),
    "sanidad": dict(titulo="Sanidad (FP)", sinonimos=["salud", "sanitario", "medico", "emergencias", "fp"],
                  iconos=["botiquin", "estetoscopio", "corazon-pulso", "termometro", "camilla", "desfibrilador"]),
    "contacto": dict(titulo="Contacto y sedes", sinonimos=["sede", "sedes", "comunicacion", "atencion", "web"],
                  iconos=["ubicacion", "telefono", "email", "web", "chat", "horario", "sede", "casa", "usuario", "buscar", "informacion", "mapa"]),
    "acciones": dict(titulo="Acciones y avisos", sinonimos=["interfaz", "botones", "avisos", "iconos-web"],
                  iconos=["check", "cerrar", "flecha", "descarga", "estrella", "euro", "regalo", "avion-papel"]),
}


def categoria(nombre: str) -> str:
    return next(c for c, d in CATEGORIAS.items() if nombre in d["iconos"])


# ---------- validación ----------
# Lo que se puede comprobar sin criterio humano (reglas.md, «Comprobaciones automáticas»).

MARGEN = (3, 45)  # la geometría limpia vive aquí: deja sitio al medio trazo (1,6) y al pulso de la mano


def validar() -> list[str]:
    import re
    problemas = []
    for nombre, d in ICONOS.items():
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", nombre):
            problemas.append(f"{nombre}: nombre fuera de norma (minúsculas, guiones, sin tildes ni ñ)")
        if sum(nombre in c["iconos"] for c in CATEGORIAS.values()) != 1:
            problemas.append(f"{nombre}: tiene que estar en una sola categoría (CATEGORIAS)")
        if len(d.get("etiquetas", [])) < 3:
            problemas.append(f"{nombre}: menos de 3 etiquetas de búsqueda")
        for t in equilibrar(d["trazos"]):
            for x, y in t["pts"]:
                if not (MARGEN[0] <= x <= MARGEN[1] and MARGEN[0] <= y <= MARGEN[1]):
                    problemas.append(f"{nombre}: punto ({x:.1f}, {y:.1f}) fuera de {MARGEN[0]}–{MARGEN[1]}")
                    break
    return problemas
