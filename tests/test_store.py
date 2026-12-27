"""Comprobaciones aisladas. No requieren Supabase ni una instancia de n8n."""

import io
import json
import os
import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit
from uuid import UUID

from execution.prism_store import Store, StoreError


class StoreTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "demo" / "prism.db"
        env = patch.dict(os.environ, {
            "SUPABASE_URL": "", "SUPABASE_SECRET_KEY": "",
            "PRISM_DB_PATH": str(self.path),
        })
        env.start()
        self.addCleanup(env.stop)

    def test_local_round_trip(self):
        store = Store()
        self.assertEqual(store.mode, "sqlite")
        self.assertEqual(store.history(), [])
        store.save("analysis", {"text": "demora"}, {"count": 48})
        store.save("decision", {"budget": 0}, {"recovered": 0})
        data = {"id": "V-001", "texto": "¡Aún no llegó!"}
        result = {"pruebas": ["V-001"], "recovered": 30}
        uid = store.save("decision", data, result)
        self.assertEqual(str(UUID(uid)), uid)
        history = Store().history()
        self.assertEqual(len(history), 2)
        self.assertEqual(history[:1], store.history(1))
        self.assertEqual(history[0]["id"], uid)
        self.assertEqual(history[0]["inputs"], data)
        self.assertEqual(history[0]["outputs"], result)
        self.assertTrue(history[0]["created_at"].endswith("+00:00"))
        self.assertEqual(store.history(0), [])
        with self.assertRaises(ValueError):
            store.history(-1)
        db = sqlite3.connect(self.path)
        try:
            self.assertEqual(db.execute("select count(*) from prism_runs").fetchone()[0], 3)
        finally:
            db.close()

    def test_partial_or_invalid_configuration(self):
        os.environ["SUPABASE_SECRET_KEY"] = "sb_secret_example"
        for url in ("", "http://example.org", "https://example.org/rest/v1"):
            os.environ["SUPABASE_URL"] = url
            with self.assertRaises(StoreError):
                Store()
        self.assertFalse(self.path.exists())

    def remote(self):
        os.environ.update(SUPABASE_URL="https://demo.supabase.co/",
                          SUPABASE_SECRET_KEY="sb_secret_example")
        return Store()

    def test_supabase_request(self):
        store = self.remote()
        self.assertEqual(store.mode, "supabase")
        with patch.object(store._opener, "open", return_value=io.BytesIO()) as request:
            uid = store.save("decision", {"id": "V-001"}, {"recovered": 1})
            posted = request.call_args.args[0]
            body = json.loads(posted.data)
            self.assertEqual(posted.get_method(), "POST")
            self.assertEqual(posted.full_url, "https://demo.supabase.co/rest/v1/prism_runs")
            self.assertEqual(posted.get_header("Apikey"), "sb_secret_example")
            self.assertIsNone(posted.get_header("Authorization"))
            self.assertEqual(body["id"], uid)
            self.assertNotIn("sb_secret_example", repr(body))
            self.assertGreater(request.call_args.kwargs["timeout"], 0)
            request.return_value = io.BytesIO(json.dumps([body]).encode())
            self.assertEqual(store.history(4), [body])
            params = parse_qs(urlsplit(request.call_args.args[0].full_url).query)
            self.assertEqual(params["kind"], ["eq.decision"])
            self.assertEqual(params["limit"], ["4"])
            self.assertEqual(params["order"], ["created_at.desc"])
        self.assertFalse(self.path.exists())

    def test_remote_errors_are_redacted(self):
        store = self.remote()
        for failure in [TimeoutError("sb_secret_example"),
                        HTTPError(store._url, 403, "sb_secret_example", {}, None)]:
            with patch.object(store._opener, "open", side_effect=failure):
                with self.assertRaises(StoreError) as exc:
                    store.history()
                self.assertNotIn("sb_secret_example", str(exc.exception))
        self.assertFalse(self.path.exists())

    def test_n8n_contract(self):
        workflow = Path(__file__).resolve().parents[1] / "orchestration" / "prism.json"
        data = json.loads(workflow.read_text(encoding="utf-8"))
        self.assertFalse(data["active"])
        nodes = data["nodes"]
        self.assertEqual(len(nodes), 5)
        for i, expected in enumerate([[1], [2, 3], [4], [4]]):
            edges = data["connections"][nodes[i]["name"]]["main"]
            self.assertEqual([edge[0]["node"] for edge in edges], [nodes[k]["name"] for k in expected])
        first, choice, guide, experiment, response = [n["parameters"] for n in nodes]
        self.assertIn("guided === true", choice["conditions"]["conditions"][0]["leftValue"])
        self.assertEqual(first["path"], "prism")
        self.assertEqual(first["httpMethod"], "POST")
        self.assertEqual(first["authentication"], "headerAuth")
        self.assertEqual(first["responseMode"], "responseNode")
        for call in (guide, experiment):
            self.assertEqual(call["method"], "POST")
            self.assertEqual(call["genericAuthType"], "httpHeaderAuth")
            self.assertEqual(urlsplit(call["url"]).path, "/api/internal/analyze")
        self.assertEqual(json.loads(guide["jsonBody"]), {"guided": True})
        self.assertIn("compareGemini === true", experiment["jsonBody"])
        self.assertEqual(response["respondWith"], "firstIncomingItem")


if __name__ == "__main__":
    unittest.main()
