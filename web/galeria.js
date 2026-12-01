/* Galería de GALA.ICONS. Plantilla: herramientas/construir.py rellena __LIBRERIAS__ y __VERSION__.
 *
 * Uso recomendado en otras webs: dentro de un iframe (ver README, «Poner la galería en una web»). El
 * navegador aísla el marco: este código no puede tocar la página que lo incluye ni sus sesiones.
 * Dentro de un marco la galería lo detecta sola: avisa de su altura a la página (postMessage) para que
 * el marco crezca sin scroll propio, quita la barra fija y muestra «Copiado» junto al icono.
 * Uso directo (sin aislamiento; solo en webs propias sin sesiones de administración):
 *   <div id="gala-iconos"></div><script src="https://rodrigojimenezgala.github.io/GALA.ICONS/galeria.js" defer></script>
 *
 * Todo el CSS va acotado a #gala-iconos y los dibujos son máscaras CSS: el tema de la web no los altera
 * (lecciones del montaje en Divi, 30-11-2026). Los datos de cada librería se cargan con una etiqueta
 * <script> (no fetch): así no dependen de cabeceras CORS.
 */
(function () {
  "use strict";
  var LIBRERIAS = __LIBRERIAS__;
  var VERSION = "__VERSION__";
  var INCRUSTADA = window.self !== window.top;
  var BASE = (document.currentScript && document.currentScript.src || "").replace(/galeria\.js(\?.*)?$/, "");

  var FONDOS = [
    { etiqueta: "Blanco", fondo: "#FFFFFF", tintas: [["negro", "#1A1A1A"], ["amarillo", "#FDC300"]] },
    { etiqueta: "Amarillo", fondo: "#FDC300", tintas: [["negro", "#1A1A1A"], ["blanco", "#FFFFFF"]] },
    { etiqueta: "Negro", fondo: "#1A1A1A", tintas: [["blanco", "#FFFFFF"], ["amarillo", "#FDC300"]] }
  ];

  var CSS = [
    "#gala-iconos{--negro:#1A1A1A;--amarillo:#FDC300;--blanco:#FFFFFF;--hueso:#F5F5F3;--grafito:#424242;--fondo:#FFFFFF;--tinta:#1A1A1A;--tam:64px;font-family:'Frutiger',Arial,sans-serif;color:var(--negro);background:var(--hueso);line-height:1.4;text-align:left}",
    "#gala-iconos *{box-sizing:border-box}",
    "#gala-iconos span{background:none}",
    "#gala-iconos [hidden]{display:none!important}",
    "#gala-iconos .gi-cab{background:var(--negro);color:var(--blanco);padding:28px 32px 22px;display:flex;flex-wrap:wrap;gap:16px 24px;align-items:flex-end;justify-content:space-between}",
    "#gala-iconos .gi-cab h1{margin:0;padding:0;font-size:28px;font-weight:900;letter-spacing:-.01em;color:var(--blanco);line-height:1.1}",
    "#gala-iconos .gi-cab h1 span{color:var(--amarillo)}",
    "#gala-iconos .gi-cab p{margin:6px 0 0;padding:0;color:#d6d6d6;font-size:14px}",
    "#gala-iconos .gi-descargas{display:flex;flex-wrap:wrap;gap:8px}",
    "#gala-iconos a.gi-boton{display:inline-flex;align-items:center;gap:6px;font-size:14px;font-weight:700;text-decoration:none!important;border-radius:6px;padding:9px 14px;line-height:1.2;border:1px solid var(--amarillo);box-shadow:none}",
    "#gala-iconos a.gi-boton.principal{background:var(--amarillo);color:var(--negro)!important}",
    "#gala-iconos a.gi-boton.secundario{background:transparent;color:var(--amarillo)!important}",
    "#gala-iconos a.gi-boton:hover{filter:brightness(1.08)}",
    "#gala-iconos .gi-barra{position:sticky;top:var(--gi-arriba,0);z-index:5;display:flex;flex-wrap:wrap;gap:14px 22px;align-items:center;padding:14px 32px;background:var(--blanco);border-bottom:1px solid #e4e4e0}",
    "#gala-iconos input[type=search],#gala-iconos select{font:inherit;font-size:16px;padding:9px 12px;border:1px solid #cfcfca!important;border-radius:6px;background:var(--blanco);color:var(--negro);margin:0;height:auto;box-shadow:none}",
    "#gala-iconos input[type=search]{min-width:220px}",
    "#gala-iconos .gi-grupo{display:flex;align-items:center;gap:8px;font-size:13px;color:var(--grafito);margin:0}",
    "#gala-iconos button{font:inherit;font-size:13px;border:0;border-radius:0;background:var(--blanco);padding:8px 11px;margin:0;cursor:pointer;color:var(--negro);line-height:1.2;text-transform:none;letter-spacing:0;box-shadow:none;min-height:0;width:auto}",
    "#gala-iconos .gi-fondo[aria-pressed=true]{background:var(--negro);color:var(--blanco)}",
    "#gala-iconos .gi-fondos{display:flex;flex-wrap:wrap;gap:8px}",
    "#gala-iconos .gi-derecha{margin-left:auto}",
    "#gala-iconos .gi-op{display:inline-flex;align-items:center;gap:6px;border:1px solid #cfcfca;border-radius:6px;background:var(--blanco);overflow:hidden}",
    "#gala-iconos .gi-op .gi-tinta{display:none}",
    "#gala-iconos .gi-op.activo{padding-right:8px}",
    "#gala-iconos .gi-op.activo .gi-tinta{display:inline-block}",
    "#gala-iconos .gi-op.activo .gi-fondo{border-right:1px solid #cfcfca}",
    "#gala-iconos .gi-tinta{width:22px;height:22px;padding:0;border-radius:4px;border:1px solid #9E9E9E}",
    "#gala-iconos .gi-tinta[aria-pressed=true]{outline:2px solid var(--negro);outline-offset:2px}",
    "#gala-iconos input[type=range]{-webkit-appearance:none!important;appearance:none!important;width:150px!important;height:22px!important;min-height:0!important;margin:0!important;padding:0!important;border:0!important;border-radius:0!important;background:transparent!important;box-shadow:none!important;cursor:pointer}",
    "#gala-iconos input[type=range]::-webkit-slider-runnable-track{height:4px;border:0;border-radius:2px;background:#cfcfca}",
    "#gala-iconos input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;appearance:none;width:16px;height:16px;margin-top:-6px;border:0;border-radius:50%;background:#1A1A1A}",
    "#gala-iconos input[type=range]::-moz-range-track{height:4px;border:0;border-radius:2px;background:#cfcfca}",
    "#gala-iconos input[type=range]::-moz-range-thumb{width:16px;height:16px;border:0;border-radius:50%;background:#1A1A1A}",
    "#gala-iconos input[type=range]:focus-visible{outline:2px solid #1A1A1A!important;outline-offset:4px}",
    "#gala-iconos .gi-valor{min-width:44px;font-variant-numeric:tabular-nums;font-weight:400;color:var(--negro)}",
    "#gala-iconos .gi-cuenta{font-size:13px;color:var(--grafito)}",
    "#gala-iconos .gi-cuerpo{padding:28px 32px 60px}",
    "#gala-iconos .gi-rejilla{display:grid;grid-template-columns:repeat(auto-fill,minmax(calc(var(--tam) + 56px),1fr));gap:14px}",
    "#gala-iconos .gi-icono{position:relative;background:var(--fondo);border:1px solid #e4e4e0;border-radius:10px;aspect-ratio:1;display:flex;align-items:center;justify-content:center;cursor:pointer;transition:border-color .12s,transform .12s}",
    "#gala-iconos .gi-icono:hover,#gala-iconos .gi-icono:focus-visible{border-color:var(--negro);outline:none;transform:translateY(-2px);z-index:2}",
    "#gala-iconos .gi-dibujo{display:block!important;width:var(--tam)!important;height:var(--tam)!important;margin:0;padding:0;border:0;background:var(--tinta)!important;-webkit-mask:var(--m) center/contain no-repeat;mask:var(--m) center/contain no-repeat}",
    "#gala-iconos .gi-nombre{position:absolute;left:50%;top:calc(100% + 8px);transform:translateX(-50%);background:var(--negro)!important;color:var(--blanco);font-size:13px;font-weight:700;padding:6px 10px;border-radius:6px;white-space:nowrap;opacity:0;pointer-events:none;transition:opacity .12s}",
    "#gala-iconos .gi-nombre::after{content:'';position:absolute;bottom:100%;left:50%;margin-left:-5px;border:5px solid transparent;border-bottom-color:var(--negro)}",
    "#gala-iconos .gi-icono:hover .gi-nombre,#gala-iconos .gi-icono:focus-visible .gi-nombre{opacity:1}",
    "#gala-iconos .gi-vacio,#gala-iconos .gi-cargando{color:var(--grafito);font-size:15px;padding:30px 0;margin:0}",
    "#gala-iconos .gi-aviso{position:fixed;left:50%;bottom:26px;transform:translateX(-50%) translateY(20px);background:var(--amarillo)!important;color:var(--negro);font-weight:700;font-size:14px;padding:10px 16px;border-radius:6px;opacity:0;transition:.18s;pointer-events:none;z-index:99999}",
    "#gala-iconos .gi-aviso.ver{opacity:1;transform:translateX(-50%) translateY(0)}",
    "#gala-iconos.gi-incrustada .gi-barra{position:static}",
    "#gala-iconos.gi-incrustada .gi-aviso{display:none}",
    "#gala-iconos .gi-icono.copiado .gi-nombre{opacity:1;background:var(--amarillo)!important;color:var(--negro)}",
    "#gala-iconos .gi-icono.copiado .gi-nombre::after{border-bottom-color:var(--amarillo)}",
    "#gala-iconos .gi-pie{padding:0 32px 40px;margin:0;font-size:12px;color:var(--grafito);max-width:900px}",
    "@media(max-width:600px){#gala-iconos .gi-cab,#gala-iconos .gi-barra,#gala-iconos .gi-cuerpo,#gala-iconos .gi-pie{padding-left:16px;padding-right:16px}#gala-iconos input[type=search]{min-width:0;width:100%}#gala-iconos .gi-derecha{margin-left:0}}"
  ].join("\n");

  function normal(t) { return t.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").trim(); }
  function sinPlural(p) { return p.replace(/^(.{4,}?)(es|s)$/, "$1"); }
  function el(etiqueta, atributos, hijos) {
    var e = document.createElement(etiqueta);
    Object.keys(atributos || {}).forEach(function (k) {
      if (k === "texto") e.textContent = atributos[k];
      else if (k === "clase") e.className = atributos[k];
      else e.setAttribute(k, atributos[k]);
    });
    (hijos || []).forEach(function (h) { if (h) e.appendChild(h); });
    return e;
  }

  var cargadas = {};
  var esperando = {};
  window.GALAIconosRegistrar = function (clave, datos) {
    cargadas[clave] = datos;
    (esperando[clave] || []).forEach(function (f) { f(datos); });
    delete esperando[clave];
  };
  function cargar(lib, listo) {
    if (cargadas[lib.clave]) return listo(cargadas[lib.clave]);
    if (esperando[lib.clave]) return esperando[lib.clave].push(listo);
    esperando[lib.clave] = [listo];
    var s = document.createElement("script");
    s.src = BASE + lib.datos + "?v=" + VERSION;
    s.async = true;
    s.setAttribute("data-no-optimize", "1");
    document.head.appendChild(s);
  }

  function montar(raiz) {
    if (raiz.getAttribute("data-montada")) return;
    raiz.setAttribute("data-montada", "1");
    if (!document.getElementById("gala-iconos-css")) {
      document.head.appendChild(el("style", { id: "gala-iconos-css", texto: CSS }));
    }
    if (INCRUSTADA) {
      raiz.classList.add("gi-incrustada");
      var avisarAltura = function () {
        // Se mide la galería, no la ventana del marco: si no, el marco nunca encogería al filtrar.
        window.parent.postMessage({ tipo: "gala-iconos-altura", altura: Math.ceil(raiz.getBoundingClientRect().bottom + window.scrollY) }, "*");
      };
      if (window.ResizeObserver) new ResizeObserver(avisarAltura).observe(raiz);
      window.addEventListener("load", avisarAltura);
    }
    var pedida = raiz.getAttribute("data-libreria") || new URLSearchParams(location.search).get("libreria");
    var actual = LIBRERIAS.filter(function (l) { return l.clave === pedida; })[0] || LIBRERIAS[0];

    var titulo = el("h1", {}, []);
    titulo.innerHTML = "GALA Iconos <span>·</span> <b class='gi-lib-titulo'></b>";
    var subtitulo = el("p", { clase: "gi-sub" });
    var btnFuente = el("a", { clase: "gi-boton principal", download: "", texto: "Descargar fuente (.otf)" });
    var btnSvg = el("a", { clase: "gi-boton secundario", download: "", texto: "Descargar SVG (.zip)" });
    var cab = el("div", { clase: "gi-cab" }, [el("div", {}, [titulo, subtitulo]), el("div", { clase: "gi-descargas" }, [btnFuente, btnSvg])]);

    var selector = el("select", { "aria-label": "Librería de iconos" });
    LIBRERIAS.forEach(function (l) { selector.appendChild(el("option", { value: l.clave, texto: l.titulo })); });
    selector.value = actual.clave;
    var grupoLib = el("label", { clase: "gi-grupo" }, [document.createTextNode("Librería "), selector]);
    if (LIBRERIAS.length < 2) grupoLib.hidden = true;

    var buscar = el("input", { type: "search", placeholder: "Buscar: vehículo, permiso, fecha…", "aria-label": "Buscar icono" });
    var cuenta = el("span", { clase: "gi-cuenta" });
    var tam = el("input", { type: "range", min: "16", max: "120", step: "4", value: "64", "aria-label": "Tamaño de los iconos" });
    var valor = el("span", { clase: "gi-valor", texto: "64 px" });
    var fondos = el("div", { clase: "gi-fondos" });
    FONDOS.forEach(function (f, i) {
      var op = el("div", { clase: "gi-op" + (i === 0 ? " activo" : ""), "data-f": f.fondo });
      op.appendChild(el("button", { type: "button", clase: "gi-fondo", "aria-pressed": String(i === 0), texto: f.etiqueta }));
      f.tintas.forEach(function (t, j) {
        var b = el("button", { type: "button", clase: "gi-tinta", "data-t": t[1], title: "Icono " + t[0],
          "aria-label": "Icono " + t[0] + " sobre " + f.etiqueta.toLowerCase(), "aria-pressed": String(i === 0 && j === 0) });
        b.style.background = t[1];
        op.appendChild(b);
      });
      fondos.appendChild(op);
    });
    var barra = el("div", { clase: "gi-barra" }, [
      grupoLib, buscar, cuenta,
      el("label", { clase: "gi-grupo" }, [document.createTextNode("Tamaño "), tam, valor]),
      el("div", { clase: "gi-grupo gi-derecha" }, [document.createTextNode("Fondo "), fondos])
    ]);
    var rejilla = el("div", { clase: "gi-rejilla" });
    var vacio = el("p", { clase: "gi-vacio", texto: "Ningún icono coincide con la búsqueda.", hidden: "" });
    var cargando = el("p", { clase: "gi-cargando", texto: "Cargando iconos…" });
    var pie = el("p", { clase: "gi-pie" });
    var aviso = el("div", { clase: "gi-aviso", role: "status" });
    raiz.innerHTML = "";
    [cab, barra, el("div", { clase: "gi-cuerpo" }, [cargando, rejilla, vacio]), pie, aviso].forEach(function (n) { raiz.appendChild(n); });

    var celdas = [];
    function filtrar() {
      var palabras = normal(buscar.value).split(/\s+/).filter(Boolean);
      var frase = palabras.join("-");
      var conFrase = palabras.length > 1 && celdas.some(function (c) { return c.dataset.buscar.indexOf(frase) !== -1; });
      palabras = palabras.map(sinPlural);
      var n = 0;
      celdas.forEach(function (c) {
        var b = c.dataset.buscar;
        var ok = conFrase ? b.indexOf(frase) !== -1 : palabras.every(function (p) { return b.indexOf(p) !== -1; });
        c.hidden = !ok;
        if (ok) n++;
      });
      vacio.hidden = n !== 0;
      cuenta.textContent = n + " de " + celdas.length;
    }
    var reloj = null;
    function avisar(t, celda) {
      aviso.textContent = t; aviso.classList.add("ver");
      var etiqueta = celda && celda.querySelector(".gi-nombre");
      if (etiqueta) { etiqueta.textContent = t; celda.classList.add("copiado"); }
      clearTimeout(reloj);
      reloj = setTimeout(function () {
        aviso.classList.remove("ver");
        if (etiqueta) { etiqueta.textContent = celda.dataset.nombre; celda.classList.remove("copiado"); }
      }, 1600);
    }
    function copiar(nombre, celda) {
      if (navigator.clipboard) navigator.clipboard.writeText(nombre).then(function () { avisar("Copiado: " + nombre, celda); }, function () { avisar("Nombre: " + nombre, celda); });
      else avisar("Nombre: " + nombre, celda);
    }
    function pintar(lib, datos) {
      raiz.querySelector(".gi-lib-titulo").textContent = lib.titulo;
      subtitulo.textContent = datos.iconos.length + " iconos · " + lib.descripcion + " Pasa el ratón para ver el nombre; haz clic para copiarlo.";
      btnFuente.href = BASE + lib.otf;
      btnFuente.setAttribute("download", lib.otf.split("/").pop());
      btnSvg.href = BASE + lib.zip;
      btnSvg.setAttribute("download", lib.zip.split("/").pop());
      pie.textContent = "Fuente «" + lib.familia + "»: instálala y escribe el nombre del icono en minúsculas (por ejemplo, coche). GALA.ICONS · versión " + VERSION + ".";
      rejilla.innerHTML = "";
      celdas = datos.iconos.map(function (i) {
        var dibujo = el("span", { clase: "gi-dibujo" });
        dibujo.style.setProperty("--m", "url(data:image/svg+xml;base64," + i.m + ")");
        var c = el("div", { clase: "gi-icono", tabindex: "0", role: "button", "aria-label": i.n, "data-nombre": i.n, "data-buscar": i.b },
          [dibujo, el("span", { clase: "gi-nombre", texto: i.n })]);
        c.addEventListener("click", function () { copiar(i.n, c); });
        c.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); copiar(i.n, c); } });
        rejilla.appendChild(c);
        return c;
      });
      cargando.hidden = true;
      filtrar();
    }
    function abrir(lib) {
      actual = lib;
      cargando.hidden = false;
      cargar(lib, function (datos) { if (actual === lib) pintar(lib, datos); });
    }

    buscar.addEventListener("input", filtrar);
    tam.addEventListener("input", function () { raiz.style.setProperty("--tam", tam.value + "px"); valor.textContent = tam.value + " px"; });
    function marcar(lista, elegido) { lista.forEach(function (x) { x.setAttribute("aria-pressed", String(x === elegido)); }); }
    function elegir(op, tinta) {
      raiz.style.setProperty("--fondo", op.dataset.f);
      raiz.style.setProperty("--tinta", tinta.dataset.t);
      marcar(Array.prototype.slice.call(raiz.querySelectorAll(".gi-fondo")), op.querySelector(".gi-fondo"));
      marcar(Array.prototype.slice.call(raiz.querySelectorAll(".gi-tinta")), tinta);
      raiz.querySelectorAll(".gi-op").forEach(function (o) { o.classList.toggle("activo", o === op); });
    }
    raiz.querySelectorAll(".gi-op").forEach(function (op) {
      op.querySelector(".gi-fondo").addEventListener("click", function () { elegir(op, op.querySelector(".gi-tinta")); });
      op.querySelectorAll(".gi-tinta").forEach(function (t) { t.addEventListener("click", function () { elegir(op, t); }); });
    });
    selector.addEventListener("change", function () {
      abrir(LIBRERIAS.filter(function (l) { return l.clave === selector.value; })[0]);
    });
    abrir(actual);
  }

  function iniciar() {
    var raiz = document.getElementById("gala-iconos");
    if (raiz) montar(raiz);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", iniciar);
  else iniciar();
})();
