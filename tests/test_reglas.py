"""Pruebas de las reglas de negocio de TechVibe.

Se ejecutan desde la carpeta ``Software``:

    ./.venv/bin/python -m unittest discover -s tests -v

No requieren la base de datos: las reglas tributarias son funciones puras y el
cotizador se prueba con tarifas y agencias simuladas.
"""
from __future__ import annotations

import os
import sys
import unittest
from datetime import date
from unittest import mock

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from app import envios, tributario  # noqa: E402


# ---------------------------------------------------------------------------
# Datos simulados para el cotizador
# ---------------------------------------------------------------------------
TARIFA_SIMULADA = {
    "peso": 5.0,          # S/ por kg
    "volumen": 100.0,     # S/ por m3
    "caja_aerea": 0.35,
    "sobre": 8.0,
    "cajapaquetexxs": 8.0,
    "cajapaquetexs": 10.0,
    "cajapaquetes": 12.0,
    "cajapaquetem": 14.0,
    "cajapaquetel": 10.0,  # mínimo usado por el paquete "custom"
}

AGENCIAS_SIMULADAS = {
    1: {"id": 1, "departamento": "PUNO", "provincia": "SAN ROMAN",
        "zona": "JULIACA", "lugar": "Agencia origen", "direccion": "",
        "latitud": None, "longitud": None},
    2: {"id": 2, "departamento": "LIMA", "provincia": "LIMA",
        "zona": "LIMA", "lugar": "Agencia destino", "direccion": "",
        "latitud": None, "longitud": None},
}


def _agencia(agencia_id: int):
    return AGENCIAS_SIMULADAS.get(int(agencia_id))


def _tarifa(origen_id: int, destino_id: int, modo: str):
    return dict(TARIFA_SIMULADA), "ruta"


class ReglasTributariasTest(unittest.TestCase):
    """NRUS: categorías, cuota e IGV referencial."""

    def test_categoria_hasta_5000(self):
        r = tributario.categoria(4000.0, 0.0)
        self.assertEqual(r["categoria"], 1)
        self.assertEqual(r["cuota"], 20.0)
        self.assertTrue(r["dentro_limite"])
        self.assertEqual(r["exceso"], 0.0)

    def test_categoria_entre_5001_y_8000(self):
        r = tributario.categoria(6000.0, 0.0)
        self.assertEqual(r["categoria"], 2)
        self.assertEqual(r["cuota"], 50.0)
        self.assertTrue(r["dentro_limite"])

    def test_categoria_limite_exacto(self):
        self.assertEqual(tributario.categoria(5000.0, 0.0)["categoria"], 1)
        self.assertEqual(tributario.categoria(8000.0, 0.0)["categoria"], 2)
        self.assertEqual(tributario.categoria(8000.0, 0.0)["cuota"], 50.0)

    def test_categoria_fuera_de_limite(self):
        r = tributario.categoria(8200.0, 0.0)
        self.assertEqual(r["categoria"], 0)
        self.assertEqual(r["cuota"], 0.0)
        self.assertFalse(r["dentro_limite"])
        self.assertAlmostEqual(r["exceso"], 200.0, places=2)

    def test_categoria_usa_el_mayor_entre_ventas_y_compras(self):
        r = tributario.categoria(3000.0, 6000.0)
        self.assertEqual(r["categoria"], 2)
        self.assertEqual(r["mayor"], 6000.0)

    def test_igv_incluido_118(self):
        base, igv = tributario.igv_incluido(118.0)
        self.assertAlmostEqual(base, 100.0, places=2)
        self.assertAlmostEqual(igv, 18.0, places=2)
        self.assertAlmostEqual(base + igv, 118.0, places=2)

    def test_igv_incluido_importe_cero(self):
        self.assertEqual(tributario.igv_incluido(0), (0.0, 0.0))

    def test_dia_vencimiento_por_ultimo_digito(self):
        esperado = {0: 17, 1: 17, 2: 18, 3: 18, 4: 19,
                    5: 19, 6: 20, 7: 20, 8: 21, 9: 21}
        for digito, dia in esperado.items():
            with self.subTest(digito=digito):
                ruc = f"2000000000{digito}"
                self.assertEqual(tributario.dia_vencimiento(ruc), dia)

    def test_vencimiento_es_el_mes_siguiente(self):
        # RUC terminado en 2 → día 18; el período 2026-01 vence el 2026-02-18.
        self.assertEqual(tributario.vencimiento("2026-01", "20000000002"),
                         "2026-02-18")

    def test_vencimiento_traslada_fin_de_semana(self):
        # 2026-10-17 es sábado → se traslada al lunes 19.
        vence = tributario.vencimiento("2026-09", "20000000000")
        self.assertEqual(date.fromisoformat(vence).weekday() < 5, True)
        self.assertEqual(vence, "2026-10-19")


class CotizadorTest(unittest.TestCase):
    """Fórmula: precio = max(peso·tarifa, volumen·tarifa, mínimo)."""

    def setUp(self):
        self._p_tarifa = mock.patch.object(envios, "tarifa", side_effect=_tarifa)
        self._p_agencia = mock.patch.object(envios, "agencia", side_effect=_agencia)
        self._p_tarifa.start()
        self._p_agencia.start()
        self.addCleanup(self._p_tarifa.stop)
        self.addCleanup(self._p_agencia.stop)

    def test_gana_el_volumen(self):
        r = envios.cotizar(1, 2, modo="terrestre", tipo_paquete="custom",
                           peso=3, largo=100, ancho=100, alto=100, bultos=1)
        self.assertAlmostEqual(r["volumen"], 1.0, places=4)
        self.assertAlmostEqual(r["costo_volumen"], 100.0, places=2)
        self.assertAlmostEqual(r["minimo"], 10.0, places=2)
        self.assertEqual(r["unitario"], 100)
        self.assertEqual(r["total"], 100)
        self.assertEqual(r["factor"], "Volumen")

    def test_gana_el_peso(self):
        r = envios.cotizar(1, 2, modo="terrestre", tipo_paquete="custom",
                           peso=40, largo=10, ancho=10, alto=10, bultos=1)
        self.assertAlmostEqual(r["costo_peso"], 200.0, places=2)
        self.assertAlmostEqual(r["costo_volumen"], 0.1, places=2)
        self.assertEqual(r["unitario"], 200)
        self.assertEqual(r["factor"], "Peso")

    def test_gana_el_minimo(self):
        r = envios.cotizar(1, 2, modo="terrestre", tipo_paquete="custom",
                           peso=1, largo=10, ancho=10, alto=10, bultos=3)
        self.assertAlmostEqual(r["costo_peso"], 5.0, places=2)
        self.assertAlmostEqual(r["costo_volumen"], 0.1, places=2)
        self.assertAlmostEqual(r["minimo"], 10.0, places=2)
        self.assertEqual(r["unitario"], 10)
        self.assertEqual(r["total"], 30)

    def test_minimo_del_tipo_de_paquete(self):
        r = envios.cotizar(1, 2, modo="terrestre", tipo_paquete="cajapaquetes",
                           peso=1, largo=30, ancho=20, alto=12, bultos=4)
        self.assertAlmostEqual(r["minimo"], 12.0, places=2)
        self.assertEqual(r["unitario"], 12)
        self.assertEqual(r["total"], 48)

    def test_total_por_bultos(self):
        r = envios.cotizar(1, 2, modo="terrestre", tipo_paquete="cajapaquetem",
                           peso=2, largo=30, ancho=24, alto=20, bultos=5)
        self.assertEqual(r["total"], r["unitario"] * 5)

    def test_bultos_nunca_es_cero(self):
        r = envios.cotizar(1, 2, modo="terrestre", tipo_paquete="cajapaquetem",
                           peso=2, bultos=0)
        self.assertEqual(r["bultos"], 1)

    def test_fuente_tarifa_y_agencias(self):
        r = envios.cotizar(1, 2, modo="terrestre")
        self.assertEqual(r["fuente_tarifa"], "ruta")
        self.assertEqual(r["origen"]["id"], 1)
        self.assertEqual(r["destino"]["id"], 2)
        self.assertEqual(r["region"], "costa")

    def test_aereo_usa_factor_k(self):
        r = envios.cotizar(1, 2, modo="aereo", tipo_paquete="custom",
                           peso=10, largo=10, ancho=10, alto=10, bultos=2)
        # k = 7.5 + 0.35 = 7.85 → volumen 1000 cm³ · 7.85 / 6000 ≈ 1.31
        self.assertAlmostEqual(r["costo_volumen"], 1.31, places=2)
        self.assertAlmostEqual(r["costo_peso"], 78.5, places=2)
        self.assertEqual(r["unitario"], 78)
        self.assertEqual(r["total"], 156)


if __name__ == "__main__":
    unittest.main(verbosity=2)
