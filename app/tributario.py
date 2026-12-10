"""Regímenes tributarios peruanos: NRUS, RER, RMT y Régimen General.

Los cálculos son **estimaciones referenciales** para el panel de control.
No sustituyen la declaración oficial de SUNAT ni la revisión de un contador.

  * NRUS: cuota fija S/ 20 o S/ 50, límites S/ 8 000/mes y S/ 96 000/año.
  * RER: IGV 18% + Renta 1.5% de ingresos netos; límite S/ 525 000/año.
  * RMT: IGV 18% + pago a cuenta de Renta; límite 1 700 UIT/año.
  * General: IGV 18% + pago a cuenta de Renta; sin límite de ingresos.
"""
from __future__ import annotations

from calendar import monthrange
from datetime import date, timedelta

from . import db

IGV = 0.18
LIMITE_MENSUAL = 8000.0
LIMITE_ANUAL = 96000.0
UMBRAL_CATEGORIA = 5000.0
CUOTA_1 = 20.0
CUOTA_2 = 50.0
RUC_NEGOCIO = "10724561191"  # dato público del negocio (persona natural)
UIT = 5350.0               # UIT referencial; ajústala con tu contador
LIMITE_RER = 525000.0
LIMITE_RMT = 1700 * UIT

REGIMENES: dict[str, dict] = {
    "NRUS": {
        "codigo": "NRUS", "nombre": "Nuevo RUS", "corto": "NRUS",
        "descripcion": "Cuota fija mensual. Sin IGV ni Renta separados. No permite emitir facturas.",
        "limite_anual": LIMITE_ANUAL, "limite_mensual": LIMITE_MENSUAL,
        "emite_factura": False, "declara_igv": False,
        "tasa_renta": 0.0, "notas": [
            "Cuota de S/ 20 hasta S/ 5 000 y S/ 50 de S/ 5 001 a S/ 8 000.",
            "La categoría se determina por el mayor entre ventas y compras del mes.",
            "No se declara IGV: el IGV del panel es solo referencial.",
            "No se pueden emitir facturas; sí boletas y tickets.",
        ],
    },
    "RER": {
        "codigo": "RER", "nombre": "Régimen Especial de Renta", "corto": "RER",
        "descripcion": "IGV mensual y Renta de 1.5% de los ingresos netos. Permite facturas.",
        "limite_anual": LIMITE_RER, "limite_mensual": None,
        "emite_factura": True, "declara_igv": True,
        "tasa_renta": 0.015, "notas": [
            "Renta mensual: 1.5% de los ingresos netos (sin IGV).",
            "IGV: débito fiscal de ventas menos crédito fiscal de compras.",
            "Límite de ingresos netos: S/ 525 000 al año.",
            "Declaración mensual PDT 621; no lleva libros contables completos.",
        ],
    },
    "RMT": {
        "codigo": "RMT", "nombre": "Régimen MYPE Tributario", "corto": "RMT",
        "descripcion": "IGV mensual y pago a cuenta de Renta. Límite de 1 700 UIT al año.",
        "limite_anual": LIMITE_RMT, "limite_mensual": None,
        "emite_factura": True, "declara_igv": True,
        "tasa_renta": 0.01, "notas": [
            "Pago a cuenta mensual mínimo: 1% de los ingresos netos.",
            "Renta anual: 10% hasta 15 UIT de utilidad y 29.5% por el exceso.",
            f"Límite de ingresos netos: 1 700 UIT (aprox. S/ {LIMITE_RMT:,.0f}).",
            "Lleva libros contables según el nivel de ingresos.",
        ],
    },
    "GENERAL": {
        "codigo": "GENERAL", "nombre": "Régimen General", "corto": "General",
        "descripcion": "IGV mensual y pagos a cuenta de Renta. Sin límite de ingresos.",
        "limite_anual": None, "limite_mensual": None,
        "emite_factura": True, "declara_igv": True,
        "tasa_renta": 0.015, "notas": [
            "Pago a cuenta mensual: 1.5% de los ingresos netos o coeficiente.",
            "Renta anual: 29.5% sobre la renta neta.",
            "Lleva contabilidad completa y libros oficiales.",
            "Sin límite de ingresos, pero con mayores obligaciones formales.",
        ],
    },
}


def igv_incluido(total: float) -> tuple[float, float]:
    """Separa base imponible e IGV de un importe que ya incluye IGV."""
    total = round(float(total or 0), 2)
    base = round(total / (1 + IGV), 2)
    return base, round(total - base, 2)


def categoria(ventas: float, compras: float) -> dict:
    mayor = max(float(ventas or 0), float(compras or 0))
    if mayor <= UMBRAL_CATEGORIA:
        cat, cuota = 1, CUOTA_1
    elif mayor <= LIMITE_MENSUAL:
        cat, cuota = 2, CUOTA_2
    else:
        cat, cuota = 0, 0.0
    return {
        "mayor": round(mayor, 2),
        "categoria": cat,
        "cuota": cuota,
        "dentro_limite": mayor <= LIMITE_MENSUAL,
        "exceso": round(max(0.0, mayor - LIMITE_MENSUAL), 2),
        "regla": ("Hasta S/ 5 000 → S/ 20" if cat == 1 else
                  "De S/ 5 001 a S/ 8 000 → S/ 50" if cat == 2 else
                  "Supera S/ 8 000 → debe evaluar cambio de régimen"),
    }


def dia_vencimiento(ruc: str = RUC_NEGOCIO) -> int:
    """Cronograma SUNAT: 0-1 → 17, 2-3 → 18, 4-5 → 19, 6-7 → 20, 8-9 → 21."""
    digito = int(str(ruc).strip()[-1])
    return 17 + digito // 2


def _habil(d: date) -> date:
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d


def vencimiento(periodo: str, ruc: str = RUC_NEGOCIO) -> str:
    anio, mes = (int(x) for x in periodo.split("-"))
    if mes == 12:
        anio, mes = anio + 1, 1
    else:
        mes += 1
    dia = min(dia_vencimiento(ruc), monthrange(anio, mes)[1])
    return _habil(date(anio, mes, dia)).isoformat()


# ---------------------------------------------------------------------------
# Régimen activo
# ---------------------------------------------------------------------------
def regimen_actual() -> str:
    valor = db.scalar("SELECT valor FROM configuracion WHERE clave='regimen'")
    return valor if valor in REGIMENES else "NRUS"


def info_regimen(codigo: str | None = None) -> dict:
    return REGIMENES.get(codigo or regimen_actual(), REGIMENES["NRUS"])


def lista_regimenes() -> list[dict]:
    actual = regimen_actual()
    return [{**v, "actual": v["codigo"] == actual} for v in REGIMENES.values()]


def cambiar_regimen(codigo: str, usuario: str = "sistema") -> dict:
    codigo = (codigo or "").upper()
    if codigo not in REGIMENES:
        raise ValueError("Régimen no válido")
    db.execute(
        """INSERT INTO configuracion (clave, valor, actualizado_en)
           VALUES ('regimen', ?, datetime('now','localtime'))
           ON CONFLICT(clave) DO UPDATE SET valor=excluded.valor,
             actualizado_en=datetime('now','localtime')""",
        (codigo,),
    )
    db.auditoria(usuario, "CAMBIAR_REGIMEN", "configuracion", None, codigo)
    return info_regimen(codigo)


# ---------------------------------------------------------------------------
# Resumen del período
# ---------------------------------------------------------------------------
def resumen_periodo(periodo: str | None = None) -> dict:
    periodo = periodo or date.today().strftime("%Y-%m")
    anio = periodo[:4]
    reg = regimen_actual()
    info = info_regimen(reg)

    ventas = float(db.scalar(
        "SELECT COALESCE(SUM(total),0) FROM ventas WHERE substr(fecha,1,7)=? AND estado='CONFIRMADA'",
        (periodo,)) or 0)
    compras = float(db.scalar(
        "SELECT COALESCE(SUM(total),0) FROM compras WHERE substr(fecha,1,7)=? AND estado<>'ANULADA'",
        (periodo,)) or 0)
    igv_ventas = float(db.scalar(
        "SELECT COALESCE(SUM(igv),0) FROM ventas WHERE substr(fecha,1,7)=? AND estado='CONFIRMADA'",
        (periodo,)) or 0)
    igv_compras = float(db.scalar(
        "SELECT COALESCE(SUM(igv),0) FROM compras WHERE substr(fecha,1,7)=? AND estado<>'ANULADA'",
        (periodo,)) or 0)
    costo_ventas = float(db.scalar(
        "SELECT COALESCE(SUM(costo_total),0) FROM ventas WHERE substr(fecha,1,7)=? AND estado='CONFIRMADA'",
        (periodo,)) or 0)

    anual_ventas = float(db.scalar(
        "SELECT COALESCE(SUM(total),0) FROM ventas WHERE substr(fecha,1,4)=? AND estado='CONFIRMADA'",
        (anio,)) or 0)
    anual_compras = float(db.scalar(
        "SELECT COALESCE(SUM(total),0) FROM compras WHERE substr(fecha,1,4)=? AND estado<>'ANULADA'",
        (anio,)) or 0)
    anual_igv_ventas = float(db.scalar(
        "SELECT COALESCE(SUM(igv),0) FROM ventas WHERE substr(fecha,1,4)=? AND estado='CONFIRMADA'",
        (anio,)) or 0)
    anual_igv_compras = float(db.scalar(
        "SELECT COALESCE(SUM(igv),0) FROM compras WHERE substr(fecha,1,4)=? AND estado<>'ANULADA'",
        (anio,)) or 0)

    base_ventas = round(ventas - igv_ventas, 2)
    base_compras = round(compras - igv_compras, 2)
    utilidad = round(base_ventas - base_compras, 2)
    anual_base_ventas = round(anual_ventas - anual_igv_ventas, 2)
    anual_base_compras = round(anual_compras - anual_igv_compras, 2)
    anual_utilidad = round(anual_base_ventas - anual_base_compras, 2)

    igv_por_pagar = round(max(0.0, igv_ventas - igv_compras), 2) if info["declara_igv"] else 0.0
    renta = 0.0
    renta_anual = 0.0
    categoria_nrus = 0
    cuota = 0.0
    mayor = round(max(ventas, compras), 2)
    regla = ""

    if reg == "NRUS":
        regla_nrus = categoria(ventas, compras)
        categoria_nrus = regla_nrus["categoria"]
        cuota = regla_nrus["cuota"]
        mayor = regla_nrus["mayor"]
        regla = regla_nrus["regla"]
        total_pagar = cuota
    elif reg == "RER":
        renta = round(base_ventas * 0.015, 2)
        renta_anual = round(anual_base_ventas * 0.015, 2)
        total_pagar = round(igv_por_pagar + renta, 2)
        regla = "IGV 18% + Renta 1.5% de ingresos netos"
    elif reg == "RMT":
        renta = round(base_ventas * 0.01, 2)
        util_15uit = 15 * UIT
        renta_anual = round(
            min(max(anual_utilidad, 0), util_15uit) * 0.10 +
            max(0.0, anual_utilidad - util_15uit) * 0.295, 2)
        total_pagar = round(igv_por_pagar + renta, 2)
        regla = "IGV 18% + pago a cuenta de Renta (1% mínimo)"
    else:  # GENERAL
        renta = round(base_ventas * 0.015, 2)
        renta_anual = round(max(0.0, anual_utilidad) * 0.295, 2)
        total_pagar = round(igv_por_pagar + renta, 2)
        regla = "IGV 18% + pago a cuenta de Renta (1.5% o coeficiente)"

    if info["limite_mensual"]:
        consumo_mensual = round(mayor / info["limite_mensual"] * 100, 1)
    else:
        consumo_mensual = 0.0
    if info["limite_anual"]:
        base_limite = max(anual_ventas, anual_compras) if reg == "NRUS" else anual_base_ventas
        consumo_anual = round(base_limite / info["limite_anual"] * 100, 1)
    else:
        consumo_anual = 0.0

    decl = db.query_one("SELECT * FROM declaraciones WHERE periodo=?", (periodo,))

    return {
        "periodo": periodo,
        "regimen": reg,
        "regimen_nombre": info["nombre"],
        "regimen_info": info,
        "ventas": round(ventas, 2),
        "compras": round(compras, 2),
        "base_ventas": base_ventas,
        "base_compras": base_compras,
        "utilidad": utilidad,
        "igv_ventas": round(igv_ventas, 2),
        "igv_compras": round(igv_compras, 2),
        "igv_por_pagar": igv_por_pagar,
        "igv_referencial": round(igv_ventas - igv_compras, 2),
        "renta": renta,
        "renta_anual_estimada": renta_anual,
        "total_pagar": total_pagar,
        "categoria": categoria_nrus,
        "cuota": cuota if reg == "NRUS" else total_pagar,
        "mayor": mayor,
        "regla": regla,
        "limite_mensual": info["limite_mensual"],
        "limite_anual": info["limite_anual"],
        "consumo_mensual": consumo_mensual,
        "consumo_anual": consumo_anual,
        "anual_ventas": round(anual_ventas, 2),
        "anual_compras": round(anual_compras, 2),
        "anual_base_ventas": anual_base_ventas,
        "anual_utilidad": anual_utilidad,
        "fecha_vencimiento": vencimiento(periodo),
        "declaracion": decl,
        "emite_factura": info["emite_factura"],
        "declara_igv": info["declara_igv"],
        "notas": info["notas"],
    }


def calendario(anio: int | None = None) -> list[dict]:
    anio = anio or date.today().year
    hoy = date.today()
    filas = []
    for mes in range(1, 13):
        periodo = f"{anio}-{mes:02d}"
        r = resumen_periodo(periodo)
        vence = date.fromisoformat(r["fecha_vencimiento"])
        movimiento = r["ventas"] > 0 or r["compras"] > 0
        if r["declaracion"] and r["declaracion"]["estado"] == "PAGADO":
            estado = "PAGADO"
        elif not movimiento and not r["declaracion"]:
            estado = "SIN_MOVIMIENTO"
        elif hoy > vence:
            estado = "VENCIDO"
        elif hoy >= date(anio, mes, 1):
            estado = "PENDIENTE"
        else:
            estado = "PROGRAMADO"
        r.update({"mes": mes, "estado_calendario": estado, "tiene_movimiento": movimiento,
                  "monto": r["total_pagar"]})
        filas.append(r)
    return filas


def proximo_vencimiento() -> dict:
    hoy = date.today()
    for anio in (hoy.year, hoy.year + 1):
        for mes in range(1, 13):
            periodo = f"{anio}-{mes:02d}"
            vence = date.fromisoformat(vencimiento(periodo))
            if vence >= hoy:
                decl = db.query_one("SELECT * FROM declaraciones WHERE periodo=?", (periodo,))
                if decl and decl["estado"] == "PAGADO":
                    continue
                return {"periodo": periodo, "vence": vence.isoformat(), "dias": (vence - hoy).days}
    return {}


def registrar_declaracion(periodo: str, estado: str = "PAGADO", fecha_pago: str | None = None,
                          constancia: str | None = None, usuario: str = "sistema") -> dict:
    r = resumen_periodo(periodo)
    fecha_pago = fecha_pago or date.today().isoformat()
    existente = db.query_one("SELECT id FROM declaraciones WHERE periodo=?", (periodo,))
    valores = (r["regimen"], r["ventas"], r["compras"], r["categoria"], r["cuota"],
               r["igv_por_pagar"], r["renta"], r["total_pagar"], estado,
               r["fecha_vencimiento"], fecha_pago, constancia)
    if existente:
        db.execute(
            """UPDATE declaraciones SET regimen=?, ventas_brutas=?, compras=?, categoria=?,
               cuota=?, igv=?, renta=?, total=?, estado=?, fecha_vencimiento=?,
               fecha_pago=?, constancia=? WHERE periodo=?""",
            (*valores, periodo),
        )
        nuevo_id = existente["id"]
    else:
        nuevo_id = db.execute(
            """INSERT INTO declaraciones
               (regimen, ventas_brutas, compras, categoria, cuota, igv, renta, total,
                estado, fecha_vencimiento, fecha_pago, constancia, periodo)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (*valores, periodo),
        )
    db.auditoria(usuario, "DECLARAR", "declaraciones", nuevo_id,
                 f"{periodo} · {r['regimen']} · S/ {r['total_pagar']:.2f}")
    return resumen_periodo(periodo)
