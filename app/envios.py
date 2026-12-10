"""Cotizador de envíos (algoritmo Shalom) y tarifas referenciales.

Fórmula oficial del cotizador:
    precio = max(peso · S/kg, volumen · S/m³, mínimo del paquete)

Aéreo:
    k = 7 si peso ≤ 5 kg, o 7.5 + caja_aérea si peso > 5 kg
    costo = L·A·H·k / 6000
"""
from __future__ import annotations

from . import db

TIPOS = {
    "sobre":         {"label": "Sobre (documentos A4)",        "l": 32, "a": 23, "h": 2,  "peso": 0.25},
    "cajapaquetexxs": {"label": "Paquete XXS (15×10×10)",        "l": 15, "a": 10, "h": 10, "peso": 0.25},
    "cajapaquetexs": {"label": "Paquete XS (20×15×12)",          "l": 20, "a": 15, "h": 12, "peso": 0.5},
    "cajapaquetes":  {"label": "Paquete S (30×20×12)",           "l": 30, "a": 20, "h": 12, "peso": 2.0},
    "cajapaquetem":  {"label": "Paquete M (30×24×20)",           "l": 30, "a": 24, "h": 20, "peso": 5.0},
    "cajapaquetel":  {"label": "Paquete L (42×30×23)",           "l": 42, "a": 30, "h": 23, "peso": 10.0},
    "custom":        {"label": "Otra medida (usa dimensiones)",  "l": 40, "a": 30, "h": 20, "peso": 3.0},
}

REGION = {
    "AMAZONAS": "selva", "ANCASH": "sierra", "APURIMAC": "sierra", "AREQUIPA": "costa",
    "AYACUCHO": "sierra", "CAJAMARCA": "sierra", "CALLAO": "costa", "CUSCO": "sierra",
    "HUANCAVELICA": "sierra", "HUANUCO": "selva", "ICA": "costa", "JUNIN": "sierra",
    "LA LIBERTAD": "costa", "LAMBAYEQUE": "costa", "LIMA": "costa", "LORETO": "selva",
    "MADRE DE DIOS": "selva", "MOQUEGUA": "costa", "PASCO": "selva", "PIURA": "costa",
    "PUNO": "sierra", "SAN MARTIN": "selva", "TACNA": "costa", "TUMBES": "costa",
    "UCAYALI": "selva",
}

FACTOR_REGION = {"sierra": 1.0, "costa": 1.25, "selva": 1.7}

BASE_TERRESTRE = {
    "peso": 1.0, "volumen": 180.0, "caja_aerea": 0.0,
    "sobre": 8.0, "cajapaquetexxs": 8.0, "cajapaquetexs": 10.0,
    "cajapaquetes": 12.0, "cajapaquetem": 14.0, "cajapaquetel": 16.0,
}
BASE_AEREO = {
    "peso": 0.0, "volumen": 0.0, "caja_aerea": 0.35,
    "sobre": 12.0, "cajapaquetexxs": 12.0, "cajapaquetexs": 14.0,
    "cajapaquetes": 18.0, "cajapaquetem": 35.0, "cajapaquetel": 35.0,
}

CAMPOS = ("peso", "volumen", "caja_aerea", "sobre", "cajapaquetexxs",
          "cajapaquetexs", "cajapaquetes", "cajapaquetem", "cajapaquetel")


def agencia(origen_id: int) -> dict | None:
    return db.query_one("SELECT * FROM agencias WHERE id=?", (origen_id,))


def buscar_agencias(q: str = "", limite: int = 60) -> list[dict]:
    if q:
        patron = f"%{q.strip()}%"
        return db.query(
            """SELECT * FROM agencias
               WHERE departamento LIKE ? OR provincia LIKE ? OR zona LIKE ?
                  OR lugar LIKE ? OR direccion LIKE ?
               ORDER BY departamento, zona LIMIT ?""",
            (patron, patron, patron, patron, patron, limite),
        )
    return db.query("SELECT * FROM agencias ORDER BY departamento, zona LIMIT ?", (limite,))


def tarifa(origen_id: int, destino_id: int, modo: str) -> tuple[dict, str]:
    """Devuelve (tarifa, origen_tarifa) priorizando la ruta exacta."""
    fila = db.query_one(
        "SELECT * FROM tarifas_envio WHERE origen_id=? AND destino_id=? AND modo=?",
        (origen_id, destino_id, modo),
    )
    if fila:
        return fila, "ruta"
    destino = agencia(destino_id)
    depto = (destino or {}).get("departamento", "") or ""
    fila = db.query_one(
        "SELECT * FROM tarifas_zona WHERE UPPER(departamento)=UPPER(?) AND modo=?",
        (depto, modo),
    )
    if fila:
        return fila, "zona"
    base = dict(BASE_TERRESTRE if modo == "terrestre" else BASE_AEREO)
    base["departamento"] = depto or "PUNO"
    base["modo"] = modo
    return base, "base"


def cotizar(origen_id: int, destino_id: int, modo: str = "terrestre",
            tipo_paquete: str = "cajapaquetem", peso: float = 3.0,
            largo: float = 30, ancho: float = 24, alto: float = 20,
            bultos: int = 1) -> dict:
    modo = "aereo" if modo == "aereo" else "terrestre"
    tipo_paquete = tipo_paquete if tipo_paquete in TIPOS else "cajapaquetem"
    info = TIPOS[tipo_paquete]
    bultos = max(1, int(bultos or 1))
    peso = float(peso or info["peso"])
    largo = float(largo or info["l"])
    ancho = float(ancho or info["a"])
    alto = float(alto or info["h"])

    t, fuente = tarifa(origen_id, destino_id, modo)
    g = lambda k: float(t.get(k) or 0)
    minimo = g(tipo_paquete if tipo_paquete != "custom" else "cajapaquetel")

    costo_vol = costo_peso = 0.0
    volumen = 0.0
    if tipo_paquete == "custom":
        if modo == "aereo":
            k = 7.5 + g("caja_aerea") if peso > 5 else 7.0
            volumen = largo * ancho * alto
            costo_vol = volumen * k / 6000.0
            costo_peso = k * peso
        else:
            volumen = (largo / 100.0) * (ancho / 100.0) * (alto / 100.0)
            costo_vol = volumen * g("volumen")
            costo_peso = peso * g("peso")
    else:
        # Volumen informativo del paquete estándar (se cobra por mínimo)
        if modo == "aereo":
            volumen = largo * ancho * alto
        else:
            volumen = (largo / 100.0) * (ancho / 100.0) * (alto / 100.0)

    bruto = max(costo_vol, costo_peso, minimo, 0.0)
    if bruto == 0:
        factor = "Sin tarifa"
    elif costo_vol >= costo_peso and costo_vol > minimo:
        factor = "Volumen"
    elif costo_peso > minimo:
        factor = "Peso"
    else:
        factor = "Mínimo"

    unitario = int(bruto) if modo == "aereo" else round(bruto)
    total = unitario * bultos
    destino = agencia(destino_id) or {}
    region = REGION.get((destino.get("departamento") or "").upper(), "sierra")
    dias = ("1 a 2 días hábiles" if modo == "aereo" else
            {"sierra": "2 a 3 días hábiles", "costa": "3 a 4 días hábiles",
             "selva": "4 a 6 días hábiles"}.get(region, "3 a 5 días hábiles"))

    return {
        "origen": agencia(origen_id),
        "destino": destino,
        "modo": modo,
        "tipo_paquete": tipo_paquete,
        "tipo_label": info["label"],
        "peso_kg": peso, "largo_cm": largo, "ancho_cm": ancho, "alto_cm": alto,
        "bultos": bultos,
        "volumen": round(volumen, 4),
        "costo_peso": round(costo_peso, 2),
        "costo_volumen": round(costo_vol, 2),
        "minimo": round(minimo, 2),
        "factor": factor,
        "unitario": unitario,
        "total": total,
        "fuente_tarifa": fuente,
        "tarifa": {k: g(k) for k in CAMPOS},
        "dias_estimados": dias,
        "region": region,
    }


def guardar_tarifa(origen_id: int, destino_id: int, modo: str, valores: dict) -> None:
    campos = [c for c in CAMPOS]
    db.execute(
        f"""INSERT INTO tarifas_envio (origen_id, destino_id, modo, {', '.join(campos)}, actualizado_en)
            VALUES (?,?,?,{','.join('?' for _ in campos)}, datetime('now','localtime'))
            ON CONFLICT(origen_id, destino_id, modo) DO UPDATE SET
              {', '.join(f'{c}=excluded.{c}' for c in campos)},
              actualizado_en=datetime('now','localtime')""",
        (origen_id, destino_id, modo, *[float(valores.get(c) or 0) for c in campos]),
    )


def seed_tarifas_zona() -> None:
    """Tarifas referenciales por región (editables desde el sistema)."""
    for depto, region in REGION.items():
        f = FACTOR_REGION.get(region, 1.0)
        for modo, base in (("terrestre", BASE_TERRESTRE), ("aereo", BASE_AEREO)):
            vals = dict(base)
            if modo == "terrestre":
                vals["peso"] = round(base["peso"] * f, 2)
                vals["volumen"] = round(base["volumen"] * f, 2)
                for k in ("sobre", "cajapaquetexxs", "cajapaquetexs",
                          "cajapaquetes", "cajapaquetem", "cajapaquetel"):
                    vals[k] = round(base[k] * f, 2)
            db.execute(
                f"""INSERT OR IGNORE INTO tarifas_zona (departamento, modo, {', '.join(CAMPOS)})
                    VALUES (?,?,{','.join('?' for _ in CAMPOS)})""",
                (depto, modo, *[vals[c] for c in CAMPOS]),
            )
