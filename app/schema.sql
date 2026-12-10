-- =====================================================================
-- TechVibe · Esquema de base de datos (SQLite)
-- Sistema de gestión comercial, tributaria y logística
-- =====================================================================
PRAGMA foreign_keys = ON;

-- ---------------------------------------------------------------------
-- Seguridad
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS usuarios (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario       TEXT NOT NULL UNIQUE,
    nombre        TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    rol           TEXT NOT NULL DEFAULT 'admin',
    activo        INTEGER NOT NULL DEFAULT 1,
    creado_en     TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);

-- ---------------------------------------------------------------------
-- Catálogo
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS categorias (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS productos (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo         TEXT NOT NULL UNIQUE,
    nombre         TEXT NOT NULL,
    marca          TEXT,
    categoria_id   INTEGER REFERENCES categorias(id) ON DELETE SET NULL,
    etiqueta       TEXT,
    precio_unidad  REAL NOT NULL DEFAULT 0,
    precio_mayor   REAL,
    costo          REAL,
    stock          INTEGER NOT NULL DEFAULT 0,
    stock_minimo   INTEGER NOT NULL DEFAULT 3,
    activo         INTEGER NOT NULL DEFAULT 1,
    imagen         TEXT,
    miniatura      TEXT,
    fecha_alta     TEXT,
    creado_en      TEXT NOT NULL DEFAULT (datetime('now','localtime')),
    actualizado_en TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE INDEX IF NOT EXISTS idx_productos_nombre    ON productos(nombre);
CREATE INDEX IF NOT EXISTS idx_productos_categoria ON productos(categoria_id);
CREATE INDEX IF NOT EXISTS idx_productos_marca     ON productos(marca);

-- ---------------------------------------------------------------------
-- Clientes y comprobantes
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS clientes (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre     TEXT NOT NULL,
    tipo_doc   TEXT DEFAULT 'DNI',
    num_doc    TEXT,
    email      TEXT,
    telefono   TEXT,
    direccion  TEXT,
    creado_en  TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS comprobantes (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo               TEXT NOT NULL,              -- BOLETA | FACTURA | TICKET | NOTA_CREDITO
    direccion          TEXT NOT NULL,              -- EMITIDO | RECIBIDO
    serie              TEXT,
    numero             TEXT,
    fecha_emision      TEXT NOT NULL,
    cliente_id         INTEGER REFERENCES clientes(id) ON DELETE SET NULL,
    contraparte_nombre TEXT,
    contraparte_doc    TEXT,
    base_imponible     REAL NOT NULL DEFAULT 0,
    igv                REAL NOT NULL DEFAULT 0,
    total              REAL NOT NULL DEFAULT 0,
    moneda             TEXT NOT NULL DEFAULT 'PEN',
    estado             TEXT NOT NULL DEFAULT 'REGISTRADO', -- REGISTRADO | PAGADO | ANULADO
    forma_pago         TEXT,
    observacion        TEXT,
    creado_en          TEXT NOT NULL DEFAULT (datetime('now','localtime')),
    UNIQUE (direccion, tipo, serie, numero)
);
CREATE INDEX IF NOT EXISTS idx_comprobantes_fecha ON comprobantes(fecha_emision);

CREATE TABLE IF NOT EXISTS adjuntos (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    comprobante_id    INTEGER NOT NULL REFERENCES comprobantes(id) ON DELETE CASCADE,
    nombre_original   TEXT NOT NULL,
    nombre_almacenado TEXT NOT NULL,
    mime              TEXT,
    tamano            INTEGER NOT NULL DEFAULT 0,
    hash_sha256       TEXT,
    creado_en         TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);

-- ---------------------------------------------------------------------
-- Ventas
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ventas (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha          TEXT NOT NULL,
    cliente_id     INTEGER REFERENCES clientes(id) ON DELETE SET NULL,
    comprobante_id INTEGER REFERENCES comprobantes(id) ON DELETE SET NULL,
    canal          TEXT DEFAULT 'Tienda física',
    subtotal       REAL NOT NULL DEFAULT 0,
    igv            REAL NOT NULL DEFAULT 0,
    total          REAL NOT NULL DEFAULT 0,
    costo_total    REAL NOT NULL DEFAULT 0,
    utilidad       REAL NOT NULL DEFAULT 0,
    estado         TEXT NOT NULL DEFAULT 'CONFIRMADA', -- CONFIRMADA | ANULADA
    observacion    TEXT,
    creado_en      TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE INDEX IF NOT EXISTS idx_ventas_fecha ON ventas(fecha);

CREATE TABLE IF NOT EXISTS venta_items (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    venta_id         INTEGER NOT NULL REFERENCES ventas(id) ON DELETE CASCADE,
    producto_id      INTEGER REFERENCES productos(id) ON DELETE SET NULL,
    descripcion      TEXT NOT NULL,
    cantidad         INTEGER NOT NULL DEFAULT 1,
    precio_unitario  REAL NOT NULL DEFAULT 0,
    costo_unitario   REAL NOT NULL DEFAULT 0,
    subtotal         REAL NOT NULL DEFAULT 0
);

-- ---------------------------------------------------------------------
-- Compras
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS compras (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha          TEXT NOT NULL,
    proveedor      TEXT NOT NULL,
    comprobante_id INTEGER REFERENCES comprobantes(id) ON DELETE SET NULL,
    subtotal       REAL NOT NULL DEFAULT 0,
    igv            REAL NOT NULL DEFAULT 0,
    total          REAL NOT NULL DEFAULT 0,
    estado         TEXT NOT NULL DEFAULT 'PAGADA', -- PAGADA | PENDIENTE | ANULADA
    observacion    TEXT,
    creado_en      TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE INDEX IF NOT EXISTS idx_compras_fecha ON compras(fecha);

CREATE TABLE IF NOT EXISTS compra_items (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    compra_id       INTEGER NOT NULL REFERENCES compras(id) ON DELETE CASCADE,
    producto_id     INTEGER REFERENCES productos(id) ON DELETE SET NULL,
    descripcion     TEXT NOT NULL,
    cantidad        INTEGER NOT NULL DEFAULT 1,
    costo_unitario  REAL NOT NULL DEFAULT 0,
    subtotal        REAL NOT NULL DEFAULT 0
);

-- ---------------------------------------------------------------------
-- Logística
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS agencias (
    id           INTEGER PRIMARY KEY,
    departamento TEXT,
    provincia    TEXT,
    zona         TEXT,
    lugar        TEXT,
    direccion    TEXT,
    latitud      REAL,
    longitud     REAL
);

CREATE TABLE IF NOT EXISTS tarifas_envio (
    origen_id     INTEGER NOT NULL,
    destino_id    INTEGER NOT NULL,
    modo          TEXT NOT NULL,             -- terrestre | aereo
    peso          REAL NOT NULL DEFAULT 0,   -- S/ por kg
    volumen       REAL NOT NULL DEFAULT 0,   -- S/ por m3
    caja_aerea    REAL NOT NULL DEFAULT 0,
    sobre         REAL NOT NULL DEFAULT 0,
    cajapaquetexxs REAL NOT NULL DEFAULT 0,
    cajapaquetexs  REAL NOT NULL DEFAULT 0,
    cajapaquetes   REAL NOT NULL DEFAULT 0,
    cajapaquetem   REAL NOT NULL DEFAULT 0,
    cajapaquetel   REAL NOT NULL DEFAULT 0,
    actualizado_en TEXT NOT NULL DEFAULT (datetime('now','localtime')),
    PRIMARY KEY (origen_id, destino_id, modo)
);

CREATE TABLE IF NOT EXISTS tarifas_zona (
    departamento  TEXT NOT NULL,
    modo          TEXT NOT NULL,
    peso          REAL NOT NULL DEFAULT 0,
    volumen       REAL NOT NULL DEFAULT 0,
    caja_aerea    REAL NOT NULL DEFAULT 0,
    sobre         REAL NOT NULL DEFAULT 0,
    cajapaquetexxs REAL NOT NULL DEFAULT 0,
    cajapaquetexs  REAL NOT NULL DEFAULT 0,
    cajapaquetes   REAL NOT NULL DEFAULT 0,
    cajapaquetem   REAL NOT NULL DEFAULT 0,
    cajapaquetel   REAL NOT NULL DEFAULT 0,
    PRIMARY KEY (departamento, modo)
);

CREATE TABLE IF NOT EXISTS envios (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    venta_id       INTEGER REFERENCES ventas(id) ON DELETE SET NULL,
    fecha          TEXT NOT NULL,
    origen_id      INTEGER REFERENCES agencias(id) ON DELETE SET NULL,
    destino_id     INTEGER REFERENCES agencias(id) ON DELETE SET NULL,
    modo           TEXT NOT NULL DEFAULT 'terrestre',
    tipo_paquete   TEXT NOT NULL DEFAULT 'cajapaquetem',
    peso_kg        REAL NOT NULL DEFAULT 0,
    largo_cm       REAL NOT NULL DEFAULT 0,
    ancho_cm       REAL NOT NULL DEFAULT 0,
    alto_cm        REAL NOT NULL DEFAULT 0,
    bultos         INTEGER NOT NULL DEFAULT 1,
    costo          REAL NOT NULL DEFAULT 0,
    estado         TEXT NOT NULL DEFAULT 'REGISTRADO', -- REGISTRADO | EN_RUTA | ENTREGADO
    guia           TEXT,
    observacion    TEXT,
    creado_en      TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE INDEX IF NOT EXISTS idx_envios_fecha ON envios(fecha);

-- ---------------------------------------------------------------------
-- Tributario (NRUS)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS declaraciones (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    periodo           TEXT NOT NULL UNIQUE,   -- YYYY-MM
    regimen           TEXT NOT NULL DEFAULT 'NRUS',
    ventas_brutas     REAL NOT NULL DEFAULT 0,
    compras           REAL NOT NULL DEFAULT 0,
    categoria         INTEGER NOT NULL DEFAULT 1,
    cuota             REAL NOT NULL DEFAULT 20,
    igv               REAL NOT NULL DEFAULT 0,
    renta             REAL NOT NULL DEFAULT 0,
    total             REAL NOT NULL DEFAULT 0,
    estado            TEXT NOT NULL DEFAULT 'PENDIENTE', -- PENDIENTE | PAGADO | OBSERVADO
    fecha_vencimiento TEXT,
    fecha_pago        TEXT,
    constancia        TEXT,
    observacion       TEXT,
    creado_en         TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);

-- ---------------------------------------------------------------------
-- Configuración del negocio (régimen tributario, etc.)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS configuracion (
    clave          TEXT PRIMARY KEY,
    valor          TEXT,
    actualizado_en TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);

-- ---------------------------------------------------------------------
-- Auditoría
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS auditoria (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario    TEXT,
    accion     TEXT NOT NULL,
    entidad    TEXT,
    entidad_id INTEGER,
    detalle    TEXT,
    creado_en  TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);

-- ---------------------------------------------------------------------
-- Vistas de reporte
-- ---------------------------------------------------------------------
CREATE VIEW IF NOT EXISTS v_ventas_mes AS
SELECT substr(fecha,1,7) AS periodo,
       COUNT(*)          AS operaciones,
       SUM(total)        AS ventas,
       SUM(costo_total)  AS costo,
       SUM(utilidad)     AS utilidad
FROM ventas
WHERE estado = 'CONFIRMADA'
GROUP BY substr(fecha,1,7);

CREATE VIEW IF NOT EXISTS v_compras_mes AS
SELECT substr(fecha,1,7) AS periodo,
       COUNT(*)          AS operaciones,
       SUM(total)        AS compras
FROM compras
WHERE estado <> 'ANULADA'
GROUP BY substr(fecha,1,7);

CREATE VIEW IF NOT EXISTS v_resumen_mensual AS
SELECT COALESCE(v.periodo, c.periodo) AS periodo,
       COALESCE(v.ventas, 0)          AS ventas,
       COALESCE(c.compras, 0)         AS compras,
       COALESCE(v.costo, 0)           AS costo,
       COALESCE(v.utilidad, 0)        AS utilidad
FROM v_ventas_mes v
LEFT JOIN v_compras_mes c ON c.periodo = v.periodo
UNION
SELECT c.periodo, COALESCE(v.ventas,0), c.compras, COALESCE(v.costo,0), COALESCE(v.utilidad,0)
FROM v_compras_mes c
LEFT JOIN v_ventas_mes v ON v.periodo = c.periodo
WHERE v.periodo IS NULL;
