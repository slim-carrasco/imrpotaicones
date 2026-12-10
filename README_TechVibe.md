---
title: "README"
tags: [universidad, viii-semestre, gestion-de-proyectos, software, documentacion]
created: 2026-10-22
modified: 2026-10-22
node_size: 8
---

# TechVibe · Sistema de gestión comercial, tributaria y logística

TechVibe es una aplicación web local para un emprendimiento unipersonal de
tecnología. Integra en un solo sistema el catálogo de productos, las ventas y
compras, los comprobantes con sus adjuntos, la cotización de envíos, el control
de los regímenes tributarios (NRUS, RER, RMT y General), los reportes y una
bitácora de auditoría.

El servidor es **FastAPI + Uvicorn**, la interfaz es HTML/CSS/JavaScript sin
frameworks y la persistencia es **SQLite** en un único archivo portable (17
tablas y 3 vistas). El régimen tributario activo se guarda en la tabla
`configuracion`. No requiere servidor de base de datos ni servicios en la nube:
todo se ejecuta en `127.0.0.1`.

---

## 1. Requisitos

| Requisito | Versión / detalle |
|-----------|-------------------|
| Python | 3.11 o superior (usa `str \| None`, `from __future__` y `sqlite3` estándar) |
| Sistema | Linux o macOS (el script `run.sh` usa bash; en Windows se arranca Uvicorn directamente) |
| Dependencias | `fastapi`, `uvicorn[standard]`, `python-multipart` |
| Puerto | 8077 (configurable con la variable `PORT`) |
| Navegador | Cualquiera actual (la interfaz usa `fetch`, `Intl` y CSS moderno) |

---

## 2. Instalación

Desde la carpeta `Software/`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

En Arch Linux el paquete base es `python` (3.11+); no hace falta instalar
`sqlite` porque el módulo viene incluido en la biblioteca estándar.

---

## 3. Carga de datos

El cargador crea el esquema, importa el catálogo, las agencias y las tarifas de
envío, y genera un conjunto de operaciones de demostración.

```bash
# Crear la base solo si no existe (idempotente)
python -m app.seed

# Borrar la base, los adjuntos y volver a cargar todo
python -m app.seed --reset
```

El comando `--reset` elimina `data/techvibe.db`, sus archivos WAL/SHM y el
contenido de `data/uploads/`. **Es destructivo**: úsalo solo para volver al
estado inicial de demostración.

Al finalizar, el cargador exporta copias CSV a `data/export/` y el diccionario
de datos `esquema_tablas.csv`.

---

## 4. Ejecución

```bash
./run.sh
```

El script crea el entorno virtual si falta, instala las dependencias, carga los
datos iniciales si no hay base y arranca Uvicorn. Luego abre:

**http://127.0.0.1:8077**

Para cambiar el puerto: `PORT=8080 ./run.sh`. La documentación interactiva de la
API queda en `http://127.0.0.1:8077/api/docs`.

También se puede arrancar sin el script:

```bash
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8077
```

y ejecutar las pruebas de reglas de negocio con:

```bash
./.venv/bin/python -m unittest discover -s tests -v
```

---

### Acceso y roles

Al abrir la aplicación aparece la pantalla de acceso. Hay dos cuentas iniciales:

| Usuario | Contraseña | Rol | Acceso |
|---|---|---|---|
| `admin` | `admin123` | Administrador | Todos los módulos; edita catálogo, compras, régimen, reportes, auditoría y emite facturas |
| `user` | `user123` | Cliente | Inicio y Catálogo; consulta productos, precios y disponibilidad |

Cambia las contraseñas antes de publicar el sistema. La sesión dura 12 horas y se
cierra con el botón **Salir** de la barra lateral o de la portada.

---

## 5. Estructura de carpetas

```
Software/
├── app/
│   ├── __init__.py
│   ├── db.py           Conexión SQLite, consultas y auditoría
│   ├── schema.sql      DDL: 17 tablas, índices y 3 vistas
│   ├── seed.py         Carga inicial y exportación CSV
│   ├── seguridad.py    PBKDF2, cookies firmadas con HMAC
│   ├── tributario.py   Regímenes NRUS, RER, RMT y General; IGV, renta y calendario
│   ├── envios.py       Cotizador y tarifas por ruta/zona
│   └── main.py         API FastAPI y montaje del frontend
├── web/
│   ├── index.html      Shell de la aplicación (SPA por hash)
│   ├── css/app.css     Tema claro/oscuro y componentes
│   └── js/
│       ├── api.js      Cliente HTTP y manejo de errores
│       ├── charts.js   Gráficos SVG sin dependencias
│       └── app.js      Vistas, formularios y enrutado
├── data/
│   ├── techvibe.db     Base SQLite (se crea al ejecutar seed)
│   ├── uploads/        Adjuntos por comprobante (PDF, XML, imágenes)
│   ├── export/         CSV de productos, ventas, compras, etc.
│   ├── catalogo_productos.csv
│   ├── agencias_shalom.json
│   └── tarifas_shalom.json
├── tests/
│   └── test_reglas.py  Pruebas de NRUS, IGV y cotizador
├── requirements.txt
├── run.sh
├── README_TechVibe.md
└── Software.md          Nota del vault sobre la aplicación
```

---

## 6. Módulos

| Módulo | Ruta | Función |
|--------|------|---------|
| Inicio | `#/inicio` | Portada de presentación con accesos al panel, catálogo, tributario y envíos |
| Panel general | `#/dashboard` | KPIs del mes, serie de ventas/compras, alertas de stock y de límites tributarios, últimos comprobantes |
| Catálogo | `#/catalogo` | Vista tipo tienda con filtros, orden por precio/margen y disponibilidad |
| Productos | `#/productos` | Alta, edición, desactivación, stock y stock mínimo |
| Ventas | `#/ventas` | Registro de ventas con detalle de ítems, descuento de stock, comprobante emitido y visor inline de adjuntos |
| Compras | `#/compras` | Registro de compras con detalle, comprobante recibido, actualización de costos y visor inline de adjuntos |
| Comprobantes | `#/comprobantes` | Emitidos y recibidos, adjuntos múltiples, visor, descarga y eliminación |
| Envíos | `#/envios` | Cotizador por peso/volumen, registro de envíos, guía y estados |
| Tributario | `#/tributario` | Selector NRUS/RER/RMT/General: cuota o IGV + renta, límites, calendario y declaraciones |
| Reportes | `#/reportes` | Ventas por período, top productos/categorías, proveedores, canales, IGV y exportación |
| Auditoría | `#/auditoria` | Bitácora de acciones con usuario, entidad y detalle |

La navegación es una SPA por hash: el frontend consume la API y no recarga la
página. El tema claro/oscuro se guarda en el navegador.

### Interfaz y experiencia

- **Portada Inicio (`#/inicio`):** página de presentación con navegación propia,
  cifras del catálogo y accesos directos al panel, al catálogo, al tributario y a
  envíos. Es la ruta por defecto al entrar.
- **Visor de adjuntos:** en ventas, compras y comprobantes, el detalle abre un
  visor inline con miniaturas. Las imágenes se muestran con `<img>`, los PDF en
  un `<iframe>` y los XML se leen como texto en un `<pre>`; desde el mismo panel
  se abre el archivo en otra pestaña, se descarga o se suben nuevos adjuntos con
  arrastrar y soltar.
- **Animaciones y desenfoque:** transiciones de entrada en vistas, tarjetas y
  modales, `backdrop-filter` en barra superior, navegación de la portada y fondo
  de modales. Se desactivan con `prefers-reduced-motion`.
- **Facturación condicionada:** el formulario y la API solo permiten facturas
  cuando el régimen activo las admite (RER, RMT o General). En NRUS el
  comprobante de venta es boleta o ticket.

---

## 7. Base de datos

SQLite con `PRAGMA foreign_keys = ON` y `journal_mode = WAL`. El esquema está en
`app/schema.sql` y se aplica de forma idempotente (`CREATE TABLE IF NOT EXISTS`).

### 17 tablas

| Grupo | Tablas |
|-------|--------|
| Seguridad | `usuarios` |
| Catálogo | `categorias`, `productos` |
| Terceros | `clientes` |
| Documentos | `comprobantes`, `adjuntos` |
| Ventas | `ventas`, `venta_items` |
| Compras | `compras`, `compra_items` |
| Logística | `agencias`, `tarifas_envio`, `tarifas_zona`, `envios` |
| Tributario | `declaraciones` |
| Configuración | `configuracion` |
| Auditoría | `auditoria` |

### 3 vistas

| Vista | Contenido |
|-------|-----------|
| `v_ventas_mes` | Operaciones, ventas, costo y utilidad por período `YYYY-MM` (solo confirmadas) |
| `v_compras_mes` | Operaciones y total comprado por período (excluye anuladas) |
| `v_resumen_mensual` | Unión de ventas y compras por período, con ceros donde falta un lado |

Relaciones principales: `productos → categorias`; `ventas → clientes` y
`ventas → comprobantes`; `compras → comprobantes`; `venta_items`/`compra_items`
en cascada desde su cabecera; `adjuntos` en cascada desde `comprobantes`;
`envios → agencias` (origen y destino) y `envios → ventas`. `declaraciones`
guarda el resumen mensual cerrado con el `regimen` aplicado, IGV, renta y total
del período. `configuracion` es una tabla clave-valor independiente: su fila
`regimen` define el régimen activo (`NRUS`, `RER`, `RMT` o `GENERAL`).

---

## 8. API principal

Todas las rutas devuelven JSON salvo las descargas. La sesión es obligatoria: sin
cookie válida las rutas protegidas responden `401`, y las operaciones de
administración responden `403` si el usuario no tiene rol `admin`.

### Autenticación

| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/api/login` | Usuario y contraseña; crea cookie `techvibe_session` (12 h, HttpOnly) |
| POST | `/api/logout` | Elimina la cookie |
| GET | `/api/sesion` | Usuario activo y rol |

### Productos y catálogo

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/productos` | Lista paginada con filtros `q`, `categoria`, `marca`, `stock` |
| POST | `/api/productos` | Crea producto (código único) |
| PUT | `/api/productos/{pid}` | Edita producto |
| DELETE | `/api/productos/{pid}` | Desactiva (baja lógica) |
| GET | `/api/categorias`, `/api/marcas` | Catálogos auxiliares con conteos |
| GET | `/api/catalogo` | Vista de tienda con orden `nombre`, `precio_asc`, `precio_desc`, `margen`, `disponibles`, `recientes` |

### Ventas y compras

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/ventas` | Lista por período con búsqueda y paginación |
| GET | `/api/ventas/{vid}` | Cabecera con ítems y comprobante |
| POST | `/api/ventas` | Registra venta, genera comprobante, descuenta stock y calcula utilidad |
| POST | `/api/ventas/{vid}/anular` | Anula la venta y devuelve el stock |
| GET/POST | `/api/compras` | Lista y registra compras con detalle de ítems |
| GET/POST | `/api/clientes` | Lista y crea clientes |

### Comprobantes y adjuntos

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/comprobantes` | Filtros `direccion` (EMITIDO/RECIBIDO), `tipo`, `q`, período |
| GET | `/api/comprobantes/{cid}` | Detalle con adjuntos (el frontend los muestra en el visor inline) |
| POST | `/api/comprobantes` | Registro manual (IGV incluido); rechaza facturas emitidas en NRUS |
| POST | `/api/comprobantes/{cid}/adjuntos` | Carga múltiple (PDF, XML, JPG, PNG, WEBP; máx. 10 MB) |
| GET/DELETE | `/api/adjuntos/{aid}` | Descarga, visualización inline o eliminación de un adjunto |

### Envíos

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/agencias` | Agencias con búsqueda por departamento, provincia, zona o lugar |
| GET | `/api/envios/tipos` | Tipos de paquete y dimensiones de referencia |
| POST | `/api/envios/cotizar` | Cotiza origen, destino, modo, peso, dimensiones y bultos |
| GET/POST | `/api/envios` | Lista y registra envíos (con guía y estado) |
| PUT | `/api/envios/{eid}/estado`, `/api/envios/{eid}/guia` | Actualiza seguimiento |

### Tributario y reportes

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/tributario?periodo=YYYY-MM` | Resumen del régimen activo: cuota NRUS o IGV + renta, consumo de límites y vencimiento |
| GET | `/api/tributario/regimenes` | Lista NRUS, RER, RMT y General con sus límites, tasas y cuál está activo |
| POST | `/api/tributario/regimen` | Cambia el régimen activo; se guarda en `configuracion` y deja auditoría |
| GET | `/api/tributario/calendario?anio=YYYY` | Doce períodos con estado (pagado, pendiente, vencido, programado) |
| POST | `/api/tributario/declarar` | Registra o actualiza la declaración del período |
| GET | `/api/tributario/declaraciones` | Historial de declaraciones |
| GET | `/api/reportes?desde=&hasta=` | Ventas, compras, top productos/categorías, proveedores, canales e IGV |
| GET | `/api/reportes/export?tabla=` | CSV con BOM y separador `;` (`ventas`, `compras`, `comprobantes`, `productos`, `envios`, `declaraciones`, `clientes`) |

### Auditoría y salud

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/auditoria?limite=50` | Últimas acciones registradas (máx. 500) |
| GET | `/api/salud` | Estado, versión y conteos de productos y comprobantes |

Cada operación de escritura llama a `db.auditoria()` y deja rastro de usuario,
acción, entidad, identificador y detalle.

---

## 9. Respaldo y restauración

La información completa vive en dos ubicaciones:

| Ruta | Contenido |
|------|-----------|
| `data/techvibe.db` | Toda la base (con `-wal` y `-shm` si el servidor está activo) |
| `data/uploads/` | Archivos adjuntos, organizados en subcarpetas por comprobante |

Respaldo recomendado con el servidor detenido (o usando la API de backup de
SQLite para evitar copias inconsistentes del WAL):

```bash
# Detener el servidor y luego:
sqlite3 data/techvibe.db ".backup 'respaldo_techvibe.db'"
tar -czf respaldo_techvibe.tar.gz data/uploads
```

Para restaurar: copiar el archivo de respaldo como `data/techvibe.db`, restaurar
`data/uploads/` y arrancar de nuevo. Los CSV de `data/export/` son una copia de
solo lectura para análisis, no la fuente de verdad.

---

## 10. Notas tributarias (regímenes)

Las reglas implementadas en `app/tributario.py` son **referenciales** y sirven
para el control interno del negocio; no sustituyen la declaración oficial ante
SUNAT ni la revisión de un contador. El régimen activo se guarda en
`configuracion` (clave `regimen`) y se cambia desde `#/tributario` o con
`POST /api/tributario/regimen`. Al cambiar de régimen, el panel recalcula cuota,
IGV, renta, límites y calendario del período.

### NRUS (Nuevo RUS)

- **Límite mensual:** S/ 8 000 entre ingresos y adquisiciones; **límite anual:**
  S/ 96 000.
- **Categoría 1:** hasta S/ 5 000 → cuota S/ 20.
- **Categoría 2:** de S/ 5 001 a S/ 8 000 → cuota S/ 50.
- **Fuera de límite:** por encima de S/ 8 000 el sistema marca categoría 0 y
  recomienda evaluar el cambio de régimen.
- **Categoría aplicable:** se toma el mayor entre ventas y compras del período.
- **IGV y Renta:** no se declaran por separado; el IGV que muestra el sistema es
  **referencial** (18 % incluido en el precio).
- **Comprobantes:** solo boletas y tickets. La API rechaza facturas emitidas
  mientras el régimen activo sea NRUS.

### RER (Régimen Especial de Renta)

- **IGV mensual:** 18 %; se paga la diferencia entre el IGV de ventas y el de
  compras (si el crédito supera al débito, el pago es cero).
- **Renta:** 1.5 % de los ingresos netos (ventas sin IGV).
- **Límite:** S/ 525 000 de ingresos netos al año.
- **Comprobantes:** emite facturas y boletas; declaración mensual PDT 621.

### RMT (Régimen MYPE Tributario)

- **IGV mensual:** 18 % con la misma lógica de débito menos crédito.
- **Pago a cuenta de Renta:** 1 % de los ingresos netos del mes.
- **Renta anual estimada:** 10 % hasta 15 UIT de utilidad y 29.5 % por el exceso.
- **Límite:** 1 700 UIT de ingresos netos al año.

### Régimen General

- **IGV mensual:** 18 % con débito menos crédito.
- **Pago a cuenta de Renta:** 1.5 % de los ingresos netos (o coeficiente).
- **Renta anual:** 29.5 % sobre la renta neta.
- **Límite:** sin tope de ingresos, pero con contabilidad completa y más
  obligaciones formales.

### Reglas comunes

- **UIT referencial:** S/ 5 350, definida como constante `UIT` en
  `app/tributario.py`; se usa para el límite de 1 700 UIT del RMT y para el tramo
  de 15 UIT. Debe ajustarse cada año con el valor oficial.
- **Vencimiento:** el día depende del último dígito del RUC (0-1 → 17, 2-3 → 18,
  4-5 → 19, 6-7 → 20, 8-9 → 21) del mes siguiente; si cae sábado o domingo se
  traslada al lunes.
- **Declaraciones:** cada período cerrado guarda `regimen`, `ventas_brutas`,
  `compras`, `categoria`, `cuota`, `igv`, `renta` y `total`, además de estado,
  vencimiento, fecha de pago y constancia. El histórico conserva el régimen con
  el que se declaró aunque después se cambie el activo.
- **Facturación condicionada:** solo los regímenes que emiten facturas (RER, RMT
  y General) permiten ese tipo de comprobante; la validación existe tanto en el
  formulario como en la API.
- **Datos del negocio:** el RUC se configura en una constante de
  `app/tributario.py`; no se expone en la interfaz ni en los reportes.

---

## 11. Limitaciones conocidas

- **Un solo operador:** la autenticación es opcional y está pensada para una
  instalación local; no hay gestión de roles ni recuperación de contraseña.
- **Moneda única (PEN):** no hay conversión ni multimoneda.
- **Sin integración SUNAT:** no se emiten comprobantes electrónicos ni se envían
  declaraciones; solo se registran y controlan.
- **Cálculos tributarios referenciales:** la UIT (S/ 5 350) y las tasas están
  codificadas como referencia; deben validarse con un contador y actualizarse
  cada año.
- **Cotizador referencial:** las tarifas por ruta y por zona son editables y no
  se sincronizan con la agencia de transporte.
- **Stock aproximado:** las ventas descuentan stock, pero no hay inventario por
  lote, almacén ni valorización FIFO.
- **Reportes en memoria:** los listados y agregados se calculan en el servidor
  sobre SQLite; para volúmenes muy grandes convendría paginar en SQL.
- **Sin pruebas de integración HTTP:** las pruebas actuales cubren reglas de
  negocio puras (NRUS, IGV y cotizador).
- **Datos de demostración:** el catálogo y las operaciones iniciales son
  ficticios y deben reemplazarse antes de un uso real.
