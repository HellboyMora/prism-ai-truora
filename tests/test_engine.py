"""Verifica la muestra ficticia y la simulación retrospectiva de PRISM."""

import unittest
from collections import Counter
from unittest.mock import patch

from execution.prism_engine import dataset, simulate, simulate_live


class PruebaMotor(unittest.TestCase):
    def test_integridad_de_muestra(self):
        datos = dataset()
        casos = datos["checks"]
        mensajes = datos["messages"]
        self.assertEqual([c["id"] for c in casos], [f"V-{i:03d}" for i in range(1, 201)])
        self.assertEqual(len(mensajes), 23)
        self.assertEqual(len({m["id"] for m in mensajes}), 23)
        self.assertEqual(len({m["text"] for m in mensajes}), 23)
        for c in casos:
            for campo in ("seconds", "backupSeconds", "cost"):
                self.assertIs(type(c[campo]), int)
                self.assertGreater(c[campo], 0)
        self.assertEqual(datos, dataset())
        casos[0]["seconds"] = -1
        mensajes.clear()
        self.assertGreater(dataset()["checks"][0]["seconds"], 0)
        self.assertEqual(len(dataset()["messages"]), 23)

    def test_reclamos_y_demoras_sin_reclamo(self):
        datos = dataset()
        casos = datos["checks"]
        tardias = {c["id"] for c in casos if c["seconds"] > 120}
        descargas = {c["id"] for c in casos if c["downloadIssue"]}
        self.assertEqual(len(tardias), 48)
        self.assertEqual(descargas, {"V-002", "V-054", "V-099", "V-161"})
        self.assertFalse(descargas & tardias)
        self.assertEqual({(c["provider"], c["source"]) for c in casos if c["id"] in tardias},
                         {("Andes", "Registro vial")})
        conteos = Counter(m["checkId"] for m in datos["messages"])
        self.assertEqual(sum(conteos[i] for i in descargas), 20)
        self.assertEqual(set(conteos) - descargas, {"V-018", "V-042", "V-107"})
        self.assertEqual(len(tardias - conteos.keys()), 45)

    def test_presupuesto_inicial(self):
        r = simulate()
        self.assertEqual(r["baseline"], 152)
        self.assertEqual(r["attempts"], 36)
        self.assertEqual(r["recovered"], 30)
        self.assertEqual(r["after"], 182)
        self.assertEqual(r["remaining"], 18)
        self.assertEqual(r["extraCost"], 3600)

    def test_plazos_presupuestos_y_limites_inclusivos(self):
        casos = dataset()["checks"]
        for plazo in (1, 60, 120, 180, 999, casos[0]["seconds"], casos[2]["backupSeconds"]):
            for presupuesto in (0, 99, 100, 3599, 3600, 4800, 50000):
                with self.subTest(plazo=plazo, presupuesto=presupuesto):
                    r = simulate(plazo, presupuesto)
                    tardias = sorted(c["id"] for c in casos if c["seconds"] > plazo)
                    intentos = tardias[:presupuesto // 100]
                    recuperadas = [c["id"] for c in casos
                                   if c["id"] in intentos and c["backupSeconds"] <= plazo]
                    self.assertEqual(r["lateIds"], tardias)
                    self.assertEqual(r["attemptedIds"], intentos)
                    self.assertEqual(r["recoveredIds"], recuperadas)
                    self.assertEqual(r["attempts"], len(intentos))
                    self.assertEqual(r["recovered"], len(recuperadas))
                    self.assertEqual(r["extraCost"], 100 * len(intentos))
                    self.assertEqual(r["baseline"], 200 - len(tardias))
                    self.assertEqual(r["after"], r["baseline"] + len(recuperadas))
                    self.assertEqual(r["remaining"], 200 - r["after"])

    def test_entradas_invalidas(self):
        for valor in (-1, 2.5, "5", None, True, False):
            with self.assertRaises(ValueError):
                simulate(threshold=valor)
            with self.assertRaises(ValueError):
                simulate(budget=valor)
            with self.assertRaises(ValueError):
                simulate_live(budget=valor)
        with self.assertRaises(ValueError):
            simulate(threshold=0)

    def test_respaldo_desde_el_inicio(self):
        r = simulate_live()
        self.assertEqual(set(r), set(simulate()) | {"eligible"})
        self.assertEqual(r["eligible"], 121)
        self.assertEqual(r["baseline"], 152)
        self.assertEqual(r["attempts"], 36)
        self.assertEqual(r["recovered"], 13)
        self.assertEqual(r["after"], 165)
        self.assertEqual(r["remaining"], 35)
        self.assertEqual(r["extraCost"], 3600)
        primero = simulate_live(100)
        self.assertEqual(primero["attemptedIds"], ["V-002"])
        self.assertEqual(primero["extraCost"], 100)
        self.assertEqual(primero["recovered"], 0)

    def test_cupo_y_proveedor_del_respaldo(self):
        casos = dataset()["checks"]
        elegibles = sorted(c["id"] for c in casos if c["provider"] == "Andes")
        tardias = sorted(c["id"] for c in casos if c["seconds"] > 120)
        for presupuesto in (0, 99, 100, 201, 3599, 3600, 12099, 12100, 99999):
            with self.subTest(presupuesto=presupuesto):
                r = simulate_live(presupuesto)
                intentos = elegibles[:presupuesto // 100]
                recuperadas = [c["id"] for c in casos if c["id"] in intentos
                               and c["id"] in tardias and c["backupSeconds"] <= 120]
                self.assertEqual(r["attemptedIds"], intentos)
                self.assertEqual(r["lateIds"], tardias)
                self.assertEqual(r["recoveredIds"], recuperadas)
                self.assertEqual(r["extraCost"], 100 * len(intentos))
                self.assertEqual(r["after"], 152 + len(recuperadas))
                self.assertEqual(r["remaining"], 48 - len(recuperadas))

    def test_eleccion_independiente_de_los_tiempos(self):
        esperado = simulate_live()["attemptedIds"]
        alterados = dataset()
        alterados["checks"].reverse()
        for caso in alterados["checks"]:
            caso["seconds"] = 121
            caso["backupSeconds"] = 120
        with patch("execution.prism_engine.dataset", return_value=alterados):
            r = simulate_live()
        self.assertEqual(r["attemptedIds"], esperado)
        self.assertEqual(r["recoveredIds"], esperado)


if __name__ == "__main__":
    unittest.main()
