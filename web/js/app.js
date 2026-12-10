/* TechVibe · interfaz de usuario */
(() => {
"use strict";

/* ------------------------------------------------------------------ */
/* Utilidades                                                          */
/* ------------------------------------------------------------------ */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const money = (n) => "S/ " + Number(n || 0).toLocaleString("es-PE", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const num = (n) => Number(n || 0).toLocaleString("es-PE");
const pct = (n) => Number(n || 0).toFixed(1) + "%";
const hoy = () => new Date().toISOString().slice(0, 10);
const MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"];
const mesCorto = (p) => `${MESES[Number(p.slice(5, 7)) - 1]} ${p.slice(2, 4)}`;
const fechaCorta = (f) => f ? `${f.slice(8, 10)} ${MESES[Number(f.slice(5, 7)) - 1]} ${f.slice(0, 4)}` : "—";
const fechaLarga = (f) => f ? `${f.slice(8, 10)}/${f.slice(5, 7)}/${f.slice(0, 4)}` : "—";

const ICONS = {
  grid: '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><rect x="3.5" y="3.5" width="7" height="7" rx="1.7"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.7"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.7"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.7"/></svg>',
  home: '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="m3 11 9-8 9 8"/><path d="M5 10v10h14V10"/><path d="M9 20v-6h6v6"/></svg>',
  shop: '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9h16l-1.2-4.4A2 2 0 0 0 16.9 3H7.1a2 2 0 0 0-1.9 1.6L4 9Z"/><path d="M5 9v10a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V9"/><path d="M9 13h6"/></svg>',
  box: '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><path d="m12 3 8 4.5v9L12 21l-8-4.5v-9L12 3Z"/><path d="m4 7.5 8 4.5 8-4.5"/><path d="M12 12v9"/></svg>',
  cart: '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M3 4h2l2.2 10.2a2 2 0 0 0 2 1.6h7.7a2 2 0 0 0 2-1.6L20.5 8H6"/><circle cx="10" cy="20" r="1.2"/><circle cx="17" cy="20" r="1.2"/></svg>',
  in: '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M4 19h16"/></svg>',
  doc: '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><path d="M6 3h8l4 4v14H6V3Z"/><path d="M14 3v4h4"/><path d="M9 13h6M9 17h6"/></svg>',
  truck: '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h11v10H3z"/><path d="M14 9h4l3 3v4h-7"/><circle cx="7" cy="18" r="1.6"/><circle cx="17" cy="18" r="1.6"/></svg>',
  tax: '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M5 3h14v18H5z"/><path d="M9 8h6M9 12h6M9 16h3"/></svg>',
  chart: '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M4 20V4"/><path d="M4 20h16"/><path d="M8 16v-4M12 16V8M16 16v-6M20 16v-2"/></svg>',
  shield: '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><path d="M12 3 5 6v6c0 4.2 2.9 7.4 7 9 4.1-1.6 7-4.8 7-9V6l-7-3Z"/><path d="m9 12 2 2 4-4"/></svg>',
  moon: '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5Z"/></svg>',
  "chevron-left": '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m14.5 5-7 7 7 7"/></svg>',
  "chevron-right": '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9.5 5 7 7-7 7"/></svg>',
  sun: '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M19.1 4.9l-1.4 1.4M6.3 17.7l-1.4 1.4"/></svg>',
  plus: '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>',
  down: '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v12"/><path d="m7 11 5 5 5-5"/><path d="M4 20h16"/></svg>',
  up: '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20V8"/><path d="m7 13 5-5 5 5"/><path d="M4 4h16"/></svg>',
  alert: '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M12 3 2.5 20h19L12 3Z"/><path d="M12 9v5M12 17.5v.5"/></svg>',
  file: '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><path d="M6 3h8l4 4v14H6V3Z"/><path d="M14 3v4h4"/></svg>',
  eye: '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6S2 12 2 12Z"/><circle cx="12" cy="12" r="2.6"/></svg>',
};
const icon = (n) => ICONS[n] || "";

const vista = () => $("#view");
/* ------------------------------------------------------------------ */
/* Arranque                                                            */
/* ------------------------------------------------------------------ */
function pintarIconos(root = document) {
  $$("[data-ico]", root).forEach(el => { el.innerHTML = icon(el.dataset.ico); });
}

function tema() {
  const guardado = localStorage.getItem("tv_theme") || "light";
  document.documentElement.dataset.theme = guardado;
  const btn = $("#tema");
  if (btn) btn.innerHTML = icon(guardado === "dark" ? "sun" : "moon");
}
function alternarTema() {
  const actual = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = actual;
  localStorage.setItem("tv_theme", actual);
  tema();
}

const SIDEBAR_KEY = "tv_sidebar";
function aplicarSidebar(colapsado, guardar = true) {
  const shell = document.getElementById("app");
  if (!shell) return;
  shell.classList.toggle("sidebar-collapsed", colapsado);
  const btn = $("#sidebar-toggle");
  if (btn) {
    const texto = colapsado ? "Mostrar panel" : "Ocultar panel";
    btn.setAttribute("aria-expanded", String(!colapsado));
    btn.setAttribute("aria-label", texto);
    btn.title = texto;
    const ico = btn.querySelector(".ico");
    if (ico) ico.innerHTML = icon(colapsado ? "chevron-right" : "chevron-left");
    const label = btn.querySelector(".sidebar-toggle-label");
    if (label) label.textContent = texto;
  }
  $$("#nav a").forEach(a => {
    const label = a.querySelector(".nav-label");
    a.title = colapsado && label ? label.textContent : "";
  });
  if (guardar) localStorage.setItem(SIDEBAR_KEY, colapsado ? "1" : "0");
}
function alternarSidebar() {
  const shell = document.getElementById("app");
  if (shell) aplicarSidebar(!shell.classList.contains("sidebar-collapsed"));
}

function toast(msg, tipo = "") {
  const el = document.createElement("div");
  el.className = `toast ${tipo}`;
  el.textContent = msg;
  $("#toasts").appendChild(el);
  setTimeout(() => el.remove(), 3800);
}

function abrirModal(html, { sm = false } = {}) {
  const back = document.createElement("div");
  back.className = "modal-back";
  back.innerHTML = `<div class="modal ${sm ? "sm" : ""}">${html}</div>`;
  $("#modal-root").appendChild(back);
  const cerrar = () => back.remove();
  back.addEventListener("click", e => { if (e.target === back) cerrar(); });
  back.querySelectorAll("[data-close]").forEach(b => b.onclick = cerrar);
  const esc_ = e => { if (e.key === "Escape") { cerrar(); document.removeEventListener("keydown", esc_); } };
  document.addEventListener("keydown", esc_);
  return { back, cerrar };
}

function modalHead(titulo, sub = "") {
  return `<div class="modal-head"><div><h2>${esc(titulo)}</h2>${sub ? `<p class="muted">${esc(sub)}</p>` : ""}</div><button class="x" data-close>×</button></div>`;
}

let SESION = null;

async function init() {
  pintarIconos();
  tema();
  aplicarSidebar(localStorage.getItem(SIDEBAR_KEY) === "1", false);
  $("#sidebar-toggle").onclick = alternarSidebar;
  $("#tema").onclick = alternarTema;
  $("#login-form").addEventListener("submit", async e => {
    e.preventDefault();
    const form = e.target;
    const f = new FormData(form);
    try {
      SESION = await API.post("/api/login", { usuario: f.get("usuario"), password: f.get("password") });
      form.password.value = "";
      entrar();
    } catch (err) {
      $("#login-error").textContent = err.message;
      form.password.value = "";
      form.password.focus();
    }
  });
  $("#salir").onclick = cerrarSesion;
  document.addEventListener("sesion-expirada", () => {
    mostrarLogin();
    toast("La sesión expiró. Vuelve a ingresar.", "err");
  });
  window.addEventListener("hashchange", enrutar);
  try {
    SESION = await API.get("/api/sesion");
    entrar();
  } catch (e) {
    mostrarLogin();
  }
}

async function cerrarSesion() {
  try { await API.post("/api/logout"); } catch (e) {}
  mostrarLogin();
}

function mostrarLogin() {
  SESION = null;
  $("#app").classList.add("hidden");
  $("#login").classList.remove("hidden");
  $("#login-error").textContent = "";
  const form = $("#login-form");
  form.reset();
  form.usuario.focus();
}

function entrar() {
  if (!SESION) return mostrarLogin();
  $("#login").classList.add("hidden");
  $("#app").classList.remove("hidden");
  $("#sesion-nombre").textContent = `${SESION.nombre} · ${SESION.rol}`;
  $("#status-regimen").textContent = `Local · ${SESION.usuario}`;
  $("#periodo-badge").textContent = new Date().toLocaleDateString("es-PE", { month: "long", year: "numeric" });
  if (!location.hash) location.hash = SESION.rol === "admin" ? "#/dashboard" : "#/catalogo";
  enrutar();
}

const RUTAS = {
  inicio: ["Inicio", "", vistaInicio, ["admin", "user"]],
  dashboard: ["Panel general", "Resumen operativo y tributario del período", vistaDashboard, ["admin"]],
  catalogo: ["Catálogo", "Productos disponibles con precio y stock", vistaCatalogo, ["admin", "user"]],
  productos: ["Productos", "Consulta del catálogo y del inventario", vistaProductos, ["admin"]],
  ventas: ["Ventas", "Comprobantes emitidos, utilidad y canales de venta", vistaVentas, ["admin"]],
  compras: ["Compras", "Adquisiciones, IGV y sustento documental", vistaCompras, ["admin"]],
  comprobantes: ["Comprobantes", "Archivo digital de boletas, facturas, XML y capturas", vistaComprobantes, ["admin"]],
  envios: ["Envíos", "Cotizador Juliaca → Perú y registro de guías", vistaEnvios, ["admin"]],
  tributario: ["Tributario", "Régimen tributario, cuota, límites y calendario", vistaTributario, ["admin"]],
  reportes: ["Reportes", "Análisis de ventas, márgenes y obligaciones", vistaReportes, ["admin"]],
  auditoria: ["Auditoría", "Trazabilidad de las operaciones del sistema", vistaAuditoria, ["admin"]],
};

function enrutar() {
  if (!SESION) return;
  const ruta = (location.hash || "#/inicio").replace(/^#\//, "").split("?")[0] || "inicio";
  const def = RUTAS[ruta] || RUTAS.inicio;
  const roles = def[3] || ["admin"];
  if (!roles.includes(SESION.rol)) {
    location.hash = "#/catalogo";
    return;
  }
  $("#page-title").textContent = def[0];
  $("#page-sub").textContent = def[1];
  $$("#nav a").forEach(a => {
    const r = RUTAS[a.dataset.route];
    a.classList.toggle("hidden", !(r && r[3] && r[3].includes(SESION.rol)));
    a.classList.toggle("active", a.dataset.route === ruta);
  });
  const shell = document.getElementById("app");
  if (shell) shell.classList.toggle("landing", ruta === "inicio");
  vista().innerHTML = `<div class="card"><p class="muted">Cargando…</p></div>`;
  Promise.resolve(def[2]()).catch(err => {
    vista().innerHTML = `<div class="card"><p class="error">${esc(err.message)}</p></div>`;
  });
}

/* ------------------------------------------------------------------ */
/* Componentes                                                         */
/* ------------------------------------------------------------------ */
function paginador(data) {
  return `<div class="pager"><span>${num(data.total)} registro(s) · página ${data.page} de ${data.paginas}</span>
    <div class="controls">
      <button class="btn sm" data-pg="prev" ${data.page <= 1 ? "disabled" : ""}>Anterior</button>
      <button class="btn sm" data-pg="next" ${data.page >= data.paginas ? "disabled" : ""}>Siguiente</button>
    </div></div>`;
}
function conectarPaginador(cont, estado, cargar) {
  cont.querySelectorAll("[data-pg]").forEach(b => b.onclick = () => {
    estado.page += b.dataset.pg === "next" ? 1 : -1;
    cargar();
  });
}
function badge(estado) {
  const map = {
    PAGADO: "green", REGISTRADO: "cyan", CONFIRMADA: "green", ANULADA: "red", ANULADO: "red",
    PENDIENTE: "amber", VENCIDO: "red", PROGRAMADO: "neutral", EN_RUTA: "violet",
    ENTREGADO: "green", OBSERVADO: "amber", PAGADA: "green", ACTIVO: "green", INACTIVO: "neutral",
  };
  return `<span class="badge ${map[estado] || "neutral"}">${esc(estado)}</span>`;
}
function empty(msg) { return `<div class="empty">${esc(msg)}</div>`; }

/* ------------------------------------------------------------------ */
/* Dashboard                                                           */
/* ------------------------------------------------------------------ */
async function vistaDashboard() {
  const d = await API.get("/api/dashboard");
  const k = d.kpis;
  const st = $("#status-regimen"); if (st) st.textContent = `Local · ${d.tributario.regimen}`;
  const variacion = k.ventas_anterior ? ((k.ventas - k.ventas_anterior) / k.ventas_anterior) * 100 : 0;
  const labels = d.serie.map(s => mesCorto(s.periodo));
  const spark = Charts.spark(d.serie.map(s => s.ventas), "#8fbcd4");
  const esNrus = k.regimen === "NRUS";
  const catColor = !esNrus ? "violet" : k.categoria === 1 ? "green" : k.categoria === 2 ? "amber" : "red";
  const prox = d.tributario.fecha_vencimiento;

  vista().innerHTML = `
  <div class="grid g4">
    <div class="card kpi">
      <div class="label">Ventas del mes</div>
      <div class="value">${money(k.ventas)}</div>
      <div class="foot ${variacion >= 0 ? "delta-up" : "delta-down"}">${variacion >= 0 ? "▲" : "▼"} ${pct(Math.abs(variacion))} vs. mes anterior</div>
      <div class="spark">${spark}</div>
    </div>
    <div class="card kpi">
      <div class="label">Utilidad bruta</div>
      <div class="value">${money(k.utilidad)}</div>
      <div class="foot">Margen ${pct(k.margen)} · ${num(k.operaciones)} comprobantes</div>
    </div>
    <div class="card kpi">
      <div class="label">Compras del mes</div>
      <div class="value">${money(k.compras)}</div>
      <div class="foot">${num(k.productos)} productos activos · ${num(k.stock_bajo)} con stock bajo</div>
    </div>
    <div class="card kpi">
      <div class="label">${esNrus ? "Cuota NRUS" : "Tributo del mes"}</div>
      <div class="value">${money(k.cuota)}</div>
      <div class="foot"><span class="badge ${catColor}">${esNrus ? "Categoría " + (k.categoria || "—") : k.regimen}</span> vence ${fechaCorta(prox)}</div>
    </div>
  </div>

  <div class="grid g23" style="margin-top:16px">
    <div class="card">
      <div class="card-title"><h3>Ventas y compras · últimos 6 meses</h3><span class="hint">importes con IGV</span></div>
      ${Charts.bars(labels, [
        { name: "Ventas", color: "#8fbcd4", values: d.serie.map(s => s.ventas) },
        { name: "Compras", color: "#b9c3dd", values: d.serie.map(s => s.compras) },
      ], { height: 250 })}
    </div>
    <div class="card">
      <div class="card-title"><h3>Canales de venta</h3><span class="hint">${mesCorto(d.periodo)}</span></div>
      ${Charts.donut(d.canales.map((c, i) => ({ label: c.canal, value: c.total, color: Charts.PALETTE[i % 8] })))}
    </div>
  </div>

  <div class="grid g23" style="margin-top:16px">
    <div class="card">
      <div class="card-title"><h3>Top categorías</h3><span class="hint">ventas del mes</span></div>
      ${Charts.hbars(d.top_categorias.map(c => ({ label: c.categoria, value: c.total })))}
    </div>
    <div class="stack">
      <div class="card">
        <div class="card-title"><h3>Alertas</h3><span class="hint">${d.alertas.length || "todo en orden"}</span></div>
        ${d.alertas.length ? d.alertas.map(a => `<div class="alert ${a.tipo}" style="margin-bottom:8px"><span class="ico">${icon("alert")}</span><span>${esc(a.texto)}</span></div>`).join("") : `<p class="muted small">Sin alertas: límites y stock bajo control.</p>`}
      </div>
      <div class="card">
        <div class="card-title"><h3>Control tributario</h3><span class="badge ${catColor}">${esNrus ? escaparCategoria(k.categoria) : d.tributario.regimen}</span></div>
        ${d.tributario.limite_mensual ? `
        <p class="small muted" style="margin:0 0 8px">Consumo del límite mensual (${money(d.tributario.limite_mensual)})</p>
        <div class="progress ${k.consumo >= 90 ? "danger" : k.consumo >= 70 ? "warn" : ""}"><i style="width:${Math.min(100, k.consumo)}%"></i></div>
        <div class="row between small" style="margin:6px 0 12px"><span>${pct(k.consumo)}</span><span>${money(d.tributario.mayor)} / ${money(d.tributario.limite_mensual)}</span></div>` : ""}
        ${d.tributario.limite_anual ? `
        <p class="small muted" style="margin:0 0 8px">Consumo del límite anual (${money(d.tributario.limite_anual)})</p>
        <div class="progress ${d.tributario.consumo_anual >= 90 ? "danger" : d.tributario.consumo_anual >= 70 ? "warn" : ""}"><i style="width:${Math.min(100, d.tributario.consumo_anual)}%"></i></div>
        <div class="row between small" style="margin-top:6px"><span>${pct(d.tributario.consumo_anual)}</span><span>${money(esNrus ? Math.max(d.tributario.anual_ventas, d.tributario.anual_compras) : d.tributario.anual_base_ventas)} / ${money(d.tributario.limite_anual)}</span></div>`
        : `<p class="small muted" style="margin:0">Sin límite de ingresos en este régimen.</p>`}
        <p class="small muted" style="margin:12px 0 0">${esc(d.tributario.regla)}</p>
      </div>
    </div>
  </div>

  <div class="grid g23" style="margin-top:16px">
    <div class="card">
      <div class="card-title"><h3>Últimos comprobantes</h3><a href="#/comprobantes" class="hint">ver todos →</a></div>
      <div class="table-wrap" style="border:0">
        <table><thead><tr><th>Comprobante</th><th>Fecha</th><th>Contraparte</th><th class="right">Total</th><th>Estado</th></tr></thead><tbody>
        ${d.ultimos_comprobantes.map(c => `<tr>
          <td><b>${esc(c.tipo)}</b> <span class="muted small">${esc(c.serie || "")}-${esc(c.numero || "")}</span></td>
          <td>${fechaLarga(c.fecha_emision)}</td>
          <td>${esc(c.contraparte_nombre || "—")}</td>
          <td class="right">${money(c.total)}</td><td>${badge(c.estado)}</td></tr>`).join("") || `<tr><td colspan="5">${empty("Sin comprobantes")}</td></tr>`}
        </tbody></table>
      </div>
    </div>
    <div class="card">
      <div class="card-title"><h3>Actividad reciente</h3><span class="hint">auditoría</span></div>
      <div class="timeline">
        ${d.actividad.map(a => `<div class="tl-item"><i></i><div><p><b>${esc(a.accion)}</b> ${esc(a.entidad || "")} ${a.detalle ? "· " + esc(a.detalle) : ""}</p><span>${esc(a.usuario || "sistema")} · ${esc(a.creado_en)}</span></div></div>`).join("") || `<p class="muted small">Sin actividad registrada.</p>`}
      </div>
    </div>
  </div>`;
  pintarIconos(vista());
}
function escaparCategoria(c) { return c === 1 ? "Categoría 1 · S/ 20" : c === 2 ? "Categoría 2 · S/ 50" : "Fuera de NRUS"; }

/* ------------------------------------------------------------------ */
/* Catálogo                                                            */
/* ------------------------------------------------------------------ */
async function vistaCatalogo() {
  const esAdmin = SESION?.rol === "admin";
  const estado = { q: "", categoria: "", marca: "", orden: "disponibles", page: 1 };
  const [cats, marcas] = await Promise.all([API.get("/api/categorias"), API.get("/api/marcas")]);

  vista().innerHTML = `
  <div class="section-head"><div><h2>Catálogo de productos</h2><p>${esAdmin ? "Precio unitario, precio por mayor y margen calculado." : "Precio unitario, presentación y disponibilidad."}</p></div>
    <div class="row">${esAdmin ? `<button class="btn sm" id="cat-export">${icon("down")} Exportar CSV</button>` : ""}</div></div>
  <div class="filters wide">
    <input id="cat-q" placeholder="Buscar producto, marca o código…">
    <select id="cat-cat"><option value="">Todas las categorías</option>${cats.map(c => `<option>${esc(c.nombre)}</option>`).join("")}</select>
    <select id="cat-mar"><option value="">Todas las marcas</option>${marcas.map(m => `<option>${esc(m.marca)}</option>`).join("")}</select>
    <select id="cat-orden">
      <option value="disponibles">Orden: disponibles</option>
      <option value="nombre">Orden: nombre</option>
      <option value="precio_asc">Precio: menor</option>
      <option value="precio_desc">Precio: mayor</option>
      ${esAdmin ? `<option value="margen">Mayor margen</option>` : ""}
      <option value="recientes">Más recientes</option>
    </select>
  </div>
  <div id="cat-grid" class="cards-grid"></div>
  <div id="cat-pager"></div>`;

  async function cargar() {
    const q = new URLSearchParams({ q: estado.q, categoria: estado.categoria, marca: estado.marca, orden: estado.orden, page: estado.page, per: 24 });
    const data = await API.get("/api/catalogo?" + q);
    $("#cat-grid").innerHTML = data.items.map(p => `
      <article class="pcard" data-id="${p.id}">
        <div class="thumb">${p.miniatura ? `<img loading="lazy" src="${esc(p.miniatura)}" alt="">` : `<span class="muted small">sin imagen</span>`}</div>
        <div class="body">
          <span class="muted small">${esc(p.marca || "Sin marca")}</span>
          <span class="name">${esc(p.nombre)}</span>
          <div class="meta"><span class="price">${money(p.precio_unidad)}</span>${p.precio_mayor ? `<span class="old">${money(p.precio_mayor)}</span>` : ""}</div>
          <div class="row between small"><span class="badge ${p.stock <= 0 ? "neutral" : p.stock <= (p.stock_minimo ?? 3) ? "amber" : "green"}">${p.stock > 0 ? "stock " + p.stock : "a pedido"}</span>${esAdmin ? `<span class="muted">margen ${money(p.margen)}</span>` : ""}</div>
        </div>
      </article>`).join("") || empty("No se encontraron productos.");
    $("#cat-pager").innerHTML = paginador(data);
    conectarPaginador($("#cat-pager"), estado, cargar);
    $$("#cat-grid .pcard").forEach(c => c.onclick = () => detalleProducto(c.dataset.id));
  }

  $("#cat-q").oninput = debounce(e => { estado.q = e.target.value; estado.page = 1; cargar(); }, 260);
  $("#cat-cat").onchange = e => { estado.categoria = e.target.value; estado.page = 1; cargar(); };
  $("#cat-mar").onchange = e => { estado.marca = e.target.value; estado.page = 1; cargar(); };
  $("#cat-orden").onchange = e => { estado.orden = e.target.value; estado.page = 1; cargar(); };
  if ($("#cat-export")) $("#cat-export").onclick = () => { location.href = "/api/reportes/export?tabla=productos"; };
  cargar();
}

async function detalleProducto(id) {
  const p = await API.get(`/api/productos/${id}`);
  if (!p) return;
  const { cerrar } = abrirModal(`
    ${modalHead(p.nombre, `${p.marca || "Sin marca"} · ${p.categoria || "Sin categoría"}`)}
    <div class="modal-body">
      <div class="grid g2">
        <div class="card" style="display:grid;place-items:center;min-height:260px">${p.imagen ? `<img src="${esc(p.imagen)}" style="max-width:100%;max-height:320px;object-fit:contain">` : `<span class="muted">Sin imagen</span>`}</div>
        <div class="stack">
          <div><span class="muted small">Precio unitario</span><div style="font-size:30px;font-weight:700">${money(p.precio_unidad)}</div></div>
          <div class="grid g2"><div><span class="muted small">Por mayor</span><div>${p.precio_mayor ? money(p.precio_mayor) : "—"}</div></div>${p.margen != null ? `<div><span class="muted small">Margen</span><div class="delta-up">${money(p.margen)}</div></div>` : ""}</div>
          <div><span class="muted small">Stock</span><div>${p.stock} unidades</div></div>
          <div><span class="muted small">Código</span><div class="mono small">${esc(p.codigo)}</div></div>
          ${SESION?.rol === "admin"
            ? `<button class="btn primary" id="p-vender">Registrar venta</button>`
            : `<p class="muted small">Para coordinar tu pedido, contacta al equipo de TechVibe.</p>`}
        </div>
      </div>
    </div>`, {});
  if ($("#p-vender")) $("#p-vender").onclick = () => { cerrar(); abrirModalVenta(id, vistaCatalogo); };
}

/* ------------------------------------------------------------------ */
/* Productos                                                           */
/* ------------------------------------------------------------------ */
async function vistaProductos() {
  const esAdmin = SESION?.rol === "admin";
  const estado = { q: "", categoria: "", marca: "", stock: "", page: 1 };
  const [cats, marcas] = await Promise.all([API.get("/api/categorias"), API.get("/api/marcas")]);
  vista().innerHTML = `
  <div class="section-head"><div><h2>Inventario</h2><p>Edita precios, costos y stock de los productos que gestionas.</p></div>
    <div class="row">${esAdmin ? `<button class="btn sm" id="prod-export">${icon("down")} CSV</button><button class="btn primary" id="prod-new">${icon("plus")} Nuevo producto</button>` : ""}</div></div>
  <div class="filters">
    <input id="prod-q" placeholder="Buscar producto…">
    <select id="prod-cat"><option value="">Todas las categorías</option>${cats.map(c => `<option>${esc(c.nombre)}</option>`).join("")}</select>
    <select id="prod-mar"><option value="">Todas las marcas</option>${marcas.map(m => `<option>${esc(m.marca)}</option>`).join("")}</select>
    <select id="prod-stock"><option value="">Todo el stock</option><option value="bajo">Stock bajo</option><option value="agotado">Agotado</option></select>
  </div>
  <div id="prod-tabla"></div>`;

  async function cargar() {
    const q = new URLSearchParams(estado);
    const data = await API.get("/api/productos?" + q);
    $("#prod-tabla").innerHTML = `<div class="table-wrap"><table>
      <thead><tr><th>Código</th><th>Producto</th><th>Marca</th><th>Categoría</th><th class="right">Precio</th><th class="right">Costo</th><th class="right">Margen</th><th class="right">Stock</th><th>Estado</th>${esAdmin ? "<th></th>" : ""}</tr></thead>
      <tbody>${data.items.map(p => `<tr>
        <td class="mono small muted">${esc(p.codigo)}</td>
        <td><b>${esc(p.nombre)}</b></td>
        <td>${esc(p.marca || "—")}</td>
        <td class="muted small">${esc(p.categoria || "—")}</td>
        <td class="right">${money(p.precio_unidad)}</td>
        <td class="right muted">${money(p.costo)}</td>
        <td class="right delta-up">${money((p.precio_unidad || 0) - (p.costo || 0))}</td>
        <td class="right"><span class="badge ${p.stock > p.stock_minimo ? "green" : p.stock > 0 ? "amber" : "red"}">${p.stock}</span></td>
        <td>${p.activo ? badge("ACTIVO") : badge("INACTIVO")}</td>
        ${esAdmin ? `<td><div class="actions"><button class="btn sm" data-edit="${p.id}">Editar</button></div></td>` : ""}
      </tr>`).join("") || `<tr><td colspan="${esAdmin ? 10 : 9}">${empty("Sin productos")}</td></tr>`}</tbody></table></div>
      ${paginador(data)}`;
    conectarPaginador($("#prod-tabla"), estado, cargar);
    $$("#prod-tabla [data-edit]").forEach(b => b.onclick = () => modalProducto(data.items.find(x => String(x.id) === b.dataset.edit), cargar));
  }

  $("#prod-q").oninput = debounce(e => { estado.q = e.target.value; estado.page = 1; cargar(); }, 260);
  ["cat", "mar", "stock"].forEach(k => $(`#prod-${k}`).onchange = e => { estado[k === "cat" ? "categoria" : k === "mar" ? "marca" : "stock"] = e.target.value; estado.page = 1; cargar(); });
  if ($("#prod-new")) $("#prod-new").onclick = () => modalProducto(null, cargar);
  if ($("#prod-export")) $("#prod-export").onclick = () => { location.href = "/api/reportes/export?tabla=productos"; };
  cargar();
}

function modalProducto(p, recargar) {
  const { cerrar } = abrirModal(`
    ${modalHead(p ? "Editar producto" : "Nuevo producto")}
    <form id="f-prod" class="modal-body">
      <div class="form-grid">
        <label class="field full">Nombre<input name="nombre" required value="${esc(p?.nombre || "")}"></label>
        <label class="field">Código<input name="codigo" required value="${esc(p?.codigo || "TV-" + Date.now().toString().slice(-6))}"></label>
        <label class="field">Marca<input name="marca" value="${esc(p?.marca || "")}"></label>
        <label class="field">Categoría<input name="categoria" list="cats" value="${esc(p?.categoria || "")}"><datalist id="cats">${""}</datalist></label>
        <label class="field">Etiqueta<input name="etiqueta" value="${esc(p?.etiqueta || "")}"></label>
        <label class="field">Precio unitario<input name="precio_unidad" type="number" step="0.01" min="0" value="${p?.precio_unidad ?? ""}" required></label>
        <label class="field">Precio por mayor<input name="precio_mayor" type="number" step="0.01" min="0" value="${p?.precio_mayor ?? ""}"></label>
        <label class="field">Costo<input name="costo" type="number" step="0.01" min="0" value="${p?.costo ?? ""}"></label>
        <label class="field">Stock<input name="stock" type="number" min="0" value="${p?.stock ?? 0}"></label>
        <label class="field">Stock mínimo<input name="stock_minimo" type="number" min="0" value="${p?.stock_minimo ?? 3}"></label>
        <label class="field">Estado<select name="activo"><option value="1" ${p?.activo !== 0 ? "selected" : ""}>Activo</option><option value="0" ${p?.activo === 0 ? "selected" : ""}>Inactivo</option></select></label>
      </div>
      <div class="modal-foot" style="padding:16px 0 0;border:0;background:transparent"><button type="button" class="btn" data-close>Cancelar</button><button class="btn primary">${p ? "Guardar" : "Crear"}</button></div>
    </form>`, {});
  $("#f-prod").onsubmit = async e => {
    e.preventDefault();
    const f = new FormData(e.target);
    const datos = Object.fromEntries(f);
    ["precio_unidad", "precio_mayor", "costo"].forEach(k => { if (datos[k] === "") datos[k] = null; else datos[k] = Number(datos[k]); });
    datos.stock = Number(datos.stock || 0);
    datos.stock_minimo = Number(datos.stock_minimo || 0);
    datos.activo = Number(datos.activo);
    try {
      if (p) await API.put(`/api/productos/${p.id}`, datos);
      else await API.post("/api/productos", datos);
      toast(p ? "Producto actualizado" : "Producto creado", "ok");
      cerrar(); recargar();
    } catch (err) { toast(err.message, "err"); }
  };
}

/* ------------------------------------------------------------------ */
/* Ventas                                                              */
/* ------------------------------------------------------------------ */
async function vistaVentas() {
  const esAdmin = SESION?.rol === "admin";
  const estado = { q: "", periodo: "", page: 1 };
  vista().innerHTML = `
  <div class="section-head"><div><h2>Ventas y comprobantes</h2><p>Boletas o facturas según tu régimen tributario.</p></div>
    <div class="row">${esAdmin ? `<button class="btn sm" id="ven-export">${icon("down")} CSV</button>` : ""}<button class="btn primary" id="ven-new">${icon("plus")} Nueva venta</button></div></div>
  <div class="mini-kpis" id="ven-kpis"></div>
  <div class="filters"><input id="ven-q" placeholder="Buscar cliente, boleta o canal…"><input id="ven-per" type="month"><div></div><div></div></div>
  <div id="ven-tabla"></div>`;

  async function cargar() {
    const data = await API.get("/api/ventas?" + new URLSearchParams(estado));
    const total = data.items.reduce((a, v) => a + (v.estado === "CONFIRMADA" ? v.total : 0), 0);
    const util = data.items.reduce((a, v) => a + (v.estado === "CONFIRMADA" ? v.utilidad : 0), 0);
    $("#ven-kpis").innerHTML = `
      <div class="mini-kpi"><span>Total listado</span><b>${money(total)}</b></div>
      <div class="mini-kpi"><span>Comprobantes</span><b>${num(data.total)}</b></div>
      <div class="mini-kpi"><span>Ticket promedio</span><b>${money(data.total ? total / Math.max(1, data.items.filter(v => v.estado === "CONFIRMADA").length) : 0)}</b></div>
      <div class="mini-kpi"><span>Utilidad</span><b class="delta-up">${money(util)}</b></div>`;
    $("#ven-tabla").innerHTML = `<div class="table-wrap"><table>
      <thead><tr><th>Fecha</th><th>Comprobante</th><th>Cliente</th><th>Canal</th><th class="right">Total</th><th class="right">Utilidad</th><th>Pago</th><th>Estado</th><th></th></tr></thead>
      <tbody>${data.items.map(v => `<tr>
        <td>${fechaLarga(v.fecha)}</td>
        <td><b>${esc(v.tipo || "BOLETA")}</b> <span class="muted small">${esc(v.serie || "")}-${esc(v.numero || "")}</span></td>
        <td>${esc(v.cliente || "Cliente varios")}</td>
        <td>${esc(v.canal || "—")}</td>
        <td class="right">${money(v.total)}</td>
        <td class="right delta-up">${money(v.utilidad)}</td>
        <td>${v.comprobante_id ? `<button class="attach-cell" data-pay="${v.comprobante_id}" title="Ver comprobante y captura de pago">
          ${v.miniatura_id ? `<img class="thumb-mini" src="/api/adjuntos/${v.miniatura_id}" alt="">` : icon("plus")}
          <span>${v.adjuntos || "Adjuntar"}</span></button>` : "—"}</td>
        <td>${badge(v.estado)}</td>
        <td><div class="actions"><button class="btn sm" data-ver="${v.id}">${icon("eye")} Ver</button></div></td>
      </tr>`).join("") || `<tr><td colspan="9">${empty("Sin ventas registradas")}</td></tr>`}</tbody></table></div>${paginador(data)}`;
    conectarPaginador($("#ven-tabla"), estado, cargar);
    $$("#ven-tabla [data-ver]").forEach(b => b.onclick = () => verVenta(b.dataset.ver, cargar));
    $$("#ven-tabla [data-pay]").forEach(b => b.onclick = () => verComprobante(b.dataset.pay, cargar));
  }

  $("#ven-q").oninput = debounce(e => { estado.q = e.target.value; estado.page = 1; cargar(); }, 260);
  $("#ven-per").onchange = e => { estado.periodo = e.target.value; estado.page = 1; cargar(); };
  $("#ven-new").onclick = () => abrirModalVenta(null, cargar);
  if ($("#ven-export")) $("#ven-export").onclick = () => { location.href = "/api/reportes/export?tabla=ventas"; };
  cargar();
}

async function verVenta(id, recargar) {
  const v = await API.get(`/api/ventas/${id}`);
  const { cerrar } = abrirModal(`
    ${modalHead(`Boleta ${v.serie}-${v.numero}`, `${fechaLarga(v.fecha)} · ${v.cliente || "Cliente varios"} · ${v.canal}`)}
    <div class="modal-body">
      <div class="grid g3" style="margin-bottom:14px">
        <div class="mini-kpi"><span>Total</span><b>${money(v.total)}</b></div>
        <div class="mini-kpi"><span>IGV (18%)</span><b>${money(v.igv)}</b></div>
        <div class="mini-kpi"><span>Utilidad</span><b class="delta-up">${money(v.utilidad)}</b></div>
      </div>
      <div class="table-wrap"><table><thead><tr><th>Producto</th><th class="right">Cant.</th><th class="right">P. unit.</th><th class="right">Subtotal</th></tr></thead>
      <tbody>${v.items.map(i => `<tr><td>${esc(i.descripcion)}</td><td class="right">${i.cantidad}</td><td class="right">${money(i.precio_unitario)}</td><td class="right">${money(i.subtotal)}</td></tr>`).join("")}</tbody></table></div>
      <div class="row between" style="margin-top:12px"><span class="muted small">Base imponible ${money(v.subtotal)} · Pago ${esc(v.forma_pago || "—")}</span></div>
      <div class="row between" style="margin-top:14px"><b class="small">Comprobante y pago</b>${v.comprobante_id ? `<button class="btn sm" id="ver-pago">${icon("eye")} Abrir visor</button>` : ""}</div>
      ${v.adjuntos && v.adjuntos.length
        ? `<div class="attach-strip">${v.adjuntos.map(a => a.mime && a.mime.startsWith("image/") ? `<img class="thumb-mini-lg" src="/api/adjuntos/${a.id}" alt="${esc(a.nombre_original)}">` : `<span class="badge neutral">${a.mime && a.mime.includes("pdf") ? "PDF" : "XML"}</span>`).join("")}</div>`
        : `<p class="small muted" style="margin:8px 0 0">Sin captura de pago adjunta. Ábrela desde el visor para subirla.</p>`}
    </div>
    <div class="modal-foot"><button class="btn" data-close>Cerrar</button>${v.estado === "CONFIRMADA" && SESION?.rol === "admin" ? `<button class="btn danger" id="anular">Anular venta</button>` : ""}</div>`, {});
  const verPago = $("#ver-pago");
  if (verPago && v.comprobante_id) verPago.onclick = () => { cerrar(); verComprobante(v.comprobante_id, recargar); };
  const anular = $("#anular");
  if (anular) anular.onclick = async () => {
    if (!confirm("¿Anular la venta y devolver el stock?")) return;
    try { await API.post(`/api/ventas/${id}/anular`); toast("Venta anulada", "ok"); cerrar(); recargar(); }
    catch (e) { toast(e.message, "err"); }
  };
}

async function abrirModalVenta(productoId = null, recargar = null) {
  const clientes = await API.get("/api/clientes");
  let permiteFactura = false;
  if (SESION?.rol === "admin") {
    try {
      const tri = await API.get("/api/tributario");
      permiteFactura = tri.regimen !== "NRUS";
    } catch (e) {}
  }
  const items = [];
  let resultados = [];
  if (productoId) {
    const p = await API.get(`/api/productos/${productoId}`);
    if (p) items.push({ id: p.id, nombre: p.nombre, precio: Number(p.precio_unidad), cantidad: 1, stock: p.stock });
  }
  const { cerrar } = abrirModal(`
    ${modalHead("Nueva venta", permiteFactura ? "Boleta o factura según tu régimen tributario" : "Se emitirá una boleta de venta (NRUS)")}
    <form id="f-venta" class="modal-body">
      <div class="form-grid">
        <label class="field">Fecha<input type="date" name="fecha" value="${hoy()}" required></label>
        <label class="field">Canal<select name="canal"><option>TikTok</option><option>Facebook Marketplace</option><option>WhatsApp</option><option selected>Tienda física</option></select></label>
        <label class="field">Cliente<select name="cliente_id"><option value="">Cliente varios</option>${clientes.map(c => `<option value="${c.id}">${esc(c.nombre)}</option>`).join("")}</select></label>
        <label class="field">Forma de pago<select name="forma_pago"><option>Yape</option><option>Efectivo</option><option>Transferencia</option><option>Plin</option></select></label>
        ${permiteFactura ? `<label class="field">Comprobante<select name="tipo_comprobante"><option value="BOLETA">Boleta</option><option value="FACTURA">Factura</option></select></label>` : ""}
        <label class="field full">Producto<input id="v-buscar" list="v-prods" placeholder="Escribe para buscar y elige un producto…" autocomplete="off"><datalist id="v-prods"></datalist></label>
      </div>
      <div class="items-editor" id="v-items" style="margin-top:14px"></div>
      <div class="total-line"><span>Total</span><b id="v-total">S/ 0.00</b></div>
      <div class="modal-foot" style="padding:16px 0 0;border:0;background:transparent"><button type="button" class="btn" data-close>Cancelar</button><button class="btn primary">Registrar venta</button></div>
    </form>`, {});

  const pintar = () => {
    $("#v-items").innerHTML = items.map((it, i) => `<div class="item-line">
      <span class="small">${esc(it.nombre)}</span>
      <input type="number" min="1" max="${it.stock}" value="${it.cantidad}" data-cant="${i}">
      <input type="number" min="0" step="0.01" value="${it.precio}" data-precio="${i}">
      <span class="sub">${money(it.precio * it.cantidad)}</span>
      <button type="button" class="rm" data-rm="${i}">×</button></div>`).join("") || `<p class="muted small">Agrega al menos un producto.</p>`;
    $("#v-total").textContent = money(items.reduce((a, it) => a + it.precio * it.cantidad, 0));
    $$("#v-items [data-cant]").forEach(inp => inp.onchange = () => { items[inp.dataset.cant].cantidad = Math.max(1, Number(inp.value)); pintar(); });
    $$("#v-items [data-precio]").forEach(inp => inp.onchange = () => { items[inp.dataset.precio].precio = Math.max(0, Number(inp.value)); pintar(); });
    $$("#v-items [data-rm]").forEach(b => b.onclick = () => { items.splice(Number(b.dataset.rm), 1); pintar(); });
  };
  pintar();

  const listar = async (q = "") => {
    const data = await API.get(`/api/catalogo?per=20&page=1&q=${encodeURIComponent(q)}`);
    resultados = data.items.filter(p => p.stock > 0);
    $("#v-prods").innerHTML = resultados.map(p => `<option value="${esc(p.nombre)}">${money(p.precio_unidad)} · stock ${p.stock}</option>`).join("");
  };
  const buscar = debounce(listar, 220);
  $("#v-buscar").oninput = e => buscar(e.target.value);
  $("#v-buscar").onfocus = () => { if (!resultados.length) listar(""); };
  $("#v-buscar").onchange = e => {
    const p = resultados.find(x => x.nombre === e.target.value);
    if (!p) return;
    if (!items.some(x => x.id === p.id)) items.push({ id: p.id, nombre: p.nombre, precio: Number(p.precio_unidad), cantidad: 1, stock: p.stock });
    e.target.value = ""; resultados = []; pintar();
  };
  $("#f-venta").onsubmit = async e => {
    e.preventDefault();
    if (!items.length) return toast("Agrega al menos un producto", "err");
    const f = new FormData(e.target);
    const body = {
      fecha: f.get("fecha"), canal: f.get("canal"), forma_pago: f.get("forma_pago"),
      tipo_comprobante: f.get("tipo_comprobante") || "BOLETA",
      cliente_id: f.get("cliente_id") ? Number(f.get("cliente_id")) : null,
      items: items.map(it => ({ producto_id: it.id, cantidad: it.cantidad, precio_unitario: it.precio })),
    };
    try {
      const r = await API.post("/api/ventas", body);
      toast(`Boleta ${r.serie}-${r.numero} · ${money(r.total)}`, "ok");
      cerrar(); if (recargar) recargar();
    } catch (err) { toast(err.message, "err"); }
  };
}

/* ------------------------------------------------------------------ */
/* Compras                                                             */
/* ------------------------------------------------------------------ */
async function vistaCompras() {
  const estado = { periodo: "", page: 1 };
  vista().innerHTML = `
  <div class="section-head"><div><h2>Compras y adquisiciones</h2><p>Cada compra impacta el límite NRUS y el stock.</p></div>
    <div class="row"><button class="btn sm" id="com-export">${icon("down")} CSV</button><button class="btn primary" id="com-new">${icon("plus")} Registrar compra</button></div></div>
  <div class="filters"><input type="month" id="com-per"><div></div><div></div><div></div></div>
  <div id="com-tabla"></div>`;

  async function cargar() {
    const data = await API.get("/api/compras?" + new URLSearchParams(estado));
    $("#com-tabla").innerHTML = `<div class="table-wrap"><table>
      <thead><tr><th>Fecha</th><th>Proveedor</th><th>Comprobante</th><th class="right">Base</th><th class="right">IGV</th><th class="right">Total</th><th>Adjuntos</th><th>Estado</th></tr></thead>
      <tbody>${data.items.map(c => `<tr>
        <td>${fechaLarga(c.fecha)}</td><td><b>${esc(c.proveedor)}</b></td>
        <td>${esc(c.tipo || "")} <span class="muted small">${esc(c.serie || "")}-${esc(c.numero || "")}</span></td>
        <td class="right muted">${money(c.subtotal)}</td><td class="right muted">${money(c.igv)}</td><td class="right">${money(c.total)}</td>
        <td>${c.comprobante_id ? `<button class="attach-cell" data-adj="${c.comprobante_id}" title="Ver comprobante y pago">
          ${c.miniatura_id ? `<img class="thumb-mini" src="/api/adjuntos/${c.miniatura_id}" alt="">` : icon("plus")}
          <span>${c.adjuntos || "Adjuntar"}</span></button>` : "—"}</td>
        <td>${badge(c.estado)}</td></tr>`).join("") || `<tr><td colspan="8">${empty("Sin compras registradas")}</td></tr>`}</tbody></table></div>${paginador(data)}`;
    conectarPaginador($("#com-tabla"), estado, cargar);
    $$("#com-tabla [data-adj]").forEach(b => b.onclick = () => verComprobante(b.dataset.adj, cargar));
  }
  $("#com-per").onchange = e => { estado.periodo = e.target.value; estado.page = 1; cargar(); };
  $("#com-export").onclick = () => { location.href = "/api/reportes/export?tabla=compras"; };
  $("#com-new").onclick = () => modalCompra(cargar);
  cargar();
}

function modalCompra(recargar) {
  const { cerrar } = abrirModal(`
    ${modalHead("Registrar compra", "Los comprobantes recibidos pueden ser facturas o boletas")}
    <form id="f-compra" class="modal-body">
      <div class="form-grid">
        <label class="field full">Proveedor<input name="proveedor" required placeholder="Razón social del proveedor"></label>
        <label class="field">Tipo<select name="tipo"><option>FACTURA</option><option>BOLETA</option><option>TICKET</option></select></label>
        <label class="field">Serie<input name="serie" value="F001" required></label>
        <label class="field">Número<input name="numero" required placeholder="00001234"></label>
        <label class="field">Fecha<input type="date" name="fecha" value="${hoy()}" required></label>
        <label class="field">Total (con IGV)<input type="number" step="0.01" min="0" name="total" required></label>
        <label class="field">Forma de pago<select name="forma_pago"><option>Transferencia</option><option>Efectivo</option><option>Yape</option><option>Plin</option></select></label>
      </div>
      <p class="small muted" style="margin:12px 0 6px">Producto que ingresa al inventario (opcional):</p>
      <div class="form-grid">
        <label class="field full">Producto<input id="c-prod" name="producto" list="c-prods" placeholder="Buscar producto…" autocomplete="off"><datalist id="c-prods"></datalist></label>
        <label class="field">Cantidad<input type="number" min="1" name="cantidad" value="1"></label>
        <label class="field">Costo unitario<input type="number" min="0" step="0.01" name="costo_unitario" value="0"></label>
      </div>
      <p class="small muted" style="margin:12px 0 0">El IGV (18%) y la base imponible se calculan automáticamente. Luego puedes adjuntar el PDF, XML y la captura del pago.</p>
      <div class="modal-foot" style="padding:16px 0 0;border:0;background:transparent"><button type="button" class="btn" data-close>Cancelar</button><button class="btn primary">Guardar compra</button></div>
    </form>`, {});
  let resultados = [];
  const buscar = debounce(async (q) => {
    const data = await API.get(`/api/catalogo?per=20&page=1&q=${encodeURIComponent(q)}`);
    resultados = data.items;
    $("#c-prods").innerHTML = resultados.map(p => `<option value="${esc(p.nombre)}">${money(p.precio_mayor || p.precio_unidad)}</option>`).join("");
  }, 220);
  $("#c-prod").oninput = e => buscar(e.target.value);
  $("#f-compra").onsubmit = async e => {
    e.preventDefault();
    const f = Object.fromEntries(new FormData(e.target));
    f.total = Number(f.total);
    const p = resultados.find(x => x.nombre === f.producto);
    if (p && Number(f.cantidad) > 0) {
      f.items = [{ producto_id: p.id, cantidad: Number(f.cantidad), costo_unitario: Number(f.costo_unitario) || Number(p.precio_mayor || p.precio_unidad) }];
    }
    delete f.producto;
    try {
      const r = await API.post("/api/compras", f);
      toast(`Compra registrada · ${money(r.total)}`, "ok");
      cerrar(); recargar();
    } catch (err) { toast(err.message, "err"); }
  };
}

/* ------------------------------------------------------------------ */
/* Comprobantes                                                        */
/* ------------------------------------------------------------------ */
async function vistaComprobantes() {
  const esAdmin = SESION?.rol === "admin";
  const estado = { direccion: "", tipo: "", q: "", periodo: "", page: 1 };
  vista().innerHTML = `
  <div class="section-head"><div><h2>Archivo de comprobantes</h2><p>PDF, XML y capturas de pago en un solo lugar.</p></div>
    <div class="row">${esAdmin ? `<button class="btn sm" id="comp-export">${icon("down")} CSV</button><button class="btn primary" id="comp-new">${icon("plus")} Registrar comprobante</button>` : ""}</div></div>
  <div class="row" style="margin-bottom:12px"><div class="tabs" id="comp-tabs">
    <button data-dir="" class="active">Todos</button><button data-dir="EMITIDO">Emitidos</button><button data-dir="RECIBIDO">Recibidos</button></div></div>
  <div class="filters">
    <input id="comp-q" placeholder="Buscar contraparte, serie o número…">
    <select id="comp-tipo"><option value="">Todos los tipos</option><option>BOLETA</option><option>FACTURA</option><option>TICKET</option><option>NOTA_CREDITO</option></select>
    <input type="month" id="comp-per"><div></div>
  </div>
  <div id="comp-tabla"></div>`;

  async function cargar() {
    const data = await API.get("/api/comprobantes?" + new URLSearchParams(estado));
    $("#comp-tabla").innerHTML = `<div class="table-wrap"><table>
      <thead><tr><th>Tipo</th><th>Número</th><th>Fecha</th><th>Contraparte</th><th class="right">Base</th><th class="right">IGV</th><th class="right">Total</th><th>Archivos</th><th>Estado</th></tr></thead>
      <tbody>${data.items.map(c => `<tr>
        <td><span class="badge ${c.direccion === "EMITIDO" ? "violet" : "cyan"}">${esc(c.tipo)}</span></td>
        <td><b>${esc(c.serie || "")}-${esc(c.numero || "")}</b></td>
        <td>${fechaLarga(c.fecha_emision)}</td>
        <td>${esc(c.contraparte_nombre || "—")}</td>
        <td class="right muted">${money(c.base_imponible)}</td><td class="right muted">${money(c.igv)}</td><td class="right">${money(c.total)}</td>
        <td><div class="chips">${c.adjuntos ? `<span class="chip" data-open="${c.id}">${icon("file")}<span>${c.adjuntos} archivo(s)</span></span>` : `<button class="btn sm" data-open="${c.id}">Adjuntar</button>`}</div></td>
        <td>${badge(c.estado)}</td></tr>`).join("") || `<tr><td colspan="9">${empty("Sin comprobantes")}</td></tr>`}</tbody></table></div>${paginador(data)}`;
    conectarPaginador($("#comp-tabla"), estado, cargar);
    $$("#comp-tabla [data-open]").forEach(b => b.onclick = () => verComprobante(b.dataset.open, cargar));
  }

  $("#comp-tabs").querySelectorAll("button").forEach(b => b.onclick = () => {
    $("#comp-tabs").querySelectorAll("button").forEach(x => x.classList.remove("active"));
    b.classList.add("active"); estado.direccion = b.dataset.dir; estado.page = 1; cargar();
  });
  $("#comp-q").oninput = debounce(e => { estado.q = e.target.value; estado.page = 1; cargar(); }, 260);
  $("#comp-tipo").onchange = e => { estado.tipo = e.target.value; estado.page = 1; cargar(); };
  $("#comp-per").onchange = e => { estado.periodo = e.target.value; estado.page = 1; cargar(); };
  if ($("#comp-export")) $("#comp-export").onclick = () => { location.href = "/api/reportes/export?tabla=comprobantes"; };
  if ($("#comp-new")) $("#comp-new").onclick = () => modalComprobante(cargar);
  cargar();
}

function modalComprobante(recargar) {
  const { cerrar } = abrirModal(`
    ${modalHead("Registrar comprobante", "Emisión propia o recepción de un proveedor")}
    <form id="f-comp" class="modal-body">
      <div class="form-grid">
        <label class="field">Dirección<select name="direccion"><option value="RECIBIDO">Recibido (compra)</option><option value="EMITIDO">Emitido (venta)</option></select></label>
        <label class="field">Tipo<select name="tipo"><option>FACTURA</option><option>BOLETA</option><option>TICKET</option></select></label>
        <label class="field">Serie<input name="serie" value="F001"></label>
        <label class="field">Número<input name="numero" required placeholder="00001234"></label>
        <label class="field">Fecha<input type="date" name="fecha_emision" value="${hoy()}" required></label>
        <label class="field">Total (con IGV)<input type="number" step="0.01" min="0" name="total" required></label>
        <label class="field full">Contraparte<input name="contraparte_nombre" placeholder="Proveedor o cliente"></label>
        <label class="field">Documento (RUC/DNI)<input name="contraparte_doc"></label>
        <label class="field">Estado<select name="estado"><option>REGISTRADO</option><option>PAGADO</option></select></label>
      </div>
      <p class="small muted" style="margin:12px 0 0">El NRUS no permite emitir facturas: si eliges “Emitido” + “Factura”, el sistema lo rechazará.</p>
      <div class="modal-foot" style="padding:16px 0 0;border:0;background:transparent"><button type="button" class="btn" data-close>Cancelar</button><button class="btn primary">Guardar</button></div>
    </form>`, {});
  $("#f-comp").onsubmit = async e => {
    e.preventDefault();
    const f = Object.fromEntries(new FormData(e.target));
    f.total = Number(f.total);
    try { await API.post("/api/comprobantes", f); toast("Comprobante registrado", "ok"); cerrar(); recargar(); }
    catch (err) { toast(err.message, "err"); }
  };
}

async function verComprobante(id, recargar) {
  const c = await API.get(`/api/comprobantes/${id}`);
  const { cerrar } = abrirModal(`
    ${modalHead(`${c.tipo} ${c.serie || ""}-${c.numero || ""}`, `${c.direccion === "EMITIDO" ? "Emitido" : "Recibido"} · ${fechaLarga(c.fecha_emision)} · ${c.contraparte_nombre || ""}`)}
    <div class="modal-body">
      <div class="grid g3" style="margin-bottom:14px">
        <div class="mini-kpi"><span>Total</span><b>${money(c.total)}</b></div>
        <div class="mini-kpi"><span>Base imponible</span><b>${money(c.base_imponible)}</b></div>
        <div class="mini-kpi"><span>IGV</span><b>${money(c.igv)}</b></div>
      </div>
      <div class="row between"><b class="small">Comprobante y pago</b><span class="badge ${c.estado === "PAGADO" ? "green" : "cyan"}">${esc(c.estado)}</span></div>
      ${c.adjuntos.length ? `
      <div class="viewer">
        <div class="viewer-thumbs" id="vthumbs">
          ${c.adjuntos.map((a, i) => `<button class="vthumb ${i === 0 ? "active" : ""}" data-i="${i}" title="${esc(a.nombre_original)}">
            ${a.mime && a.mime.startsWith("image/") ? `<img src="/api/adjuntos/${a.id}" alt="">` : `<span>${a.mime && a.mime.includes("pdf") ? "PDF" : "XML"}</span>`}
            <small>${esc(a.nombre_original)}</small>
          </button>`).join("")}
        </div>
        <div class="viewer-stage" id="vstage"></div>
        <div class="row between">
          <span class="small muted" id="vname"></span>
          <div class="row"><a class="btn sm" id="vopen" target="_blank" rel="noopener">Abrir en pestaña</a><a class="btn sm" id="vdown">Descargar</a></div>
        </div>
      </div>` : `<p class="small muted" style="margin:10px 0 0">Sin adjuntos todavía. Sube el PDF, el XML o la captura de pago.</p>`}
      <div class="upload" id="drop" style="margin-top:12px">Arrastra aquí PDF, XML, JPG, PNG o WEBP (máx. 10 MB)<br><span class="small muted">o haz clic para seleccionar</span></div>
      <input type="file" id="file" multiple accept=".pdf,.xml,.jpg,.jpeg,.png,.webp" class="hidden">
    </div>`, {});

  const stage = $("#vstage");
  const name = $("#vname");
  const abrir = $("#vopen");
  const bajar = $("#vdown");

  async function mostrar(i) {
    const a = c.adjuntos[i];
    if (!a) return;
    $$("#vthumbs .vthumb").forEach((b, j) => b.classList.toggle("active", j === i));
    name.textContent = a.nombre_original;
    abrir.href = `/api/adjuntos/${a.id}`;
    bajar.href = `/api/adjuntos/${a.id}`;
    bajar.setAttribute("download", a.nombre_original);
    if (a.mime && a.mime.startsWith("image/")) {
      stage.innerHTML = `<img src="/api/adjuntos/${a.id}" alt="${esc(a.nombre_original)}">`;
    } else if (a.mime && a.mime.includes("pdf")) {
      stage.innerHTML = `<iframe src="/api/adjuntos/${a.id}" title="${esc(a.nombre_original)}"></iframe>`;
    } else {
      stage.innerHTML = `<pre class="xml-view">Cargando…</pre>`;
      try {
        const texto = await (await fetch(`/api/adjuntos/${a.id}`)).text();
        stage.querySelector("pre").textContent = texto;
      } catch (e) {
        stage.querySelector("pre").textContent = "No se pudo cargar el XML.";
      }
    }
  }
  $$("#vthumbs .vthumb").forEach(b => b.onclick = () => mostrar(Number(b.dataset.i)));
  if (c.adjuntos.length) mostrar(0);

  const recargarModal = () => { cerrar(); verComprobante(id, recargar); };
  const drop = $("#drop"), input = $("#file");
  drop.onclick = () => input.click();
  drop.ondragover = e => { e.preventDefault(); drop.classList.add("drag"); };
  drop.ondragleave = () => drop.classList.remove("drag");
  drop.ondrop = e => { e.preventDefault(); drop.classList.remove("drag"); subir(e.dataTransfer.files); };
  input.onchange = () => subir(input.files);
  async function subir(files) {
    if (!files || !files.length) return;
    const form = new FormData();
    for (const f of files) form.append("archivos", f);
    drop.textContent = "Subiendo…";
    try { await API.upload(`/api/comprobantes/${id}/adjuntos`, form); toast("Archivos adjuntados", "ok"); recargarModal(); }
    catch (e) { toast(e.message, "err"); drop.textContent = "Error al subir. Intenta de nuevo."; }
  }
}

/* ------------------------------------------------------------------ */
/* Envíos                                                              */
/* ------------------------------------------------------------------ */
async function vistaEnvios() {
  const ags = await API.get("/api/agencias?limite=600");
  const tipos = await API.get("/api/envios/tipos");
  const origenDef = ags.find(a => String(a.id) === "513") || ags.find(a => (a.zona || "").toUpperCase().includes("JULIACA")) || ags[0];
  const destinoDef = ags.find(a => String(a.id) === "209") || ags.find(a => (a.departamento || "").toUpperCase() === "LIMA") || ags[1] || ags[0];
  const opt = (a) => `${a.departamento} · ${a.zona}${a.lugar ? " (" + a.lugar + ")" : ""} [${a.id}]`;
  const opciones = (sel) => ags.map(a => `<option value="${a.id}" ${String(a.id) === String(sel) ? "selected" : ""}>${esc(opt(a))}</option>`).join("");

  vista().innerHTML = `
  <div class="grid g32">
    <div class="card">
      <div class="card-title"><h3>Cotizador de envío</h3><span class="hint">Juliaca → destino</span></div>
      <form id="f-cot" class="stack">
        <div class="grid g2">
          <label class="field">Origen<input id="ag-origen-b" placeholder="Filtrar origen…"><select id="ag-origen">${opciones(origenDef?.id)}</select></label>
          <label class="field">Destino<input id="ag-destino-b" placeholder="Filtrar destino…"><select id="ag-destino">${opciones(destinoDef?.id)}</select></label>
          <label class="field">Modo<select id="modo"><option value="terrestre">Terrestre</option><option value="aereo">Aéreo</option></select></label>
          <label class="field">Tipo de paquete<select id="tipo">${tipos.map(t => `<option value="${t.id}" ${t.id === "cajapaquetem" ? "selected" : ""}>${esc(t.label)}</option>`).join("")}</select></label>
        </div>
        <div class="grid g4">
          <label class="field">Largo (cm)<input type="number" id="largo" value="30" min="0"></label>
          <label class="field">Ancho (cm)<input type="number" id="ancho" value="24" min="0"></label>
          <label class="field">Alto (cm)<input type="number" id="alto" value="20" min="0"></label>
          <label class="field">Peso (kg)<input type="number" id="peso" value="3" min="0" step="0.1"></label>
        </div>
        <div class="grid g2">
          <label class="field">Bultos<input type="number" id="bultos" value="1" min="1"></label>
          <label class="field">Guía (opcional)<input id="guia" placeholder="N.º de guía"></label>
        </div>
        <div class="row"><button type="submit" class="btn primary">Calcular envío</button><button type="button" class="btn" id="reg-envio" disabled>Registrar envío</button></div>
      </form>
    </div>
    <div class="card">
      <div class="card-title"><h3>Resultado</h3><span class="hint" id="cot-fuente"></span></div>
      <div id="cot-result" class="quote-result"><p class="muted small">Completa los datos y presiona “Calcular envío”.</p></div>
    </div>
  </div>
  <div class="card" style="margin-top:16px">
    <div class="card-title"><h3>Envíos registrados</h3><span class="hint">últimos movimientos</span></div>
    <div id="env-tabla"></div>
  </div>`;

  let ultima = null;
  const params = () => ({
    origen_id: Number($("#ag-origen").value), destino_id: Number($("#ag-destino").value),
    modo: $("#modo").value, tipo_paquete: $("#tipo").value,
    peso: Number($("#peso").value), largo: Number($("#largo").value),
    ancho: Number($("#ancho").value), alto: Number($("#alto").value),
    bultos: Number($("#bultos").value),
  });

  const filtrar = (input, select) => {
    input.oninput = () => {
      const q = input.value.trim().toLowerCase();
      const list = ags.filter(a => opt(a).toLowerCase().includes(q) || (a.direccion || "").toLowerCase().includes(q));
      select.innerHTML = list.map(a => `<option value="${a.id}">${esc(opt(a))}</option>`).join("") || `<option value="">Sin resultados</option>`;
    };
  };
  filtrar($("#ag-origen-b"), $("#ag-origen"));
  filtrar($("#ag-destino-b"), $("#ag-destino"));

  $("#tipo").onchange = e => {
    const t = tipos.find(x => x.id === e.target.value);
    if (!t) return;
    $("#largo").value = t.l; $("#ancho").value = t.a; $("#alto").value = t.h; $("#peso").value = t.peso;
  };

  $("#f-cot").onsubmit = async e => {
    e.preventDefault();
    try {
      const r = await API.post("/api/envios/cotizar", params());
      ultima = r;
      $("#reg-envio").disabled = false;
      $("#cot-fuente").textContent = "tarifa: " + r.fuente_tarifa;
      $("#cot-result").innerHTML = `
        <div><span class="muted small">Precio por bulto</span><div class="quote-total">${money(r.unitario)} <small>${r.modo}</small></div></div>
        <div class="row between"><span class="muted small">Total (${r.bultos} bulto${r.bultos > 1 ? "s" : ""})</span><b style="font-size:20px">${money(r.total)}</b></div>
        <div class="quote-break">
          <div><b>${money(r.costo_peso)}</b><span>peso · ${r.peso_kg} kg</span></div>
          <div><b>${money(r.costo_volumen)}</b><span>volumen · ${r.volumen} ${r.modo === "aereo" ? "cm³" : "m³"}</span></div>
          <div><b>${money(r.minimo)}</b><span>mínimo del paquete</span></div>
        </div>
        <div class="row between"><span class="badge violet">${esc(r.factor)}</span><span class="muted small">${esc(r.dias_estimados)}</span></div>
        <p class="small muted" style="margin:0">${esc(r.origen?.zona || "")} → ${esc(r.destino?.zona || "")} · ${esc(r.destino?.departamento || "")} · ${esc(r.tipo_label)}</p>`;
    } catch (err) { toast(err.message, "err"); }
  };

  $("#reg-envio").onclick = async () => {
    if (!ultima) return;
    try {
      await API.post("/api/envios", { ...params(), guia: $("#guia").value || null });
      toast("Envío registrado", "ok");
      $("#guia").value = "";
      cargarEnvios();
    } catch (e) { toast(e.message, "err"); }
  };

  async function cargarEnvios() {
    const data = await API.get("/api/envios?per=15");
    $("#env-tabla").innerHTML = `<div class="table-wrap"><table>
      <thead><tr><th>Fecha</th><th>Ruta</th><th>Modo</th><th class="right">Peso</th><th class="right">Costo</th><th>Guía</th><th>Estado</th></tr></thead>
      <tbody>${data.items.map(e => `<tr>
        <td>${fechaLarga(e.fecha)}</td><td>${esc(e.origen || "—")} → ${esc(e.destino || "—")} <span class="muted small">${esc(e.departamento || "")}</span></td>
        <td>${esc(e.modo)}</td><td class="right">${e.peso_kg} kg</td><td class="right">${money(e.costo)}</td>
        <td class="mono small">${esc(e.guia || "—")}</td><td>${badge(e.estado)}</td></tr>`).join("") || `<tr><td colspan="7">${empty("Aún no hay envíos registrados")}</td></tr>`}</tbody></table></div>`;
  }
  cargarEnvios();
}

/* ------------------------------------------------------------------ */
/* Tributario                                                          */
/* ------------------------------------------------------------------ */
async function vistaTributario() {
  const [r, cal, decl, regimenes] = await Promise.all([
    API.get("/api/tributario"),
    API.get("/api/tributario/calendario"),
    API.get("/api/tributario/declaraciones"),
    API.get("/api/tributario/regimenes"),
  ]);
  const esNrus = r.regimen === "NRUS";
  const st = $("#status-regimen"); if (st) st.textContent = `Local · ${r.regimen}`;
  const cat = r.categoria === 1 ? "green" : r.categoria === 2 ? "amber" : "red";
  const kpis = esNrus ? [
    ["Ventas del período", money(r.ventas), `${money(r.anual_ventas)} acumulado anual`],
    ["Compras del período", money(r.compras), `${money(r.anual_compras)} acumulado anual`],
    ["Mayor monto", money(r.mayor), "define la categoría del mes"],
    ["Cuota a pagar", money(r.total_pagar), `vence ${fechaLarga(r.fecha_vencimiento)}`],
  ] : [
    ["Ventas netas", money(r.base_ventas), "sin IGV"],
    ["IGV por pagar", money(r.igv_por_pagar), `${money(r.igv_ventas)} débito − ${money(r.igv_compras)} crédito`],
    [r.regimen === "RER" ? "Renta 1.5%" : r.regimen === "RMT" ? "Pago a cuenta 1%" : "Pago a cuenta 1.5%",
      money(r.renta), `Renta anual estimada ${money(r.renta_anual_estimada)}`],
    ["Total a pagar", money(r.total_pagar), `vence ${fechaLarga(r.fecha_vencimiento)}`],
  ];
  const limiteMensual = r.limite_mensual ? `
    <p class="small muted" style="margin:0 0 8px">Límite mensual de ventas o compras (${money(r.limite_mensual)})</p>
    <div class="progress ${r.consumo_mensual >= 90 ? "danger" : r.consumo_mensual >= 70 ? "warn" : ""}"><i style="width:${Math.min(100, r.consumo_mensual)}%"></i></div>
    <div class="row between small" style="margin:6px 0 16px"><span>${pct(r.consumo_mensual)} consumido</span><span>${money(r.mayor)} / ${money(r.limite_mensual)}</span></div>` : "";
  const limiteAnual = r.limite_anual ? `
    <p class="small muted" style="margin:0 0 8px">Límite anual (${money(r.limite_anual)})</p>
    <div class="progress ${r.consumo_anual >= 90 ? "danger" : r.consumo_anual >= 70 ? "warn" : ""}"><i style="width:${Math.min(100, r.consumo_anual)}%"></i></div>
    <div class="row between small" style="margin-top:6px"><span>${pct(r.consumo_anual)} consumido</span><span>${money(esNrus ? Math.max(r.anual_ventas, r.anual_compras) : r.anual_base_ventas)} / ${money(r.limite_anual)}</span></div>`
    : `<p class="small muted" style="margin:0">Sin límite de ingresos. Las obligaciones formales son mayores.</p>`;
  const igvBlock = r.declara_igv ? `
    <div class="grid g2" style="margin-top:16px">
      <div><span class="muted small">IGV débito (ventas)</span><div>${money(r.igv_ventas)}</div></div>
      <div><span class="muted small">IGV crédito (compras)</span><div>${money(r.igv_compras)}</div></div>
      <div><span class="muted small">IGV por pagar</span><div><b>${money(r.igv_por_pagar)}</b></div></div>
      <div><span class="muted small">Base de ventas</span><div>${money(r.base_ventas)}</div></div>
    </div>` : `
    <p class="small muted" style="margin:16px 0 0">El NRUS no declara IGV. Los importes de IGV son solo referenciales para control interno.</p>`;

  vista().innerHTML = `
  <div class="section-head">
    <div><h2>Obligaciones · ${mesCorto(r.periodo)}</h2><p>${r.regimen_nombre}. Los cálculos son estimaciones referenciales.</p></div>
    <label class="field" style="min-width:290px">Régimen tributario
      <select id="regimen-sel">${regimenes.map(x => `<option value="${x.codigo}" ${x.actual ? "selected" : ""}>${esc(x.nombre)}</option>`).join("")}</select>
    </label>
  </div>

  <div class="grid g4">
    ${kpis.map(([label, value, foot]) => `<div class="card kpi"><div class="label">${label}</div><div class="value">${value}</div><div class="foot">${foot}</div></div>`).join("")}
  </div>

  <div class="grid g23" style="margin-top:16px">
    <div class="card">
      <div class="card-title"><h3>Límites y base de cálculo</h3><span class="badge ${esNrus ? cat : "violet"}">${esNrus ? escaparCategoria(r.categoria) : esc(r.regimen)}</span></div>
      ${limiteMensual}
      ${limiteAnual}
      ${igvBlock}
      <p class="small muted" style="margin:16px 0 0">${esc(r.regla)}. La declaración oficial se presenta en SUNAT; este panel solo estima el importe del período.</p>
    </div>
    <div class="card">
      <div class="card-title"><h3>Reglas del régimen</h3><span class="hint">${esc(r.regimen)}</span></div>
      <p class="small muted" style="margin:0 0 10px">${esc(r.regimen_info.descripcion)}</p>
      <ul class="rules">${r.notas.map(n => `<li>${esc(n)}</li>`).join("")}</ul>
      <div class="row between" style="margin-top:16px">
        <span class="small muted">${r.declaracion && r.declaracion.estado === "PAGADO" ? "Período declarado" : `Total estimado ${money(r.total_pagar)}`}</span>
        ${r.declaracion && r.declaracion.estado === "PAGADO"
          ? badge("PAGADO")
          : `<button class="btn primary" id="declarar">Registrar pago</button>`}
      </div>
    </div>
  </div>

  <div class="card" style="margin-top:16px">
    <div class="card-title"><h3>Calendario de vencimientos ${new Date().getFullYear()}</h3><span class="hint">según último dígito del RUC</span></div>
    <div class="cal-grid">
      ${cal.map(c => `<div class="cal ${c.estado_calendario.toLowerCase()}">
        <div class="m">${MESES[c.mes - 1]} ${String(new Date().getFullYear()).slice(2)}</div>
        <div class="d">${fechaCorta(c.fecha_vencimiento).slice(0, 6)}</div>
        <div class="s">${c.estado_calendario === "PAGADO" ? "✔ pagado" : c.estado_calendario === "VENCIDO" ? "vencido" : c.tiene_movimiento ? money(c.monto) : "sin movimiento"}</div>
      </div>`).join("")}
    </div>
  </div>

  <div class="card" style="margin-top:16px">
    <div class="card-title"><h3>Declaraciones registradas</h3><span class="hint">Formulario según régimen</span></div>
    <div class="table-wrap"><table>
      <thead><tr><th>Período</th><th>Régimen</th><th class="right">Ventas</th><th class="right">Compras</th><th class="right">IGV</th><th class="right">Renta</th><th class="right">Total</th><th>Vencimiento</th><th>Estado</th></tr></thead>
      <tbody>${decl.map(d => `<tr>
        <td><b>${mesCorto(d.periodo)}</b></td>
        <td>${esc(d.regimen || "NRUS")}</td>
        <td class="right">${money(d.ventas_brutas)}</td>
        <td class="right">${money(d.compras)}</td>
        <td class="right">${money(d.igv || 0)}</td>
        <td class="right">${money(d.renta || 0)}</td>
        <td class="right">${money(d.total || d.cuota)}</td>
        <td>${fechaLarga(d.fecha_vencimiento)}</td>
        <td>${badge(d.estado)}</td>
      </tr>`).join("") || `<tr><td colspan="9">${empty("Sin declaraciones registradas")}</td></tr>`}</tbody>
    </table></div>
  </div>`;

  $("#regimen-sel").onchange = async e => {
    const nuevo = e.target.value;
    const nombre = regimenes.find(x => x.codigo === nuevo)?.nombre || nuevo;
    if (!confirm(`¿Cambiar el régimen a ${nombre}? El panel y los cálculos se actualizarán.`)) {
      e.target.value = r.regimen;
      return;
    }
    try {
      await API.post("/api/tributario/regimen", { regimen: nuevo });
      toast(`Régimen actualizado: ${nombre}`, "ok");
      vistaTributario();
    } catch (err) {
      toast(err.message, "err");
      e.target.value = r.regimen;
    }
  };

  const btn = $("#declarar");
  if (btn) btn.onclick = async () => {
    if (!confirm(`¿Registrar el pago de ${money(r.total_pagar)} para ${r.periodo} como ${r.regimen}?`)) return;
    try {
      await API.post("/api/tributario/declarar", { periodo: r.periodo, estado: "PAGADO" });
      toast("Pago registrado", "ok");
      vistaTributario();
    } catch (e) { toast(e.message, "err"); }
  };
}

/* ------------------------------------------------------------------ */
/* Reportes                                                            */
/* ------------------------------------------------------------------ */
async function vistaReportes() {
  const desde = new Date(); desde.setMonth(desde.getMonth() - 5); desde.setDate(1);
  const estado = { desde: desde.toISOString().slice(0, 10), hasta: hoy() };
  vista().innerHTML = `
  <div class="section-head"><div><h2>Reportes de gestión</h2><p>Ventas, márgenes, compras e IGV por rango de fechas.</p></div>
    <div class="row"><select id="rep-tabla"><option value="ventas">Ventas</option><option value="compras">Compras</option><option value="comprobantes">Comprobantes</option><option value="productos">Productos</option><option value="declaraciones">Declaraciones</option><option value="envios">Envíos</option></select><button class="btn sm" id="rep-exp">${icon("down")} Exportar</button></div></div>
  <div class="filters"><input type="date" id="rep-desde" value="${estado.desde}"><input type="date" id="rep-hasta" value="${estado.hasta}"><div></div><div></div></div>
  <div id="rep-body"></div>`;

  async function cargar() {
    const r = await API.get(`/api/reportes?desde=${estado.desde}&hasta=${estado.hasta}`);
    const periodos = Array.from(new Set([...r.ventas.map(v => v.periodo), ...r.compras.map(c => c.periodo)])).sort();
    const labels = periodos.map(mesCorto);
    const ventasMap = Object.fromEntries(r.ventas.map(v => [v.periodo, v]));
    const comprasMap = Object.fromEntries(r.compras.map(c => [c.periodo, c]));
    const totalVentas = r.ventas.reduce((a, v) => a + v.total, 0);
    const totalCompras = r.compras.reduce((a, c) => a + c.total, 0);
    const totalUtilidad = r.ventas.reduce((a, v) => a + v.utilidad, 0);
    $("#rep-body").innerHTML = `
      <div class="mini-kpis">
        <div class="mini-kpi"><span>Ventas</span><b>${money(totalVentas)}</b></div>
        <div class="mini-kpi"><span>Compras</span><b>${money(totalCompras)}</b></div>
        <div class="mini-kpi"><span>Utilidad bruta</span><b class="delta-up">${money(totalUtilidad)}</b></div>
        <div class="mini-kpi"><span>IGV referencial</span><b>${money((r.igv.igv_ventas || 0) - (r.igv.igv_compras || 0))}</b></div>
      </div>
      <div class="card"><div class="card-title"><h3>Evolución mensual</h3><span class="hint">${r.desde} → ${r.hasta}</span></div>
        ${Charts.area(labels, [
          { name: "Ventas", color: "#8fbcd4", values: periodos.map(p => ventasMap[p]?.total || 0) },
          { name: "Compras", color: "#b9c3dd", values: periodos.map(p => comprasMap[p]?.total || 0) },
          { name: "Utilidad", color: "#a9c9c0", values: periodos.map(p => ventasMap[p]?.utilidad || 0) },
        ], { height: 260 })}</div>
      <div class="grid g2" style="margin-top:16px">
        <div class="card"><div class="card-title"><h3>Top productos</h3><span class="hint">por venta</span></div>
          <div class="table-wrap"><table><thead><tr><th>Producto</th><th class="right">Unid.</th><th class="right">Venta</th><th class="right">Utilidad</th></tr></thead>
          <tbody>${r.top_productos.map(p => `<tr><td>${esc(p.producto)}</td><td class="right">${p.unidades}</td><td class="right">${money(p.total)}</td><td class="right delta-up">${money(p.utilidad)}</td></tr>`).join("") || `<tr><td colspan="4">${empty("Sin datos")}</td></tr>`}</tbody></table></div></div>
        <div class="card"><div class="card-title"><h3>Top categorías</h3><span class="hint">por venta</span></div>
          ${Charts.hbars(r.top_categorias.map(c => ({ label: c.categoria, value: c.total })))}</div>
      </div>
      <div class="grid g2" style="margin-top:16px">
        <div class="card"><div class="card-title"><h3>Compras por proveedor</h3><span class="hint">sustento tributario</span></div>
          <div class="table-wrap"><table><thead><tr><th>Proveedor</th><th class="right">Ops.</th><th class="right">Total</th></tr></thead>
          <tbody>${r.proveedores.map(p => `<tr><td>${esc(p.proveedor)}</td><td class="right">${p.operaciones}</td><td class="right">${money(p.total)}</td></tr>`).join("") || `<tr><td colspan="3">${empty("Sin compras")}</td></tr>`}</tbody></table></div></div>
        <div class="card"><div class="card-title"><h3>Canales</h3><span class="hint">participación</span></div>
          ${Charts.donut(r.canales.map((c, i) => ({ label: c.canal, value: c.total, color: Charts.PALETTE[i % 8] })))}</div>
      </div>`;
  }
  $("#rep-desde").onchange = e => { estado.desde = e.target.value; cargar(); };
  $("#rep-hasta").onchange = e => { estado.hasta = e.target.value; cargar(); };
  $("#rep-exp").onclick = () => { location.href = `/api/reportes/export?tabla=${$("#rep-tabla").value}`; };
  cargar();
}

/* ------------------------------------------------------------------ */
/* Auditoría                                                           */
/* ------------------------------------------------------------------ */
async function vistaAuditoria() {
  const data = await API.get("/api/auditoria?limite=120");
  vista().innerHTML = `<div class="card"><div class="card-title"><h3>Registro de auditoría</h3><span class="hint">${data.length} eventos</span></div>
    <div class="table-wrap"><table><thead><tr><th>Fecha</th><th>Usuario</th><th>Acción</th><th>Entidad</th><th>Detalle</th></tr></thead>
    <tbody>${data.map(a => `<tr><td class="mono small">${esc(a.creado_en)}</td><td>${esc(a.usuario || "sistema")}</td><td><span class="badge violet">${esc(a.accion)}</span></td><td>${esc(a.entidad || "")} ${a.entidad_id ? "#" + a.entidad_id : ""}</td><td class="muted small">${esc(a.detalle || "")}</td></tr>`).join("")}</tbody></table></div></div>`;
}

/* ------------------------------------------------------------------ */
/* Inicio · portada tipo web                                           */
/* ------------------------------------------------------------------ */
async function vistaInicio() {
  const admin = SESION?.rol === "admin";
  const destino = admin ? "#/dashboard" : "#/catalogo";
  const etiqueta = admin ? "Abrir el panel" : "Ver catálogo";
  const modulos = admin ? [
    ["Catálogo e inventario", "Precio unitario, precio por mayor y margen por producto. Alertas cuando el stock baja."],
    ["Ventas y boletas", "Registra la venta, emite la boleta y descuenta el stock en un solo paso."],
    ["Compras y comprobantes", "Cada factura o boleta recibida suma al inventario y queda con su PDF, XML y captura."],
    ["Envíos", "Cotiza desde Juliaca a cualquier agencia del país y guarda la guía con su estado."],
    ["Tributario", "NRUS, RER, RMT o General: el panel cambia la cuota, el IGV, la renta y el calendario."],
    ["Reportes y auditoría", "Evolución mensual, top de productos y categorías, exportación CSV y trazabilidad."],
  ] : [
    ["Catálogo", "Productos con precio unitario, presentación y disponibilidad."],
    ["Precios claros", "Precio por unidad y precio por mayor cuando corresponde."],
    ["Disponibilidad", "Consulta el stock y los productos que se piden a pedido."],
  ];
  vista().innerHTML = `
  <div class="landing-page">
    <header class="landing-nav">
      <a class="landing-brand" href="#/inicio">TechVibe<span>.</span></a>
      <nav>
        ${admin ? `<a href="#/dashboard">Panel</a>` : ""}
        <a href="#/catalogo">Catálogo</a>
        ${admin ? `<a href="#/tributario">Tributario</a><a href="#/envios">Envíos</a>` : ""}
      </nav>
      <div class="landing-session">
        <span class="landing-user">${esc(SESION.nombre)} · ${SESION.rol}</span>
        <button class="btn ghost sm" id="salir-landing">Salir</button>
        <a class="btn primary" href="${destino}">${etiqueta}</a>
      </div>
    </header>

    <section class="landing-hero">
      <div class="landing-copy">
        <h1>${admin ? "Todo el negocio, sin hojas sueltas." : "El catálogo de TechVibe, a tu alcance."}</h1>
        <p>${admin
          ? "Ventas, compras, comprobantes, envíos y tributos en un solo lugar. TechVibe ordena la operación diaria de un emprendimiento de tecnología y deja que el foco esté en vender."
          : "Consulta productos, precios y disponibilidad. Si algo te interesa, coordina tu pedido con el equipo de TechVibe."}</p>
        <div class="landing-actions">
          <a class="btn primary" href="${destino}">${etiqueta}</a>
          ${admin ? `<a class="btn" href="#/catalogo">Ver catálogo</a>` : ""}
        </div>
      </div>
      <div class="landing-visual">
        ${admin
          ? `<div class="frame"><img src="/assets/dashboard.png" alt="Panel general de TechVibe"></div>
             <div class="float"><img src="/assets/catalogo.png" alt="Catálogo de productos de TechVibe"></div>`
          : `<div class="frame"><img src="/assets/catalogo-cliente.png" alt="Catálogo de productos de TechVibe"></div>`}
      </div>
    </section>

    <section class="landing-stats">
      <div class="landing-stat"><b>2 363</b><span>productos en catálogo</span></div>
      ${admin ? `<div class="landing-stat"><b>557</b><span>agencias de envío</span></div>
      <div class="landing-stat"><b>17</b><span>tablas de datos relacionadas</span></div>` : ""}
    </section>

    ${admin ? `<section class="landing-section landing-split">
      <div><h2>Menos planillas. Más control.</h2></div>
      <div>
        <p>La operación de un negocio pequeño no debería vivir en tres cuadernos y una carpeta de capturas. TechVibe conecta la venta, el comprobante, el envío y el tributo del mes en un mismo flujo.</p>
        <p>Cada boleta descuenta stock. Cada compra suma al inventario. Cada envío queda con su guía. Y el panel tributario te dice cuánto separar según tu régimen.</p>
      </div>
    </section>` : ""}

    <section class="landing-section">
      <h2>${admin ? "Lo que resuelve." : "Qué encontrarás."}</h2>
      <div class="landing-list">
        ${modulos.map(([titulo, texto], i) => `<div class="landing-item">
          <span class="n">${String(i + 1).padStart(2, "0")}</span>
          <div><h3>${esc(titulo)}</h3><p>${esc(texto)}</p></div>
        </div>`).join("")}
      </div>
    </section>

    ${admin ? `<section class="landing-section landing-split">
      <div class="landing-shot"><img src="/assets/tributario.png" alt="Panel tributario con selector de régimen"></div>
      <div>
        <h2>Tu régimen, tus reglas.</h2>
        <p>Elige NRUS, RER, RMT o Régimen General. El panel cambia la cuota, el IGV, la renta y el calendario de vencimientos sin salir de la misma pantalla.</p>
        <p>El NRUS trabaja con cuota fija; el RER y el RMT separan IGV y renta. Cada régimen muestra sus límites y su propia estimación del mes.</p>
        <a class="btn" href="#/tributario">Ver el panel tributario</a>
      </div>
    </section>` : ""}

    <section class="landing-band">
      <div class="inner">
        <h2>${admin ? "Del catálogo a la boleta, en la misma pantalla." : "Consulta el catálogo y coordina tu pedido."}</h2>
        <a class="btn primary" href="${destino}">${etiqueta}</a>
      </div>
    </section>

    <footer class="landing-footer">
      <span>${admin ? "TechVibe · gestión comercial, tributaria y logística" : "TechVibe · catálogo de productos"}</span>
      <span>${admin ? "Datos locales · SQLite" : "Precios y disponibilidad"}</span>
    </footer>
  </div>`;
  const salirLanding = $("#salir-landing");
  if (salirLanding) salirLanding.onclick = cerrarSesion;
}

/* ------------------------------------------------------------------ */
/* Helpers                                                             */
/* ------------------------------------------------------------------ */
function debounce(fn, ms) {
  let t;
  return (...args) => { clearTimeout(t); t = setTimeout(() => fn(...args), ms); };
}

window.addEventListener("DOMContentLoaded", init);
})();
