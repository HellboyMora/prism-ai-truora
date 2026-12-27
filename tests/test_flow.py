"""Flujo local reproducible con SQLite temporal y sin acceso a la red."""

import io
import json
import os
import sqlite3
import unittest
from collections import Counter
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from execution import prism_flow as flow
from execution.prism_ai import LOCAL_MODEL
from execution.prism_engine import dataset
from execution.prism_store import Store, StoreError


class PruebaFlujo(unittest.TestCase):
    def setUp(self):
        carpeta = self.enterContext(TemporaryDirectory())
        self.ruta = Path(carpeta) / "flujo.sqlite"
        self.enterContext(patch.dict(os.environ, {"PRISM_DB_PATH": str(self.ruta)}, clear=True))
        self.enterContext(patch("socket.create_connection", side_effect=AssertionError("Red bloqueada")))
        self.http = self.enterContext(patch("urllib.request.urlopen",
                                            side_effect=AssertionError("HTTP bloqueado")))
        self.assertEqual(Store().mode, "sqlite")

    def registros(self):
        with closing(sqlite3.connect(self.ruta)) as db:
            filas = db.execute("SELECT id, kind, inputs, outputs FROM prism_runs ORDER BY rowid")
            return [(uid, tipo, json.loads(i), json.loads(o)) for uid, tipo, i, o in filas]

    def test_recorrido_guiado_y_evidencia_guardada(self):
        r = flow.route({"guided": True})
        self.assertEqual(r["model"], LOCAL_MODEL)
        self.assertEqual(Counter(m["category"] for m in r["messages"]),
                         {"demora": 3, "descarga": 20})
        for m in r["messages"]:
            self.assertTrue(m["evidence"])
            self.assertIn(m["evidence"], m["text"])
        self.assertEqual(r["downloads"], ["V-002", "V-054", "V-099", "V-161"])
        self.assertEqual(len(r["late"]), 48)
        self.assertEqual(len(r["silent"]), 45)
        self.assertEqual(r["finding"], {"provider": "Andes", "source": "Registro vial",
                                         "count": 48, "exposures": 121, "priority": "demora"})
        self.assertEqual(r["silent"], sorted(set(r["late"]) - {"V-018", "V-042", "V-107"}))
        [(uid, tipo, entrada, salida)] = self.registros()
        self.assertEqual((uid, tipo, entrada), (r["runId"], "guided", dataset()))
        self.assertEqual({**salida, "runId": uid}, r)
        self.assertEqual(Store().history(), [])
        self.http.assert_not_called()

    def test_comentarios_con_y_sin_evidencia(self):
        casos = [
            ("La verificación está muy lenta", "V-003", "demora", "match"),
            ("La verificación está muy lenta", "V-001", "demora", "mismatch"),
            ("El botón de descarga no responde", "V-002", "descarga", "match"),
            ("El botón de descarga no responde", "V-003", "descarga", "mismatch"),
            ("Se duplicó el cobro", "V-003", "otro", "review"),
            ("No puedo descargar el resultado", "", "descarga", "review"),
            ("La consulta tarda una eternidad. El PDF falla.", "", "incierto", "review"),
        ]
        for texto, ref, clase, estado in casos:
            with self.subTest(texto=texto, ref=ref):
                r = flow.route({"text": texto, "checkId": ref})
                self.assertEqual((r["category"], r["status"]), (clase, estado))
                self.assertEqual(r["check"]["id"] if ref else r["check"], ref or None)
                self.assertTrue(r["reason"] and r["action"])
                uid, tipo, entrada, salida = self.registros()[-1]
                self.assertEqual((uid, tipo), (r["runId"], "experiment"))
                self.assertEqual(entrada, {"text": texto, "check": r["check"]})
                self.assertEqual({**salida, "runId": uid}, r)

    def test_comparacion_solo_con_permiso_y_sin_registros(self):
        os.environ.update(GEMINI_API_KEY="mock", PRISM_GEMINI_MODEL="gemini-test")
        flow.analyze({"guided": True, "compareGemini": True})
        payload = {"text": "V-003. La verificación está muy lenta.", "checkId": "V-003"}
        base = flow.analyze(payload)
        self.assertNotIn("review", base)
        self.assertNotIn("review", flow.analyze({**payload, "compareGemini": "true"}))
        self.http.assert_not_called()
        opinion = {"index": 0, "category": "incierto", "evidence": "muy lenta",
                   "confidence": .33, "clarification": "etapa"}
        candidate = {"finishReason": "STOP", "content": {"parts": [{"text": json.dumps([opinion])}]}}
        self.http.side_effect = [io.BytesIO(json.dumps({"candidates": [candidate]}).encode())]
        result = flow.analyze({**payload, "compareGemini": True})
        self.http.assert_called_once()
        body = json.loads(self.http.call_args.args[0].data)
        self.assertEqual(json.loads(body["contents"][0]["parts"][0]["text"]),
                         [{"index": 0, "text": ". La verificación está muy lenta."}])
        self.assertTrue(result["review"]["available"])
        self.assertEqual(result["review"]["category"], "incierto")
        self.assertTrue(result["review"]["question"].endswith("?"))
        self.assertEqual(self.registros()[-1][-1]["review"], result["review"])
        self.assertEqual(result["status"], "review")
        self.assertIn("Pregunta", result["action"])
        for k in ("category", "model", "check", "reason"):
            self.assertEqual(result[k], base[k])

    def test_comparacion_no_disponible(self):
        payload = {"text": "Mi informe tarda demasiado", "compareGemini": True}
        self.assertEqual(flow.analyze(payload)["review"], {"available": False})
        self.http.assert_not_called()
        os.environ.update(GEMINI_API_KEY="mock", PRISM_GEMINI_MODEL="gemini-test")
        self.http.side_effect = TimeoutError()
        result = flow.analyze(payload)
        self.assertEqual(result["review"], {"available": False})
        self.assertEqual(result["model"], LOCAL_MODEL)
        self.assertEqual(result["status"], "review")
        self.http.assert_called_once()

    def test_experimento_no_modifica_muestra(self):
        antes = flow.route({"guided": True})
        r = flow.route({"text": "v-003. La verificación está muy lenta."})
        self.assertEqual((r["check"]["id"], r["status"]), ("V-003", "match"))
        despues = flow.route({"guided": True})
        self.assertNotEqual(antes.pop("runId"), despues.pop("runId"))
        self.assertEqual(antes, despues)
        self.assertIn("V-003", despues["silent"])

    def test_entradas_invalidas_no_se_guardan(self):
        for payload in ({}, {"text": None}, {"text": 42}, {"text": "    hola   "},
                        {"text": "a" * 601}, {"text": "V-000"}, {"text": "V-201"},
                        {"text": "V-001 y V-002"}, {"text": "V-001", "checkId": "V-002"},
                        {"text": "Hola aquí", "checkId": []}, {"text": "Hola aquí", "checkId": "V-999"}):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                flow.route(payload)
        self.assertEqual(self.registros(), [])

    def test_simulacion_y_decisiones(self):
        escenario = flow.simulate({})
        self.assertEqual((escenario["attempts"], escenario["recovered"], escenario["after"]),
                         (36, 13, 165))
        self.assertEqual(flow.simulate({"budget": 0})["after"], 152)
        self.assertEqual(flow.simulate({"budget": 20000})["extraCost"], 12100)
        self.assertEqual(self.registros(), [])
        piloto = flow.decide({"choice": "pilot", "recovered": 9999})
        revision = flow.decide({"choice": "review", "budget": 0})
        filas = Store().history()
        self.assertEqual([f["id"] for f in filas], [revision["id"], piloto["id"]])
        self.assertEqual(filas[0]["outputs"], flow.simulate({"budget": 0}))
        self.assertEqual(filas[1]["inputs"], {"choice": "pilot", "budget": 3600,
                                             "limit": 120, "sample": "mensajeros-v1"})
        self.assertEqual(filas[1]["outputs"], escenario)

    def test_decisiones_invalidas_no_se_guardan(self):
        for presupuesto in (-100, 99, 20001, 20100, 100.0, False, None, "100"):
            with self.subTest(presupuesto=presupuesto), self.assertRaises(ValueError):
                flow.decide({"choice": "review", "budget": presupuesto})
        for opciones in ({}, {"choice": "no"}, {"choice": "pilot", "budget": 0},
                         {"choice": "pilot", "budget": 100}):
            with self.subTest(opciones=opciones), self.assertRaises(ValueError):
                flow.decide(opciones)
        self.assertEqual(self.registros(), [])

    def test_falla_de_guardado_no_confirma_resultados(self):
        with patch.object(Store, "save", side_effect=StoreError("SQLite no disponible")):
            with self.assertRaises(StoreError):
                flow.route({"text": "No puedo descargar el resultado"})
            with self.assertRaises(StoreError):
                flow.decide({"choice": "pilot"})
        self.assertEqual(self.registros(), [])

    def test_predicciones_incompletas_no_se_guardan(self):
        with patch.object(flow, "classify_batch", return_value=[]):
            with self.assertRaises(ValueError):
                flow.route({"guided": True})
        self.assertEqual(self.registros(), [])

    def test_webhook_simulado_devuelve_el_resultado_confirmado(self):
        config = {"PRISM_N8N_URL": "https://prueba.invalid", "PRISM_N8N_TOKEN": "ficticio"}
        entrada = {"text": "¿Por qué tarda tanto?"}
        salida = {"runId": "prueba-local", "category": "demora", "status": "review"}
        self.http.side_effect = [io.BytesIO(json.dumps(salida).encode())]
        with patch.object(flow.os, "getenv", side_effect=config.get):
            self.assertEqual(flow.route(entrada), salida)
        self.http.assert_called_once()
        peticion = self.http.call_args.args[0]
        self.assertEqual(peticion.get_method(), "POST")
        self.assertEqual(json.loads(peticion.data), entrada)
        self.assertEqual(self.registros(), [])

    def test_webhook_sin_configuracion_valida_no_envia(self):
        os.environ["PRISM_N8N_URL"] = "https://prueba.invalid"
        with self.assertRaises(RuntimeError):
            flow.route({"guided": True})
        self.http.assert_not_called()
        self.assertEqual(self.registros(), [])

    def test_webhook_simulado_sin_confirmacion_no_duplica_el_analisis(self):
        # Sustituye las lecturas de configuración y el transporte. No usa credenciales.
        config = {"PRISM_N8N_URL": "https://prueba.invalid", "PRISM_N8N_TOKEN": "ficticio"}
        with patch.object(flow.os, "getenv", side_effect=config.get):
            for error in (TimeoutError(), io.BytesIO(b"{"), io.BytesIO(b"{}"), io.BytesIO(b"[]")):
                self.http.reset_mock()
                self.http.side_effect = [error]
                with self.subTest(error=error), self.assertRaisesRegex(RuntimeError, "no confirmó"):
                    flow.route({"guided": True})
                self.http.assert_called_once()
        self.assertEqual(self.registros(), [])


if __name__ == "__main__":
    unittest.main()
