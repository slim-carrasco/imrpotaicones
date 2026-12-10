"""Capa de acceso a datos (SQLite).

El sistema usa una única base local (``data/techvibe.db``), sin servidor de
base de datos: es portable, respaldable y suficiente para la operación de un
emprendimiento unipersonal.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Iterable

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "techvibe.db"
UPLOADS_DIR = DATA_DIR / "uploads"
EXPORT_DIR = DATA_DIR / "export"
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


def conexion() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def init_db() -> None:
    """Crea las tablas y vistas si no existen, y migra columnas nuevas."""
    with conexion() as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        columnas = {r[1] for r in conn.execute("PRAGMA table_info(declaraciones)")}
        migraciones = {
            "regimen": "TEXT NOT NULL DEFAULT 'NRUS'",
            "igv": "REAL NOT NULL DEFAULT 0",
            "renta": "REAL NOT NULL DEFAULT 0",
            "total": "REAL NOT NULL DEFAULT 0",
        }
        for nombre, ddl in migraciones.items():
            if nombre not in columnas:
                conn.execute(f"ALTER TABLE declaraciones ADD COLUMN {nombre} {ddl}")
        conn.execute("INSERT OR IGNORE INTO configuracion (clave, valor) VALUES ('regimen','NRUS')")
        conn.commit()


def query(sql: str, params: Iterable[Any] = ()) -> list[dict]:
    with conexion() as conn:
        cur = conn.execute(sql, tuple(params))
        return [dict(r) for r in cur.fetchall()]


def query_one(sql: str, params: Iterable[Any] = ()) -> dict | None:
    with conexion() as conn:
        cur = conn.execute(sql, tuple(params))
        row = cur.fetchone()
        return dict(row) if row else None


def scalar(sql: str, params: Iterable[Any] = ()) -> Any:
    with conexion() as conn:
        cur = conn.execute(sql, tuple(params))
        row = cur.fetchone()
        return row[0] if row else None


def execute(sql: str, params: Iterable[Any] = ()) -> int:
    """Ejecuta una sentencia y devuelve el lastrowid."""
    with conexion() as conn:
        cur = conn.execute(sql, tuple(params))
        conn.commit()
        return cur.lastrowid


def executemany(sql: str, rows: Iterable[Iterable[Any]]) -> None:
    with conexion() as conn:
        conn.executemany(sql, rows)
        conn.commit()


def auditoria(usuario: str, accion: str, entidad: str = "", entidad_id: int | None = None,
              detalle: str = "") -> None:
    execute(
        "INSERT INTO auditoria (usuario, accion, entidad, entidad_id, detalle) VALUES (?,?,?,?,?)",
        (usuario, accion, entidad, entidad_id, detalle),
    )
