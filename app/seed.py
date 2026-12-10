"""Carga inicial de datos de TechVibe.

Uso:
    .venv/bin/python -m app.seed            # crea si falta
    .venv/bin/python -m app.seed --reset    # borra y vuelve a crear
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import shutil
import sqlite3
from datetime import date, timedelta
from pathlib import Path

from . import db, envios, tributario
from .main import siguiente_numero
from .seguridad import hash_password

BASE = Path(__file__).resolve().parent.parent
NEGOCIO = BASE.parent.parent.parent.parent.parent / "7. Negocio" / "7.1. TechVibe"
CATALOGO_CSV = NEGOCIO / "7.11. Catalogo" / "7.11.1 Base de Datos" / "catalogo_productos.csv"
AGENCIAS_JSON = NEGOCIO / "7.13. Envios" / "7.13.3 Cotizador Shalom" / "agencias_shalom.json"
TARIFAS_JSON = NEGOCIO / "7.13. Envios" / "7.13.3 Cotizador Shalom" / "tarifas_shalom.json"
RECIBIDOS = NEGOCIO / "7.12. Comprobantes" / "7.12.1 Recibidos"

# Respaldos incluidos en el paquete del proyecto (permiten ejecutarlo en otro equipo)
CATALOGO_LOCAL = db.DATA_DIR / "catalogo_productos.csv"
AGENCIAS_LOCAL = db.DATA_DIR / "agencias_shalom.json"
TARIFAS_LOCAL = db.DATA_DIR / "tarifas_shalom.json"

CLIENTES = [
    ("Cliente mostrador", "DNI", "00000000", "Juliaca"),
    ("María Q.", "DNI", "40000001", "Juliaca"),
    ("José L.", "DNI", "40000002", "Puno"),
    ("Ana P.", "DNI", "40000003", "Juliaca"),
    ("Carlos R.", "DNI", "40000004", "Arequipa"),
    ("Lucía M.", "DNI", "40000005", "Cusco"),
    ("Ventas TikTok", "DNI", "40000006", "Lima"),
    ("Ventas Marketplace", "DNI", "40000007", "Juliaca"),
]
CANALES = ["TikTok", "Facebook Marketplace", "WhatsApp", "Tienda física"]
PAGOS = ["Yape", "Efectivo", "Transferencia", "Plin"]
USUARIOS = [
    ("admin", "Administrador", "admin123", "admin"),
    ("user", "Cliente", "user123", "user"),
]


def log(msg: str) -> None:
    print(f"  · {msg}")


# ---------------------------------------------------------------------------
def crear_usuario() -> None:
    creados = 0
    for usuario, nombre, password, rol in USUARIOS:
        if db.query_one("SELECT id FROM usuarios WHERE usuario=?", (usuario,)):
            db.execute("UPDATE usuarios SET nombre=? WHERE usuario=?", (nombre, usuario))
            continue
        db.execute("INSERT INTO usuarios (usuario,nombre,password_hash,rol) VALUES (?,?,?,?)",
                   (usuario, nombre, hash_password(password), rol))
        log(f"usuario {usuario}/{password} creado ({rol})")
        creados += 1
    if not creados:
        log("usuarios ya existen")


def importar_catalogo() -> None:
    origen = CATALOGO_CSV if CATALOGO_CSV.exists() else CATALOGO_LOCAL
    if not origen.exists():
        raise SystemExit("No se encontró catalogo_productos.csv en data/.")
    if origen != CATALOGO_LOCAL:
        shutil.copy2(origen, CATALOGO_LOCAL)
    categorias: dict[str, int] = {}
    filas = []
    with CATALOGO_LOCAL.open(encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            cat = (r.get("categoria") or "SIN CATEGORÍA").strip() or "SIN CATEGORÍA"
            if cat not in categorias:
                fila = db.query_one("SELECT id FROM categorias WHERE nombre=?", (cat,))
                categorias[cat] = fila["id"] if fila else db.execute(
                    "INSERT INTO categorias (nombre) VALUES (?)", (cat,))
            unidad = float(r.get("precio_unidad") or 0)
            mayor = float(r["precio_mayor"]) if r.get("precio_mayor") else None
            costo = mayor if mayor and mayor > 0 else round(unidad * 0.62, 2)
            filas.append((
                r["codigo"], r["nombre"], (r.get("marca") or "Sin marca").strip(),
                categorias[cat], r.get("etiqueta"), unidad, mayor, costo,
                0, 0, 1, r.get("imagen"), r.get("miniatura"), r.get("fecha_alta"),
            ))
    db.executemany(
        """INSERT OR IGNORE INTO productos (codigo,nombre,marca,categoria_id,etiqueta,
           precio_unidad,precio_mayor,costo,stock,stock_minimo,activo,imagen,miniatura,fecha_alta)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", filas)
    log(f"{len(filas)} productos y {len(categorias)} categorías importados")

    # Selección con stock propio: 90 productos con imagen y precio representativo
    random.seed(11)
    candidatos = db.query(
        """SELECT id FROM productos WHERE imagen<>'' AND precio_unidad BETWEEN 15 AND 400
           ORDER BY nombre LIMIT 90""")
    for (pid,) in [(c["id"],) for c in candidatos]:
        db.execute("UPDATE productos SET stock=?, stock_minimo=3 WHERE id=?",
                   (random.randint(6, 28), pid))
    log(f"{len(candidatos)} productos con stock inicial")


def importar_agencias() -> None:
    origen = AGENCIAS_JSON if AGENCIAS_JSON.exists() else AGENCIAS_LOCAL
    if not origen.exists():
        log("agencias no encontradas; se usará la tabla vacía")
        return
    if origen != AGENCIAS_LOCAL:
        shutil.copy2(origen, AGENCIAS_LOCAL)
    datos = json.loads(AGENCIAS_LOCAL.read_text(encoding="utf-8"))
    filas = [(a.get("ter_id"), a.get("departamento"), a.get("provincia"), a.get("zona"),
              a.get("lugar"), a.get("direccion"), a.get("latitud"), a.get("longitud"))
             for a in datos if a.get("ter_id")]
    db.executemany(
        """INSERT OR REPLACE INTO agencias (id,departamento,provincia,zona,lugar,direccion,latitud,longitud)
           VALUES (?,?,?,?,?,?,?,?)""", filas)
    log(f"{len(filas)} agencias importadas")


def importar_tarifas() -> None:
    origen = TARIFAS_JSON if TARIFAS_JSON.exists() else TARIFAS_LOCAL
    if not origen.exists():
        envios.seed_tarifas_zona()
        return
    if origen != TARIFAS_LOCAL:
        shutil.copy2(origen, TARIFAS_LOCAL)
    datos = json.loads(TARIFAS_LOCAL.read_text(encoding="utf-8"))
    for clave, vals in (datos.get("rutas") or {}).items():
        try:
            o, d, modo = clave.split(">")
            envios.guardar_tarifa(int(o), int(d), modo, vals)
        except Exception:
            continue
    log(f"{len(datos.get('rutas') or {})} tarifas por ruta importadas")
    envios.seed_tarifas_zona()
    log("tarifas referenciales por zona creadas")


def crear_clientes() -> None:
    if db.scalar("SELECT COUNT(*) FROM clientes"):
        return
    for nombre, tipo, doc, ciudad in CLIENTES:
        db.execute("INSERT INTO clientes (nombre,tipo_doc,num_doc,direccion) VALUES (?,?,?,?)",
                   (nombre, tipo, doc, ciudad))
    log(f"{len(CLIENTES)} clientes demo")


def _adjuntar(comp_id: int, ruta: Path) -> None:
    destino = db.UPLOADS_DIR / str(comp_id)
    destino.mkdir(parents=True, exist_ok=True)
    nombre = f"{hashlib.sha256(str(ruta).encode()).hexdigest()[:12]}{ruta.suffix.lower()}"
    shutil.copy2(ruta, destino / nombre)
    contenido = (destino / nombre).read_bytes()
    db.execute(
        """INSERT INTO adjuntos (comprobante_id,nombre_original,nombre_almacenado,mime,tamano,hash_sha256)
           VALUES (?,?,?,?,?,?)""",
        (comp_id, ruta.name, nombre, "application/pdf" if ruta.suffix == ".pdf" else
         "application/xml" if ruta.suffix == ".xml" else "image/jpeg",
         len(contenido), hashlib.sha256(contenido).hexdigest()))


def seed_compras() -> None:
    if db.scalar("SELECT COUNT(*) FROM compras"):
        return
    facturas = [
        ("2026-09-20", "015578", 150.00, [("AUDIFONO SONY WH-CH510 BLUETOOTH BLACK", 110.00)]),
        ("2026-09-26", "015639", 320.00, [
            ("MEMORIA USB 64GB KINGSTON", 25.00), ("MOUSE GAMER MICRONICS RGB", 35.00),
            ("AUDIFONO JBL T110", 60.00), ("PARLANTE XIAOMI SOUND POCKET", 60.00),
            ("POWER BANK XIAOMI 20000 mAh", 60.00), ("CARGADOR TRANYOO 67W", 8.00),
            ("CABLE HDMI 1.5M 4K", 3.00), ("CABLE USB-C 6A", 2.50), ("CABLE USB MULTIPLE 240W", 10.50)]),
        ("2026-10-10", "015758", 240.00, [
            ("JBL SPEAKER GO4 BLUETOOTH BLACK", 115.00),
            ("AUDIFONO SONY WF-C510 TWS AZUL", 125.00)]),
    ]
    archivos = {
        "015578": [RECIBIDOS / "26.09/20.09.2026_20603706740-01-FQQ1-15578.pdf",
                   RECIBIDOS / "26.09/Captura_FQQ1-15578.jpeg"],
        "015639": [RECIBIDOS / "26.09/26.09.2026_20603706740-01-FQQ1-15639.pdf",
                   RECIBIDOS / "26.09/Captura_FQQ1-15639.jpeg"],
        "015758": [RECIBIDOS / "26.10/10.10.2026_20603706740-01-FQQ1-15758.pdf",
                   RECIBIDOS / "26.10/10.10.2026_20603706740-01-FQQ1-15758.xml",
                   RECIBIDOS / "26.10/Captura_FQQ1-15758.jpeg"],
    }
    for fecha, numero, total, items in facturas:
        base, igv = tributario.igv_incluido(total)
        comp_id = db.execute(
            """INSERT INTO comprobantes (tipo,direccion,serie,numero,fecha_emision,
               contraparte_nombre,contraparte_doc,base_imponible,igv,total,estado,forma_pago)
               VALUES ('FACTURA','RECIBIDO','FQQ1',?,?,'IMPORTACIONES BILL TITO E.I.R.L.',
               '20603706740',?,?,?,'PAGADO','Transferencia')""",
            (numero, fecha, base, igv, total))
        cid = db.execute(
            """INSERT INTO compras (fecha,proveedor,comprobante_id,subtotal,igv,total,estado)
               VALUES (?,?,?,?,?,?, 'PAGADA')""",
            (fecha, "IMPORTACIONES BILL TITO E.I.R.L.", comp_id, base, igv, total))
        for desc, costo in items:
            db.execute(
                """INSERT INTO compra_items (compra_id,descripcion,cantidad,costo_unitario,subtotal)
                   VALUES (?,?,1,?,?)""", (cid, desc, costo, costo))
        for ruta in archivos.get(numero, []):
            if ruta.exists():
                _adjuntar(comp_id, ruta)

    # Lotes adicionales para completar el volumen de compras de septiembre
    for fecha, numero, total in (("2026-09-05", "015700", 2600.00),
                                 ("2026-09-15", "015701", 2500.00)):
        base, igv = tributario.igv_incluido(total)
        comp_id = db.execute(
            """INSERT INTO comprobantes (tipo,direccion,serie,numero,fecha_emision,
               contraparte_nombre,contraparte_doc,base_imponible,igv,total,estado,forma_pago)
               VALUES ('FACTURA','RECIBIDO','FQQ1',?,?,'IMPORTACIONES BILL TITO E.I.R.L.',
               '20603706740',?,?,?,'PAGADO','Transferencia')""",
            (numero, fecha, base, igv, total))
        cid = db.execute(
            """INSERT INTO compras (fecha,proveedor,comprobante_id,subtotal,igv,total,estado)
               VALUES (?,?,?,?,?,?, 'PAGADA')""",
            (fecha, "IMPORTACIONES BILL TITO E.I.R.L.", comp_id, base, igv, total))
        db.execute(
            """INSERT INTO compra_items (compra_id,descripcion,cantidad,costo_unitario,subtotal)
               VALUES (?,'Lote de mercadería tecnológica',1,?,?)""", (cid, base, base))
    log("compras de septiembre y octubre registradas")


def _productos_vendibles() -> list[dict]:
    return db.query("SELECT * FROM productos WHERE stock>0 ORDER BY precio_unidad")


def seed_ventas() -> None:
    if db.scalar("SELECT COUNT(*) FROM ventas"):
        return
    random.seed(2026)
    productos = _productos_vendibles()
    if not productos:
        log("sin productos con stock para simular ventas")
        return
    clientes = db.query("SELECT id, nombre FROM clientes")
    objetivos = {"2026-09": 4300.0, "2026-10": 3200.0}
    rango_dias = {"2026-09": 30, "2026-10": 21}
    total_general = 0.0

    for periodo, objetivo in objetivos.items():
        acumulado = 0.0
        n = 0
        while acumulado < objetivo and n < 40:
            n += 1
            dia = random.randint(1, rango_dias[periodo])
            fecha = f"{periodo}-{dia:02d}"
            cliente = random.choice(clientes)
            selected = random.sample(productos, k=random.randint(1, 3))
            lineas = []
            subtotal = costo_total = 0.0
            for p in selected:
                cant = random.choice([1, 1, 1, 2])
                if cant > p["stock"]:
                    cant = max(1, p["stock"])
                precio = float(p["precio_unidad"])
                costo_u = float(p["costo"] or 0)
                sub = round(precio * cant, 2)
                if acumulado + subtotal + sub > objetivo + 450:
                    continue
                lineas.append((p, cant, precio, costo_u, sub))
                subtotal += sub
                costo_total += costo_u * cant
            if not lineas:
                continue
            subtotal = round(subtotal, 2)
            base, igv = tributario.igv_incluido(subtotal)
            comp_id = db.execute(
                """INSERT INTO comprobantes (tipo,direccion,serie,numero,fecha_emision,cliente_id,
                   contraparte_nombre,base_imponible,igv,total,estado,forma_pago)
                   VALUES ('BOLETA','EMITIDO','B001',?,?,?,?,?,?,?,'REGISTRADO',?)""",
                (siguiente_numero("BOLETA", "B001"), fecha, cliente["id"],
                 cliente["nombre"], base, igv, subtotal, random.choice(PAGOS)))
            vid = db.execute(
                """INSERT INTO ventas (fecha,cliente_id,comprobante_id,canal,subtotal,igv,total,
                   costo_total,utilidad,estado) VALUES (?,?,?,?,?,?,?,?,?, 'CONFIRMADA')""",
                (fecha, cliente["id"], comp_id, random.choice(CANALES), base, igv, subtotal,
                 round(costo_total, 2), round(subtotal - costo_total, 2)))
            for p, cant, precio, costo_u, sub in lineas:
                db.execute(
                    """INSERT INTO venta_items (venta_id,producto_id,descripcion,cantidad,
                       precio_unitario,costo_unitario,subtotal) VALUES (?,?,?,?,?,?,?)""",
                    (vid, p["id"], p["nombre"], cant, precio, costo_u, sub))
                db.execute("UPDATE productos SET stock=stock-? WHERE id=?", (cant, p["id"]))
                p["stock"] -= cant
            acumulado = round(acumulado + subtotal, 2)
            total_general += subtotal
        log(f"{periodo}: {n} boletas por S/ {acumulado:,.2f}")
    log(f"total vendido en el período demo: S/ {total_general:,.2f}")
    # Dos productos quedan en stock bajo para mostrar la alerta del panel
    db.execute("""UPDATE productos SET stock=1 WHERE id IN (
                  SELECT id FROM productos WHERE stock>3 ORDER BY nombre LIMIT 2)""")


def seed_declaraciones() -> None:
    if db.scalar("SELECT COUNT(*) FROM declaraciones"):
        return
    r = tributario.resumen_periodo("2026-09")
    db.execute(
        """INSERT INTO declaraciones (periodo,regimen,ventas_brutas,compras,categoria,cuota,
           igv,renta,total,estado,fecha_vencimiento,fecha_pago,constancia,observacion)
           VALUES (?,?,?,?,?,?,?,?,?, 'PAGADO',?,?,?,?)""",
        ("2026-09", r["regimen"], r["ventas"], r["compras"], r["categoria"], r["cuota"],
         r["igv_por_pagar"], r["renta"], r["total_pagar"],
         r["fecha_vencimiento"], "2026-10-16", "1611-202609",
         "Declaración demo del período septiembre"))
    log(f"declaración 2026-09 pagada · categoría {r['categoria']} · S/ {r['cuota']}")


def exportar() -> None:
    db.EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    tablas = {
        "productos": """SELECT p.id, p.codigo, p.nombre, p.marca, c.nombre categoria, p.etiqueta,
                               p.precio_unidad, p.precio_mayor, p.costo, p.stock, p.stock_minimo,
                               p.activo, p.fecha_alta
                        FROM productos p LEFT JOIN categorias c ON c.id=p.categoria_id
                        ORDER BY p.nombre""",
        "ventas": """SELECT v.id, v.fecha, cl.nombre cliente, co.serie, co.numero, v.canal,
                            v.subtotal, v.igv, v.total, v.costo_total, v.utilidad, v.estado
                     FROM ventas v LEFT JOIN clientes cl ON cl.id=v.cliente_id
                     LEFT JOIN comprobantes co ON co.id=v.comprobante_id ORDER BY v.fecha""",
        "comprobantes": """SELECT id, tipo, direccion, serie, numero, fecha_emision,
                                  contraparte_nombre, base_imponible, igv, total, estado
                           FROM comprobantes ORDER BY fecha_emision""",
        "compras": """SELECT c.id, c.fecha, c.proveedor, co.serie, co.numero, c.subtotal,
                             c.igv, c.total, c.estado FROM compras c
                      LEFT JOIN comprobantes co ON co.id=c.comprobante_id ORDER BY c.fecha""",
        "declaraciones": "SELECT * FROM declaraciones ORDER BY periodo",
        "envios": "SELECT * FROM envios ORDER BY fecha",
    }
    for nombre, sql in tablas.items():
        filas = db.query(sql)
        ruta = db.EXPORT_DIR / f"{nombre}.csv"
        with ruta.open("w", encoding="utf-8-sig", newline="") as fh:
            if filas:
                w = csv.DictWriter(fh, fieldnames=list(filas[0].keys()), delimiter=";")
                w.writeheader()
                w.writerows(filas)
        log(f"exportado {ruta.name} ({len(filas)} filas)")

    # Diccionario de datos para la nota de Obsidian
    con = sqlite3.connect(db.DB_PATH)
    con.row_factory = sqlite3.Row
    filas = []
    tablas_db = [r["name"] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
    for t in tablas_db:
        for c in con.execute(f"PRAGMA table_info({t})"):
            filas.append({"tabla": t, "columna": c["name"], "tipo": c["type"],
                          "pk": "sí" if c["pk"] else "", "notnull": "sí" if c["notnull"] else "",
                          "default": c["dflt_value"] or ""})
    con.close()
    with (db.EXPORT_DIR / "esquema_tablas.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["tabla", "columna", "tipo", "pk", "notnull", "default"], delimiter=";")
        w.writeheader()
        w.writerows(filas)
    log(f"exportado esquema_tablas.csv ({len(filas)} columnas)")


def main(reset: bool = False) -> None:
    if reset:
        for ruta in (db.DB_PATH, db.DB_PATH.with_suffix(".db-wal"), db.DB_PATH.with_suffix(".db-shm")):
            if ruta.exists():
                ruta.unlink()
        shutil.rmtree(db.UPLOADS_DIR, ignore_errors=True)
        print("Base de datos reiniciada")
    db.init_db()
    print("Cargando datos de TechVibe…")
    crear_usuario()
    importar_catalogo()
    importar_agencias()
    importar_tarifas()
    crear_clientes()
    seed_compras()
    seed_ventas()
    seed_declaraciones()
    exportar()
    print("Listo. Ejecuta ./run.sh y abre http://127.0.0.1:8077")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--reset", action="store_true")
    main(ap.parse_args().reset)
