---
title: "Software"
tags: [universidad, viii-semestre, gestion-de-proyectos, software]
created: 2026-10-22
modified: 2026-10-22
node_size: 16
---

# Software · TechVibe

**Saberes previos:** [[5.8.1.1. Trabajos/5.8.1.1. Trabajos|Trabajos]]

Aplicación web local de gestión comercial, tributaria y logística para un
emprendimiento unipersonal de tecnología. Cubre el ciclo completo: catálogo,
ventas y compras, comprobantes con adjuntos, cotización de envíos, control de
los regímenes tributarios (NRUS, RER, RMT y General), reportes y auditoría. La
documentación de instalación, API y respaldo está en
[[Software/README_TechVibe|README]].

## Stack

- **Backend:** Python 3.11+, FastAPI y Uvicorn.
- **Frontend:** HTML, CSS y JavaScript sin frameworks (SPA por hash), con
  portada Inicio, animaciones de entrada y desenfoque (`backdrop-filter`).
- **Datos:** SQLite en un solo archivo (`data/techvibe.db`), 17 tablas y 3 vistas.
- **Seguridad:** PBKDF2 para contraseñas, cookie firmada con HMAC y sesión con roles `admin` y `user`; las operaciones administrativas exigen rol `admin`.
- **Pruebas:** `unittest` sobre las reglas NRUS, IGV y el cotizador.

## Módulos

| Módulo | Función |
|--------|---------|
| Inicio | Portada `#/inicio` con accesos al panel, catálogo, tributario y envíos |
| Panel general | KPIs del mes, alertas de stock y de límite tributario |
| Catálogo | Vitrina con filtros, orden por precio/margen y disponibilidad |
| Productos | Alta, edición, stock y stock mínimo |
| Ventas | Registro con ítems, comprobante emitido, descuento de stock y visor de adjuntos |
| Compras | Registro con ítems, comprobante recibido y visor de adjuntos |
| Comprobantes | Emitidos y recibidos con adjuntos PDF/XML/imagen y visor inline |
| Envíos | Cotizador por peso, volumen y bultos; guía y estados |
| Tributario | Selector NRUS/RER/RMT/General: cuota o IGV + renta, calendario y declaraciones |
| Reportes | Ventas por período, top categorías, canales e IGV |
| Auditoría | Bitácora de acciones por usuario y entidad |

## Regímenes y facturación

El régimen activo se guarda en la tabla `configuracion` y se cambia desde el
módulo Tributario. El panel ajusta los cálculos: **NRUS** trabaja con cuota fija
(S/ 20 o S/ 50) y límites de S/ 8 000 al mes; **RER** suma IGV 18 % y renta de
1.5 %; **RMT** suma IGV y un pago a cuenta de 1 %; **General** suma IGV y 1.5 %
(o coeficiente), sin límite de ingresos. La UIT usada como referencia es
S/ 5 350. En NRUS no se emiten facturas: el sistema solo permite boletas y
tickets, y valida esa restricción tanto en el formulario como en la API.

## Adjuntos

Cada comprobante admite PDF, XML, JPG, PNG y WEBP (máx. 10 MB). Desde ventas,
compras y comprobantes, el detalle abre un visor inline con miniaturas: las
imágenes se ven con `<img>`, los PDF en un `<iframe>` y los XML como texto. Los
archivos se guardan en `data/uploads/` y se pueden abrir aparte, descargar o
eliminar.

## Entregables

- [[Software/README_TechVibe|README]] — manual técnico e instrucciones de operación.
- [[Informe_Tecnico.pdf|Informe técnico]] — documentación académica en LaTeX.
- [[Guia_Usuario.pdf|Guía de usuario]] — manual sin datos personales.
- [[Presentacion_TechVibe.pptx|Presentación]] — diapositivas del proyecto.
- [[Presentacion_TechVibe.html|Presentación web]] — versión navegable.
- [[Software_TechVibe.zip|Código comprimido]] — paquete reproducible (pendiente de regenerar con el código final).
- [[Modelo_de_Datos|Modelo de datos]] — diseño de la base y consultas.

---

**Siguiente:** [[5.8.1.1. Trabajos/5.8.1.1. Trabajos|Trabajos]]
