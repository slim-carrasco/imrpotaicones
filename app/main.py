"""TechVibe · API y servidor web.

Ejecutar:
    ./run.sh
    # o
    .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8077
"""
from __future__ import annotations

import csv
import hashlib
import io
import mimetypes
import re
import secrets
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from fastapi import (Depends, FastAPI, File, Form, HTTPException, Query, Request,
                     Response, UploadFile)
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import db, envios, tributario
from .seguridad import crear_token, hash_password, leer_token, verificar_password

BASE_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = BASE_DIR / "web"
UPLOADS = db.UPLOADS_DIR
EXT_PERMITIDAS = {".pdf", ".xml", ".jpg", ".jpeg", ".png", ".webp"}
MAX_BYTES = 10 * 1024 * 1024

app = FastAPI(title="TechVibe", version="1.0.0", docs_url="/api/docs", redoc_url=None)


@app.middleware("http")
async def evitar_cache_estaticos(request: Request, call_next):
    respuesta = await call_next(request)
    ruta = request.url.path
    if ruta == "/" or ruta.endswith(".html") or ruta.startswith(("/css/", "/js/", "/assets/")):
        respuesta.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return respuesta


# Garantiza el esquema y las migraciones también al arrancar sin seed.
db.init_db()


# ---------------------------------------------------------------------------
# Modelos de entrada
# ---------------------------------------------------------------------------
class LoginIn(BaseModel):
    usuario: str
    password: str


class ProductoIn(BaseModel):
    codigo: str
    nombre: str
    marca: str | None = None
    categoria: str | None = None
    etiqueta: str | None = None
    precio_unidad: float = 0
    precio_mayor: float | None = None
    costo: float | None = None
    stock: int = 0
    stock_minimo: int = 3
    activo: int = 1
    imagen: str | None = None


class ItemVentaIn(BaseModel):
    producto_id: int | None = None
    descripcion: str | None = None
    cantidad: int = Field(default=1, ge=1)
    precio_unitario: float | None = None


class VentaIn(BaseModel):
    fecha: str | None = None
    cliente_id: int | None = None
    cliente_nombre: str | None = None
    cliente_doc: str | None = None
    canal: str = "Tienda física"
    forma_pago: str = "Efectivo"
    tipo_comprobante: str = "BOLETA"
    observacion: str | None = None
    items: list[ItemVentaIn]


class ItemCompraIn(BaseModel):
    producto_id: int | None = None
    descripcion: str | None = None
    cantidad: int = Field(default=1, ge=1)
    costo_unitario: float = 0


class CompraIn(BaseModel):
    fecha: str | None = None
    proveedor: str
    tipo: str = "FACTURA"
    serie: str = "F001"
    numero: str
    total: float = 0
    forma_pago: str = "Transferencia"
    observacion: str | None = None
    items: list[ItemCompraIn] = []


class ComprobanteIn(BaseModel):
    tipo: str
    direccion: str
    serie: str | None = None
    numero: str | None = None
    fecha_emision: str | None = None
    contraparte_nombre: str | None = None
    contraparte_doc: str | None = None
    total: float = 0
    estado: str = "REGISTRADO"
    forma_pago: str | None = None
    observacion: str | None = None


class CotizarIn(BaseModel):
    origen_id: int = 513
    destino_id: int
    modo: str = "terrestre"
    tipo_paquete: str = "cajapaquetem"
    peso: float = 3
    largo: float = 30
    ancho: float = 24
    alto: float = 20
    bultos: int = 1


class EnvioIn(CotizarIn):
    venta_id: int | None = None
    fecha: str | None = None
    guia: str | None = None
    observacion: str | None = None
    estado: str = "REGISTRADO"


class DeclaracionIn(BaseModel):
    periodo: str
    estado: str = "PAGADO"
    fecha_pago: str | None = None
    constancia: str | None = None


class RegimenIn(BaseModel):
    regimen: str


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def hoy() -> str:
    return date.today().isoformat()


def periodo_actual() -> str:
    return date.today().strftime("%Y-%m")


def money(v: Any) -> float:
    return round(float(v or 0), 2)


def paginar(items: list, page: int, per: int) -> dict:
    page = max(1, page)
    per = max(1, min(per, 200))
    total = len(items)
    paginas = max(1, (total + per - 1) // per)
    page = min(page, paginas)
    return {
        "items": items[(page - 1) * per: page * per],
        "total": total, "page": page, "per": per, "paginas": paginas,
    }


def usuario_actual(request: Request) -> str:
    """Devuelve el usuario autenticado o lanza 401."""
    u = leer_token(request.cookies.get("techvibe_session"))
    if not u:
        raise HTTPException(status_code=401, detail="Sesión no válida o expirada")
    fila = db.query_one("SELECT id FROM usuarios WHERE usuario=? AND activo=1", (u,))
    if not fila:
        raise HTTPException(status_code=401, detail="Usuario no válido")
    return u


def requiere_admin(usuario: str = Depends(usuario_actual)) -> str:
    """Exige rol administrador para las operaciones sensibles."""
    if rol_usuario(usuario) != "admin":
        raise HTTPException(status_code=403, detail="Se requiere rol administrador")
    return usuario


def rol_usuario(usuario: str) -> str:
    fila = db.query_one("SELECT rol FROM usuarios WHERE usuario=?", (usuario,))
    return (fila or {}).get("rol") or "user"


def siguiente_numero(tipo: str, serie: str) -> str:
    fila = db.query_one(
        """SELECT MAX(CAST(numero AS INTEGER)) AS n FROM comprobantes
           WHERE direccion='EMITIDO' AND tipo=? AND serie=?""", (tipo, serie))
    n = int((fila or {}).get("n") or 0)
    return f"{n + 1:08d}"


# ---------------------------------------------------------------------------
# Autenticación
# ---------------------------------------------------------------------------
@app.post("/api/login")
def login(datos: LoginIn, response: Response):
    fila = db.query_one("SELECT * FROM usuarios WHERE usuario=? AND activo=1", (datos.usuario.strip(),))
    if not fila or not verificar_password(datos.password, fila["password_hash"]):
        raise HTTPException(401, "Usuario o contraseña incorrectos")
    token = crear_token(fila["usuario"])
    response.set_cookie("techvibe_session", token, max_age=12 * 3600,
                        httponly=True, samesite="lax")
    db.auditoria(fila["usuario"], "LOGIN", "usuarios", fila["id"])
    return {"usuario": fila["usuario"], "nombre": fila["nombre"], "rol": fila["rol"]}


@app.post("/api/logout")
def logout(response: Response):
    response.delete_cookie("techvibe_session")
    return {"ok": True}


@app.get("/api/sesion")
def sesion(usuario: str = Depends(usuario_actual)):
    fila = db.query_one("SELECT usuario, nombre, rol FROM usuarios WHERE usuario=?", (usuario,))
    return fila or {"usuario": usuario}


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------
def _periodos(n: int = 6) -> list[str]:
    d = date.today().replace(day=1)
    out = []
    for _ in range(n):
        out.append(d.strftime("%Y-%m"))
        d = (d - timedelta(days=1)).replace(day=1)
    return list(reversed(out))


@app.get("/api/dashboard")
def dashboard(usuario: str = Depends(requiere_admin)):
    periodo = periodo_actual()
    mes_anterior = (date.today().replace(day=1) - timedelta(days=1)).strftime("%Y-%m")
    ventas = money(db.scalar("SELECT COALESCE(SUM(total),0) FROM ventas WHERE substr(fecha,1,7)=? AND estado='CONFIRMADA'", (periodo,)))
    ventas_ant = money(db.scalar("SELECT COALESCE(SUM(total),0) FROM ventas WHERE substr(fecha,1,7)=? AND estado='CONFIRMADA'", (mes_anterior,)))
    compras = money(db.scalar("SELECT COALESCE(SUM(total),0) FROM compras WHERE substr(fecha,1,7)=? AND estado<>'ANULADA'", (periodo,)))
    utilidad = money(db.scalar("SELECT COALESCE(SUM(utilidad),0) FROM ventas WHERE substr(fecha,1,7)=? AND estado='CONFIRMADA'", (periodo,)))
    operaciones = db.scalar("SELECT COUNT(*) FROM ventas WHERE substr(fecha,1,7)=? AND estado='CONFIRMADA'", (periodo,)) or 0
    productos = db.scalar("SELECT COUNT(*) FROM productos WHERE activo=1") or 0
    stock_bajo = db.scalar("SELECT COUNT(*) FROM productos WHERE activo=1 AND stock_minimo>0 AND stock<=stock_minimo") or 0
    clientes = db.scalar("SELECT COUNT(*) FROM clientes") or 0
    envios_mes = db.scalar("SELECT COUNT(*) FROM envios WHERE substr(fecha,1,7)=?", (periodo,)) or 0
    tri = tributario.resumen_periodo(periodo)

    periodos = _periodos(6)
    resumen = {r["periodo"]: r for r in db.query("SELECT * FROM v_resumen_mensual")}
    serie = []
    for p in periodos:
        r = resumen.get(p, {})
        serie.append({"periodo": p, "ventas": money(r.get("ventas")), "compras": money(r.get("compras")),
                      "utilidad": money(r.get("utilidad"))})

    top_categorias = db.query(
        """SELECT COALESCE(c.nombre,'Sin categoría') AS categoria,
                  ROUND(SUM(vi.subtotal),2) AS total, SUM(vi.cantidad) AS unidades
           FROM venta_items vi
           JOIN ventas v ON v.id=vi.venta_id AND v.estado='CONFIRMADA'
           LEFT JOIN productos p ON p.id=vi.producto_id
           LEFT JOIN categorias c ON c.id=p.categoria_id
           WHERE substr(v.fecha,1,7)=?
           GROUP BY c.nombre ORDER BY total DESC LIMIT 8""", (periodo,))

    ultimos = db.query(
        """SELECT id, tipo, direccion, serie, numero, fecha_emision, contraparte_nombre, total, estado
           FROM comprobantes ORDER BY fecha_emision DESC, id DESC LIMIT 6""")

    canales = db.query(
        """SELECT canal, COUNT(*) operaciones, ROUND(SUM(total),2) total
           FROM ventas WHERE estado='CONFIRMADA' AND substr(fecha,1,7)=?
           GROUP BY canal ORDER BY total DESC""", (periodo,))

    alertas = []
    if tri["consumo_mensual"] >= 90:
        alertas.append({"tipo": "peligro", "texto": f"Consumo del límite NRUS en {tri['consumo_mensual']}% (S/ {tri['mayor']:,.2f} de S/ 8 000)."})
    elif tri["consumo_mensual"] >= 70:
        alertas.append({"tipo": "aviso", "texto": f"Consumo del límite NRUS en {tri['consumo_mensual']}%."})
    if stock_bajo:
        alertas.append({"tipo": "aviso", "texto": f"{stock_bajo} producto(s) con stock bajo o agotado."})
    prox = tributario.proximo_vencimiento()
    if prox and prox["dias"] <= 10:
        alertas.append({"tipo": "peligro" if prox["dias"] <= 3 else "aviso",
                        "texto": f"Declaración NRUS {prox['periodo']} vence en {prox['dias']} día(s) ({prox['vence']})."})

    return {
        "periodo": periodo,
        "kpis": {
            "ventas": ventas, "ventas_anterior": ventas_ant, "compras": compras,
            "utilidad": utilidad, "margen": round((utilidad / ventas * 100) if ventas else 0, 1),
            "operaciones": operaciones, "productos": productos, "stock_bajo": stock_bajo,
            "clientes": clientes, "envios": envios_mes, "cuota": tri["cuota"],
            "categoria": tri["categoria"], "consumo": tri["consumo_mensual"],
            "regimen": tri["regimen"],
        },
        "tributario": tri,
        "serie": serie,
        "top_categorias": top_categorias,
        "canales": canales,
        "ultimos_comprobantes": ultimos,
        "alertas": alertas,
        "actividad": db.query("SELECT * FROM auditoria ORDER BY id DESC LIMIT 8"),
    }


# ---------------------------------------------------------------------------
# Productos y catálogo
# ---------------------------------------------------------------------------
@app.get("/api/categorias")
def categorias(usuario: str = Depends(usuario_actual)):
    return db.query(
        """SELECT c.id, c.nombre, COUNT(p.id) productos
           FROM categorias c LEFT JOIN productos p ON p.categoria_id=c.id
           GROUP BY c.id ORDER BY c.nombre""")


@app.get("/api/marcas")
def marcas(usuario: str = Depends(usuario_actual)):
    return db.query(
        """SELECT COALESCE(marca,'Sin marca') marca, COUNT(*) productos
           FROM productos WHERE activo=1 GROUP BY marca ORDER BY marca""")


@app.get("/api/productos")
def productos(q: str = "", categoria: str = "", marca: str = "", stock: str = "",
              page: int = 1, per: int = 25, usuario: str = Depends(requiere_admin)):
    sql = """SELECT p.*, c.nombre AS categoria FROM productos p
             LEFT JOIN categorias c ON c.id=p.categoria_id WHERE 1=1"""
    params: list[Any] = []
    if q:
        sql += " AND (p.nombre LIKE ? OR p.codigo LIKE ? OR p.marca LIKE ?)"
        params += [f"%{q}%"] * 3
    if categoria:
        sql += " AND c.nombre=?"
        params.append(categoria)
    if marca:
        sql += " AND COALESCE(p.marca,'Sin marca')=?"
        params.append(marca)
    if stock == "bajo":
        sql += " AND p.stock<=p.stock_minimo"
    elif stock == "agotado":
        sql += " AND p.stock=0"
    sql += " ORDER BY p.nombre"
    items = db.query(sql, params)
    return paginar(items, page, per)


@app.post("/api/productos")
def crear_producto(datos: ProductoIn, usuario: str = Depends(requiere_admin)):
    cat_id = None
    if datos.categoria:
        fila = db.query_one("SELECT id FROM categorias WHERE nombre=?", (datos.categoria.strip(),))
        cat_id = fila["id"] if fila else db.execute("INSERT INTO categorias (nombre) VALUES (?)", (datos.categoria.strip(),))
    try:
        pid = db.execute(
            """INSERT INTO productos (codigo,nombre,marca,categoria_id,etiqueta,precio_unidad,
               precio_mayor,costo,stock,stock_minimo,activo,imagen)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
            (datos.codigo, datos.nombre, datos.marca, cat_id, datos.etiqueta,
             datos.precio_unidad, datos.precio_mayor,
             datos.costo if datos.costo is not None else datos.precio_mayor,
             datos.stock, datos.stock_minimo, datos.activo, datos.imagen))
    except sqlite3.IntegrityError:
        raise HTTPException(400, "El código de producto ya existe")
    db.auditoria(usuario, "CREAR", "productos", pid, datos.nombre)
    return {"id": pid}


@app.put("/api/productos/{pid}")
def editar_producto(pid: int, datos: ProductoIn, usuario: str = Depends(requiere_admin)):
    cat_id = None
    if datos.categoria:
        fila = db.query_one("SELECT id FROM categorias WHERE nombre=?", (datos.categoria.strip(),))
        cat_id = fila["id"] if fila else db.execute("INSERT INTO categorias (nombre) VALUES (?)", (datos.categoria.strip(),))
    db.execute(
        """UPDATE productos SET codigo=?,nombre=?,marca=?,categoria_id=?,etiqueta=?,
           precio_unidad=?,precio_mayor=?,costo=?,stock=?,stock_minimo=?,activo=?,
           actualizado_en=datetime('now','localtime') WHERE id=?""",
        (datos.codigo, datos.nombre, datos.marca, cat_id, datos.etiqueta,
         datos.precio_unidad, datos.precio_mayor, datos.costo, datos.stock,
         datos.stock_minimo, datos.activo, pid))
    db.auditoria(usuario, "EDITAR", "productos", pid, datos.nombre)
    return {"ok": True}


@app.delete("/api/productos/{pid}")
def borrar_producto(pid: int, usuario: str = Depends(requiere_admin)):
    db.execute("UPDATE productos SET activo=0 WHERE id=?", (pid,))
    db.auditoria(usuario, "DESACTIVAR", "productos", pid)
    return {"ok": True}


@app.get("/api/catalogo")
def catalogo(q: str = "", categoria: str = "", marca: str = "", orden: str = "nombre",
             page: int = 1, per: int = 24, usuario: str = Depends(usuario_actual)):
    ordenes = {"nombre": "p.nombre", "precio_asc": "p.precio_unidad ASC",
               "precio_desc": "p.precio_unidad DESC", "margen": "margen DESC",
               "disponibles": "p.stock>0 DESC, p.nombre", "recientes": "p.fecha_alta DESC"}
    sql = """SELECT p.id,p.codigo,p.nombre,p.marca,p.etiqueta,p.precio_unidad,p.precio_mayor,
                    p.stock,p.stock_minimo,p.imagen,p.miniatura,p.fecha_alta,c.nombre categoria,
                    ROUND(COALESCE(p.precio_unidad,0)-COALESCE(p.precio_mayor,0),2) margen
             FROM productos p LEFT JOIN categorias c ON c.id=p.categoria_id
             WHERE p.activo=1"""
    params: list[Any] = []
    if q:
        sql += " AND (p.nombre LIKE ? OR p.marca LIKE ? OR p.codigo LIKE ?)"
        params += [f"%{q}%"] * 3
    if categoria:
        sql += " AND c.nombre=?"
        params.append(categoria)
    if marca:
        sql += " AND COALESCE(p.marca,'Sin marca')=?"
        params.append(marca)
    sql += f" ORDER BY {ordenes.get(orden, 'p.nombre')}"
    data = paginar(db.query(sql, params), page, per)
    if rol_usuario(usuario) != "admin":
        for item in data["items"]:
            item.pop("margen", None)
    return data


# ---------------------------------------------------------------------------
# Clientes
# ---------------------------------------------------------------------------
@app.get("/api/clientes")
def listar_clientes(q: str = "", usuario: str = Depends(requiere_admin)):
    if q:
        p = f"%{q}%"
        return db.query("SELECT * FROM clientes WHERE nombre LIKE ? OR num_doc LIKE ? ORDER BY nombre LIMIT 100", (p, p))
    return db.query("SELECT * FROM clientes ORDER BY nombre LIMIT 100")


class ClienteIn(BaseModel):
    nombre: str
    tipo_doc: str = "DNI"
    num_doc: str | None = None
    email: str | None = None
    telefono: str | None = None
    direccion: str | None = None


@app.post("/api/clientes")
def crear_cliente(datos: ClienteIn, usuario: str = Depends(requiere_admin)):
    cid = db.execute(
        "INSERT INTO clientes (nombre,tipo_doc,num_doc,email,telefono,direccion) VALUES (?,?,?,?,?,?)",
        (datos.nombre, datos.tipo_doc, datos.num_doc, datos.email, datos.telefono, datos.direccion))
    db.auditoria(usuario, "CREAR", "clientes", cid, datos.nombre)
    return {"id": cid}


# ---------------------------------------------------------------------------
# Ventas
# ---------------------------------------------------------------------------
@app.get("/api/ventas")
def listar_ventas(q: str = "", periodo: str = "", page: int = 1, per: int = 20,
                  usuario: str = Depends(requiere_admin)):
    sql = """SELECT v.*, cl.nombre cliente, co.tipo, co.serie, co.numero,
                    (SELECT COUNT(*) FROM adjuntos a WHERE a.comprobante_id=co.id) adjuntos,
                    (SELECT a.id FROM adjuntos a WHERE a.comprobante_id=co.id
                       AND a.mime LIKE 'image/%' ORDER BY a.id LIMIT 1) miniatura_id
             FROM ventas v
             LEFT JOIN clientes cl ON cl.id=v.cliente_id
             LEFT JOIN comprobantes co ON co.id=v.comprobante_id
             WHERE 1=1"""
    params: list[Any] = []
    if periodo:
        sql += " AND substr(v.fecha,1,7)=?"
        params.append(periodo)
    if q:
        sql += " AND (cl.nombre LIKE ? OR co.numero LIKE ? OR v.canal LIKE ?)"
        params += [f"%{q}%"] * 3
    sql += " ORDER BY v.fecha DESC, v.id DESC"
    return paginar(db.query(sql, params), page, per)


@app.get("/api/ventas/{vid}")
def detalle_venta(vid: int, usuario: str = Depends(requiere_admin)):
    v = db.query_one(
        """SELECT v.*, cl.nombre cliente, cl.num_doc, co.tipo, co.serie, co.numero,
                  co.fecha_emision, co.forma_pago
           FROM ventas v LEFT JOIN clientes cl ON cl.id=v.cliente_id
           LEFT JOIN comprobantes co ON co.id=v.comprobante_id WHERE v.id=?""", (vid,))
    if not v:
        raise HTTPException(404, "Venta no encontrada")
    v["items"] = db.query(
        """SELECT vi.*, p.codigo, p.marca, c.nombre categoria
           FROM venta_items vi LEFT JOIN productos p ON p.id=vi.producto_id
           LEFT JOIN categorias c ON c.id=p.categoria_id WHERE vi.venta_id=?""", (vid,))
    v["envios"] = db.query("SELECT * FROM envios WHERE venta_id=?", (vid,))
    v["adjuntos"] = (db.query("SELECT * FROM adjuntos WHERE comprobante_id=? ORDER BY id",
                             (v["comprobante_id"],))
                      if v.get("comprobante_id") else [])
    return v


@app.post("/api/ventas")
def crear_venta(datos: VentaIn, usuario: str = Depends(requiere_admin)):
    if not datos.items:
        raise HTTPException(400, "La venta debe tener al menos un producto")
    fecha = datos.fecha or hoy()
    cliente_id = datos.cliente_id
    if not cliente_id:
        nombre = (datos.cliente_nombre or "Cliente varios").strip()
        existente = db.query_one("SELECT id FROM clientes WHERE nombre=? AND COALESCE(num_doc,'')=COALESCE(?,'')",
                                 (nombre, datos.cliente_doc))
        cliente_id = existente["id"] if existente else db.execute(
            "INSERT INTO clientes (nombre,num_doc) VALUES (?,?)", (nombre, datos.cliente_doc))

    total = 0.0
    costo_total = 0.0
    lineas = []
    for it in datos.items:
        prod = db.query_one("SELECT * FROM productos WHERE id=?", (it.producto_id,)) if it.producto_id else None
        if not prod:
            raise HTTPException(400, f"Producto no encontrado: {it.producto_id}")
        if prod["stock"] < it.cantidad:
            raise HTTPException(400, f"Stock insuficiente de «{prod['nombre']}» (disponible: {prod['stock']})")
        precio = float(it.precio_unitario if it.precio_unitario is not None else prod["precio_unidad"])
        costo_u = float(prod["costo"] if prod["costo"] is not None else (prod["precio_mayor"] or 0))
        sub = round(precio * it.cantidad, 2)
        total += sub
        costo_total += costo_u * it.cantidad
        lineas.append((prod, it.cantidad, precio, costo_u, sub))

    total = round(total, 2)
    base, igv = tributario.igv_incluido(total)
    regimen = tributario.regimen_actual()
    tipo_comp = (datos.tipo_comprobante or "BOLETA").upper()
    if tipo_comp not in ("BOLETA", "FACTURA"):
        raise HTTPException(400, "Tipo de comprobante no válido")
    if tipo_comp == "FACTURA":
        if regimen == "NRUS":
            raise HTTPException(400, "El NRUS no permite emitir facturas; use boleta de venta.")
        rol = (db.query_one("SELECT rol FROM usuarios WHERE usuario=?", (usuario,)) or {}).get("rol")
        if rol != "admin":
            raise HTTPException(403, "Solo un administrador puede emitir facturas")
    serie = "F001" if tipo_comp == "FACTURA" else "B001"
    numero = siguiente_numero(tipo_comp, serie)
    nombre_cliente = datos.cliente_nombre
    doc_cliente = datos.cliente_doc
    if cliente_id and not nombre_cliente:
        c = db.query_one("SELECT nombre, num_doc FROM clientes WHERE id=?", (cliente_id,))
        nombre_cliente = (c or {}).get("nombre") or "Cliente varios"
        doc_cliente = doc_cliente or (c or {}).get("num_doc")
    comp_id = db.execute(
        """INSERT INTO comprobantes (tipo,direccion,serie,numero,fecha_emision,cliente_id,
           contraparte_nombre,contraparte_doc,base_imponible,igv,total,estado,forma_pago,observacion)
           VALUES (?,'EMITIDO',?,?,?,?,?,?,?,?,?,'REGISTRADO',?,?)""",
        (tipo_comp, serie, numero, fecha, cliente_id, nombre_cliente, doc_cliente,
         base, igv, total, datos.forma_pago, datos.observacion))

    vid = db.execute(
        """INSERT INTO ventas (fecha,cliente_id,comprobante_id,canal,subtotal,igv,total,
           costo_total,utilidad,observacion) VALUES (?,?,?,?,?,?,?,?,?,?)""",
        (fecha, cliente_id, comp_id, datos.canal, base, igv, total,
         round(costo_total, 2), round(total - costo_total, 2), datos.observacion))

    for prod, cant, precio, costo_u, sub in lineas:
        db.execute(
            """INSERT INTO venta_items (venta_id,producto_id,descripcion,cantidad,
               precio_unitario,costo_unitario,subtotal) VALUES (?,?,?,?,?,?,?)""",
            (vid, prod["id"], prod["nombre"], cant, precio, costo_u, sub))
        db.execute("UPDATE productos SET stock=stock-?, actualizado_en=datetime('now','localtime') WHERE id=?",
                   (cant, prod["id"]))

    db.auditoria(usuario, "CREAR", "ventas", vid, f"Boleta {serie}-{numero} · S/ {total:.2f}")
    return {"id": vid, "comprobante_id": comp_id, "serie": serie, "numero": numero, "total": total}


@app.post("/api/ventas/{vid}/anular")
def anular_venta(vid: int, usuario: str = Depends(requiere_admin)):
    v = db.query_one("SELECT * FROM ventas WHERE id=?", (vid,))
    if not v:
        raise HTTPException(404, "Venta no encontrada")
    for it in db.query("SELECT * FROM venta_items WHERE venta_id=?", (vid,)):
        if it["producto_id"]:
            db.execute("UPDATE productos SET stock=stock+? WHERE id=?", (it["cantidad"], it["producto_id"]))
    db.execute("UPDATE ventas SET estado='ANULADA' WHERE id=?", (vid,))
    if v["comprobante_id"]:
        db.execute("UPDATE comprobantes SET estado='ANULADO' WHERE id=?", (v["comprobante_id"],))
    db.auditoria(usuario, "ANULAR", "ventas", vid)
    return {"ok": True}


# ---------------------------------------------------------------------------
# Compras
# ---------------------------------------------------------------------------
@app.get("/api/compras")
def listar_compras(periodo: str = "", page: int = 1, per: int = 20,
                   usuario: str = Depends(requiere_admin)):
    sql = """SELECT c.*, co.tipo, co.serie, co.numero, co.fecha_emision,
                    (SELECT COUNT(*) FROM adjuntos a WHERE a.comprobante_id=co.id) adjuntos,
                    (SELECT a.id FROM adjuntos a WHERE a.comprobante_id=co.id
                       AND a.mime LIKE 'image/%' ORDER BY a.id LIMIT 1) miniatura_id
             FROM compras c LEFT JOIN comprobantes co ON co.id=c.comprobante_id WHERE 1=1"""
    params: list[Any] = []
    if periodo:
        sql += " AND substr(c.fecha,1,7)=?"
        params.append(periodo)
    sql += " ORDER BY c.fecha DESC, c.id DESC"
    return paginar(db.query(sql, params), page, per)


@app.post("/api/compras")
def crear_compra(datos: CompraIn, usuario: str = Depends(requiere_admin)):
    fecha = datos.fecha or hoy()
    total = money(datos.total) if datos.total else money(sum(i.costo_unitario * i.cantidad for i in datos.items))
    base, igv = tributario.igv_incluido(total)
    existente = db.query_one(
        "SELECT id FROM comprobantes WHERE direccion='RECIBIDO' AND tipo=? AND serie=? AND numero=?",
        (datos.tipo, datos.serie, datos.numero))
    if existente:
        comp_id = existente["id"]
        db.execute("UPDATE comprobantes SET total=?,base_imponible=?,igv=?,fecha_emision=? WHERE id=?",
                   (total, base, igv, fecha, comp_id))
    else:
        comp_id = db.execute(
            """INSERT INTO comprobantes (tipo,direccion,serie,numero,fecha_emision,
               contraparte_nombre,total,base_imponible,igv,estado,forma_pago,observacion)
               VALUES (?,'RECIBIDO',?,?,?,?,?,?,?,'PAGADO',?,?)""",
            (datos.tipo, datos.serie, datos.numero, fecha, datos.proveedor, total, base, igv,
             datos.forma_pago, datos.observacion))

    cid = db.execute(
        """INSERT INTO compras (fecha,proveedor,comprobante_id,subtotal,igv,total,estado,observacion)
           VALUES (?,?,?,?,?,?,'PAGADA',?)""",
        (fecha, datos.proveedor, comp_id, base, igv, total, datos.observacion))

    for it in datos.items:
        prod = db.query_one("SELECT * FROM productos WHERE id=?", (it.producto_id,)) if it.producto_id else None
        desc = it.descripcion or (prod["nombre"] if prod else "Sin descripción")
        db.execute(
            """INSERT INTO compra_items (compra_id,producto_id,descripcion,cantidad,costo_unitario,subtotal)
               VALUES (?,?,?,?,?,?)""",
            (cid, it.producto_id, desc, it.cantidad, it.costo_unitario,
             round(it.costo_unitario * it.cantidad, 2)))
        if prod:
            db.execute(
                """UPDATE productos SET stock=stock+?, costo=?,
                   actualizado_en=datetime('now','localtime') WHERE id=?""",
                (it.cantidad, it.costo_unitario, prod["id"]))

    db.auditoria(usuario, "CREAR", "compras", cid, f"{datos.proveedor} · S/ {total:.2f}")
    return {"id": cid, "comprobante_id": comp_id, "total": total}


# ---------------------------------------------------------------------------
# Comprobantes y adjuntos
# ---------------------------------------------------------------------------
@app.get("/api/comprobantes")
def listar_comprobantes(direccion: str = "", tipo: str = "", q: str = "",
                        periodo: str = "", page: int = 1, per: int = 20,
                        usuario: str = Depends(requiere_admin)):
    sql = """SELECT co.*,
                    (SELECT COUNT(*) FROM adjuntos a WHERE a.comprobante_id=co.id) adjuntos,
                    (SELECT GROUP_CONCAT(a.nombre_original, ' · ') FROM adjuntos a WHERE a.comprobante_id=co.id) archivos
             FROM comprobantes co WHERE 1=1"""
    params: list[Any] = []
    if direccion:
        sql += " AND co.direccion=?"
        params.append(direccion)
    if tipo:
        sql += " AND co.tipo=?"
        params.append(tipo)
    if periodo:
        sql += " AND substr(co.fecha_emision,1,7)=?"
        params.append(periodo)
    if q:
        sql += " AND (co.contraparte_nombre LIKE ? OR co.numero LIKE ? OR co.serie LIKE ? OR co.contraparte_doc LIKE ?)"
        params += [f"%{q}%"] * 4
    sql += " ORDER BY co.fecha_emision DESC, co.id DESC"
    return paginar(db.query(sql, params), page, per)


@app.get("/api/comprobantes/{cid}")
def detalle_comprobante(cid: int, usuario: str = Depends(requiere_admin)):
    c = db.query_one("SELECT * FROM comprobantes WHERE id=?", (cid,))
    if not c:
        raise HTTPException(404, "Comprobante no encontrado")
    c["adjuntos"] = db.query("SELECT * FROM adjuntos WHERE comprobante_id=? ORDER BY id", (cid,))
    return c


@app.post("/api/comprobantes")
def crear_comprobante(datos: ComprobanteIn, usuario: str = Depends(requiere_admin)):
    if datos.direccion == "EMITIDO" and datos.tipo == "FACTURA" and tributario.regimen_actual() == "NRUS":
        raise HTTPException(400, "El NRUS no permite emitir facturas; use boleta de venta.")
    total = money(datos.total)
    base, igv = tributario.igv_incluido(total)
    try:
        cid = db.execute(
            """INSERT INTO comprobantes (tipo,direccion,serie,numero,fecha_emision,
               contraparte_nombre,contraparte_doc,base_imponible,igv,total,estado,forma_pago,observacion)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (datos.tipo, datos.direccion, datos.serie, datos.numero,
             datos.fecha_emision or hoy(), datos.contraparte_nombre, datos.contraparte_doc,
             base, igv, total, datos.estado, datos.forma_pago, datos.observacion))
    except sqlite3.IntegrityError:
        raise HTTPException(400, "Ese comprobante ya está registrado (dirección, tipo, serie y número)")
    db.auditoria(usuario, "CREAR", "comprobantes", cid, f"{datos.tipo} {datos.serie}-{datos.numero}")
    return {"id": cid}


@app.post("/api/comprobantes/{cid}/adjuntos")
async def subir_adjuntos(cid: int, archivos: list[UploadFile] = File(...),
                         usuario: str = Depends(requiere_admin)):
    if not db.query_one("SELECT id FROM comprobantes WHERE id=?", (cid,)):
        raise HTTPException(404, "Comprobante no encontrado")
    destino = UPLOADS / str(cid)
    destino.mkdir(parents=True, exist_ok=True)
    guardados = []
    for archivo in archivos:
        ext = Path(archivo.filename or "").suffix.lower()
        if ext not in EXT_PERMITIDAS:
            raise HTTPException(400, f"Formato no permitido: {ext}. Use PDF, XML, JPG, PNG o WEBP.")
        contenido = await archivo.read()
        if len(contenido) > MAX_BYTES:
            raise HTTPException(400, f"El archivo {archivo.filename} supera los 10 MB.")
        nombre = f"{secrets.token_hex(8)}{ext}"
        (destino / nombre).write_bytes(contenido)
        sha = hashlib.sha256(contenido).hexdigest()
        aid = db.execute(
            """INSERT INTO adjuntos (comprobante_id,nombre_original,nombre_almacenado,mime,tamano,hash_sha256)
               VALUES (?,?,?,?,?,?)""",
            (cid, archivo.filename, nombre,
             archivo.content_type or mimetypes.guess_type(archivo.filename or "")[0],
             len(contenido), sha))
        guardados.append({"id": aid, "nombre": archivo.filename, "tamano": len(contenido)})
    db.auditoria(usuario, "ADJUNTAR", "comprobantes", cid, f"{len(guardados)} archivo(s)")
    return {"adjuntos": guardados}


@app.get("/api/adjuntos/{aid}")
def descargar_adjunto(aid: int, usuario: str = Depends(requiere_admin)):
    a = db.query_one("SELECT * FROM adjuntos WHERE id=?", (aid,))
    if not a:
        raise HTTPException(404, "Adjunto no encontrado")
    ruta = UPLOADS / str(a["comprobante_id"]) / a["nombre_almacenado"]
    if not ruta.exists():
        raise HTTPException(404, "El archivo ya no está en el servidor")
    return FileResponse(ruta, media_type=a["mime"] or "application/octet-stream",
                        filename=a["nombre_original"])


@app.delete("/api/adjuntos/{aid}")
def borrar_adjunto(aid: int, usuario: str = Depends(requiere_admin)):
    a = db.query_one("SELECT * FROM adjuntos WHERE id=?", (aid,))
    if not a:
        raise HTTPException(404, "Adjunto no encontrado")
    ruta = UPLOADS / str(a["comprobante_id"]) / a["nombre_almacenado"]
    if ruta.exists():
        ruta.unlink()
    db.execute("DELETE FROM adjuntos WHERE id=?", (aid,))
    db.auditoria(usuario, "ELIMINAR", "adjuntos", aid, a["nombre_original"])
    return {"ok": True}


# ---------------------------------------------------------------------------
# Envíos
# ---------------------------------------------------------------------------
@app.get("/api/productos/{pid}")
def obtener_producto(pid: int, usuario: str = Depends(usuario_actual)):
    p = db.query_one(
        """SELECT p.*, c.nombre AS categoria,
                  ROUND(COALESCE(p.precio_unidad,0)-COALESCE(p.precio_mayor,0),2) margen
           FROM productos p LEFT JOIN categorias c ON c.id=p.categoria_id WHERE p.id=?""", (pid,))
    if not p:
        raise HTTPException(404, "Producto no encontrado")
    if rol_usuario(usuario) != "admin":
        for campo in ("costo", "margen"):
            p.pop(campo, None)
    return p


@app.get("/api/agencias")
def agencias(q: str = "", limite: int = 600, usuario: str = Depends(requiere_admin)):
    return envios.buscar_agencias(q, min(max(1, limite), 600))


@app.get("/api/envios/tipos")
def tipos_envio(usuario: str = Depends(requiere_admin)):
    return [{"id": k, **v} for k, v in envios.TIPOS.items()]


@app.post("/api/envios/cotizar")
def cotizar(datos: CotizarIn, usuario: str = Depends(requiere_admin)):
    return envios.cotizar(datos.origen_id, datos.destino_id, datos.modo, datos.tipo_paquete,
                          datos.peso, datos.largo, datos.ancho, datos.alto, datos.bultos)


@app.get("/api/envios")
def listar_envios(periodo: str = "", page: int = 1, per: int = 20,
                  usuario: str = Depends(requiere_admin)):
    sql = """SELECT e.*, o.zona origen, d.zona destino, d.departamento
             FROM envios e
             LEFT JOIN agencias o ON o.id=e.origen_id
             LEFT JOIN agencias d ON d.id=e.destino_id WHERE 1=1"""
    params: list[Any] = []
    if periodo:
        sql += " AND substr(e.fecha,1,7)=?"
        params.append(periodo)
    sql += " ORDER BY e.fecha DESC, e.id DESC"
    return paginar(db.query(sql, params), page, per)


@app.post("/api/envios")
def registrar_envio(datos: EnvioIn, usuario: str = Depends(requiere_admin)):
    r = envios.cotizar(datos.origen_id, datos.destino_id, datos.modo, datos.tipo_paquete,
                       datos.peso, datos.largo, datos.ancho, datos.alto, datos.bultos)
    eid = db.execute(
        """INSERT INTO envios (venta_id,fecha,origen_id,destino_id,modo,tipo_paquete,
           peso_kg,largo_cm,ancho_cm,alto_cm,bultos,costo,estado,guia,observacion)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (datos.venta_id, datos.fecha or hoy(), datos.origen_id, datos.destino_id,
         datos.modo, datos.tipo_paquete, datos.peso, datos.largo, datos.ancho,
         datos.alto, datos.bultos, r["total"], datos.estado, datos.guia, datos.observacion))
    db.auditoria(usuario, "CREAR", "envios", eid,
                 f"{r['destino']['zona']} · S/ {r['total']:.2f}")
    return {"id": eid, "cotizacion": r}


@app.put("/api/envios/{eid}/estado")
def estado_envio(eid: int, estado: str = Query(...), usuario: str = Depends(requiere_admin)):
    db.execute("UPDATE envios SET estado=? WHERE id=?", (estado, eid))
    db.auditoria(usuario, "ACTUALIZAR", "envios", eid, estado)
    return {"ok": True}


@app.put("/api/envios/{eid}/guia")
def guia_envio(eid: int, guia: str = Query(...), usuario: str = Depends(requiere_admin)):
    db.execute("UPDATE envios SET guia=?, estado=CASE WHEN estado='REGISTRADO' THEN 'EN_RUTA' ELSE estado END WHERE id=?",
               (guia, eid))
    db.auditoria(usuario, "ACTUALIZAR", "envios", eid, f"guía {guia}")
    return {"ok": True}


# ---------------------------------------------------------------------------
# Tributario
# ---------------------------------------------------------------------------
@app.get("/api/tributario")
def tributario_resumen(periodo: str = "", usuario: str = Depends(requiere_admin)):
    return tributario.resumen_periodo(periodo or periodo_actual())


@app.get("/api/tributario/regimenes")
def tributario_regimenes(usuario: str = Depends(requiere_admin)):
    return tributario.lista_regimenes()


@app.post("/api/tributario/regimen")
def tributario_cambiar_regimen(datos: RegimenIn, usuario: str = Depends(requiere_admin)):
    try:
        return tributario.cambiar_regimen(datos.regimen, usuario)
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@app.get("/api/tributario/calendario")
def tributario_calendario(anio: int | None = None, usuario: str = Depends(requiere_admin)):
    return tributario.calendario(anio)


@app.post("/api/tributario/declarar")
def declarar(datos: DeclaracionIn, usuario: str = Depends(requiere_admin)):
    return tributario.registrar_declaracion(datos.periodo, datos.estado,
                                            datos.fecha_pago, datos.constancia, usuario)


@app.get("/api/tributario/declaraciones")
def declaraciones(usuario: str = Depends(requiere_admin)):
    return db.query("SELECT * FROM declaraciones ORDER BY periodo DESC")


# ---------------------------------------------------------------------------
# Reportes
# ---------------------------------------------------------------------------
def _rango(desde: str, hasta: str) -> tuple[str, str]:
    hoy_ = date.today()
    hasta = hasta or hoy_.isoformat()
    desde = desde or (hoy_.replace(day=1) - timedelta(days=150)).isoformat()
    return desde, hasta


@app.get("/api/reportes")
def reportes(desde: str = "", hasta: str = "", usuario: str = Depends(requiere_admin)):
    desde, hasta = _rango(desde, hasta)
    ventas = db.query(
        """SELECT substr(v.fecha,1,7) periodo, COUNT(*) operaciones,
                  ROUND(SUM(v.total),2) total, ROUND(SUM(v.costo_total),2) costo,
                  ROUND(SUM(v.utilidad),2) utilidad
           FROM ventas v WHERE v.estado='CONFIRMADA' AND v.fecha BETWEEN ? AND ?
           GROUP BY substr(v.fecha,1,7) ORDER BY periodo""", (desde, hasta))
    compras = db.query(
        """SELECT substr(fecha,1,7) periodo, ROUND(SUM(total),2) total
           FROM compras WHERE estado<>'ANULADA' AND fecha BETWEEN ? AND ?
           GROUP BY substr(fecha,1,7) ORDER BY periodo""", (desde, hasta))
    top_productos = db.query(
        """SELECT vi.descripcion producto, p.marca, SUM(vi.cantidad) unidades,
                  ROUND(SUM(vi.subtotal),2) total,
                  ROUND(SUM(vi.subtotal - vi.costo_unitario*vi.cantidad),2) utilidad
           FROM venta_items vi JOIN ventas v ON v.id=vi.venta_id
           LEFT JOIN productos p ON p.id=vi.producto_id
           WHERE v.estado='CONFIRMADA' AND v.fecha BETWEEN ? AND ?
           GROUP BY vi.producto_id, vi.descripcion ORDER BY total DESC LIMIT 12""", (desde, hasta))
    top_categorias = db.query(
        """SELECT COALESCE(c.nombre,'Sin categoría') categoria, SUM(vi.cantidad) unidades,
                  ROUND(SUM(vi.subtotal),2) total
           FROM venta_items vi JOIN ventas v ON v.id=vi.venta_id
           LEFT JOIN productos p ON p.id=vi.producto_id
           LEFT JOIN categorias c ON c.id=p.categoria_id
           WHERE v.estado='CONFIRMADA' AND v.fecha BETWEEN ? AND ?
           GROUP BY c.nombre ORDER BY total DESC LIMIT 10""", (desde, hasta))
    proveedores = db.query(
        """SELECT proveedor, COUNT(*) operaciones, ROUND(SUM(total),2) total
           FROM compras WHERE estado<>'ANULADA' AND fecha BETWEEN ? AND ?
           GROUP BY proveedor ORDER BY total DESC""", (desde, hasta))
    canales = db.query(
        """SELECT canal, COUNT(*) operaciones, ROUND(SUM(total),2) total
           FROM ventas WHERE estado='CONFIRMADA' AND fecha BETWEEN ? AND ?
           GROUP BY canal ORDER BY total DESC""", (desde, hasta))
    igv = db.query_one(
        """SELECT (SELECT COALESCE(SUM(igv),0) FROM ventas WHERE estado='CONFIRMADA' AND fecha BETWEEN ? AND ?) igv_ventas,
                  (SELECT COALESCE(SUM(igv),0) FROM compras WHERE estado<>'ANULADA' AND fecha BETWEEN ? AND ?) igv_compras""",
        (desde, hasta, desde, hasta))
    return {"desde": desde, "hasta": hasta, "ventas": ventas, "compras": compras,
            "top_productos": top_productos, "top_categorias": top_categorias,
            "proveedores": proveedores, "canales": canales, "igv": igv}


TABLAS_EXPORT = {
    "ventas": """SELECT v.id, v.fecha, cl.nombre cliente, v.canal, co.tipo, co.serie, co.numero,
                        v.subtotal, v.igv, v.total, v.costo_total, v.utilidad, v.estado
                 FROM ventas v LEFT JOIN clientes cl ON cl.id=v.cliente_id
                 LEFT JOIN comprobantes co ON co.id=v.comprobante_id ORDER BY v.fecha""",
    "compras": """SELECT c.id, c.fecha, c.proveedor, co.tipo, co.serie, co.numero,
                         c.subtotal, c.igv, c.total, c.estado
                  FROM compras c LEFT JOIN comprobantes co ON co.id=c.comprobante_id ORDER BY c.fecha""",
    "comprobantes": "SELECT * FROM comprobantes ORDER BY fecha_emision",
    "productos": """SELECT p.codigo, p.nombre, p.marca, c.nombre categoria, p.precio_unidad,
                           p.precio_mayor, p.costo, p.stock, p.activo
                    FROM productos p LEFT JOIN categorias c ON c.id=p.categoria_id ORDER BY p.nombre""",
    "envios": "SELECT * FROM envios ORDER BY fecha",
    "declaraciones": "SELECT * FROM declaraciones ORDER BY periodo",
    "clientes": "SELECT * FROM clientes ORDER BY nombre",
}


@app.get("/api/reportes/export")
def exportar(tabla: str = Query(...), usuario: str = Depends(requiere_admin)):
    if tabla not in TABLAS_EXPORT:
        raise HTTPException(400, "Tabla no permitida")
    filas = db.query(TABLAS_EXPORT[tabla])
    buf = io.StringIO()
    if filas:
        w = csv.DictWriter(buf, fieldnames=list(filas[0].keys()), delimiter=";")
        w.writeheader()
        w.writerows(filas)
    contenido = "\ufeff" + buf.getvalue()
    return Response(content=contenido, media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="techvibe_{tabla}.csv"'})


@app.get("/api/auditoria")
def auditoria(limite: int = 50, usuario: str = Depends(requiere_admin)):
    return db.query("SELECT * FROM auditoria ORDER BY id DESC LIMIT ?", (min(limite, 500),))


# ---------------------------------------------------------------------------
# Salud y estáticos
# ---------------------------------------------------------------------------
@app.get("/api/salud")
def salud():
    return {
        "estado": "ok",
        "version": "1.0.0",
        "fecha": datetime.now().isoformat(timespec="seconds"),
        "productos": db.scalar("SELECT COUNT(*) FROM productos"),
        "comprobantes": db.scalar("SELECT COUNT(*) FROM comprobantes"),
    }


app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
