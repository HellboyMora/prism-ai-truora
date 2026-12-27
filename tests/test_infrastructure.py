"""Aislamiento entre evaluadores, límites de la segunda opinión y rutas de respaldo."""
import json
import os
import unittest
from http.cookiejar import CookieJar
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from urllib.request import build_opener, HTTPCookieProcessor, Request, ProxyHandler

import server
from execution import prism_flow


class InfraTests(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, {
            "PRISM_DB_PATH":str(Path(tmp)/"test.db"),"SUPABASE_SECRET_KEY":"","SUPABASE_URL":"",
            "PRISM_N8N_URL":"","GEMINI_API_KEY":"","PRISM_GEMINI_MODEL":""
        }))
        self.enterContext(patch.object(server.Handler,"log_message"))
        server.REVIEWS.clear()
        self.addCleanup(server.REVIEWS.clear)
        srv=server.ThreadingHTTPServer(("127.0.0.1",0),server.Handler)
        self.addCleanup(srv.server_close)
        Thread(target=srv.serve_forever,kwargs={"poll_interval":0.05},daemon=True).start()
        self.addCleanup(srv.shutdown)
        self.url="http://127.0.0.1:%s/api/" % srv.server_port

    def send(self, client, route, data=None):
        req=Request(self.url+route, data=json.dumps(data).encode() if data else None,
                    headers={"Content-Type":"application/json"})
        with client.open(req,timeout=6) as res:
            return json.load(res)

    def test_live_case_stream(self):
        client = build_opener(ProxyHandler({}), HTTPCookieProcessor(CookieJar()))
        req = Request(self.url+"resolve", data=b'{"stream":true}', headers={"Content-Type":"application/json"})
        with client.open(req, timeout=10) as res:
            events = [json.loads(line) for line in res]
        self.assertEqual([e["stage"] for e in events[:-1]],["classify","verify","detect","simulate","recommend","save"])
        case = events[-1]["result"]
        self.assertEqual(case["outputs"]["recovered"], 13)
        self.assertGreaterEqual(case["elapsedMs"], 0)
        self.assertEqual(len(self.send(client, "history")), 1)
        self.assertEqual(self.send(client,"follow",{"id":case["id"],"read":True}), case["task"])

    def test_batch_private(self):
        client = build_opener(ProxyHandler({}), HTTPCookieProcessor(CookieJar()))
        sample = Path("public/prism-ejemplo.csv").read_text(encoding="utf8")
        with patch("execution.prism_ai._gemini", side_effect=AssertionError), patch.object(prism_flow.Store, "save", side_effect=AssertionError):
            result = self.send(client,"comments",{"csv":"\ufeff"+sample})
        self.assertEqual(result["counts"],{"demora":3,"descarga":2,"otro":1})
        self.assertFalse(server.REVIEWS)

    def test_rejected_batch(self):
        from execution.prism_comments import classify_csv
        for value in ["",None,"\ufeff","\n","comentario","comentario\n=SUM(A1)","comentario\ncorreo@ejemplo.test",
                      "comentario\n123 456 789 hola","comentario\n"+"Demora\n"*101,"nombre,comentario\nSara,demora",
                      "comentario\n\"texto sin cerrar","comentario\nHola, dos columnas"]:
            with self.subTest(value=str(value)[:30]), self.assertRaises(ValueError):
                classify_csv(value)

    def test_decisions_per_browser(self):
        a,b=[build_opener(ProxyHandler({}),HTTPCookieProcessor(CookieJar())) for _ in range(2)]
        self.send(a,"decision",{"choice":"review","budget":0})
        self.assertEqual([],self.send(b,"history"))
        rows=self.send(a,"history")
        self.assertEqual(1,len(rows))
        self.assertNotIn("session",rows[0]["inputs"])

    def test_quotas(self):
        a=build_opener(ProxyHandler({}),HTTPCookieProcessor(CookieJar()))
        for _ in range(5):
            self.send(a,"analyze",{"text":"El archivo no me llegó","compareGemini":True})
        with self.assertRaises(HTTPError) as e:
            self.send(a,"analyze",{"text":"El archivo no me llegó","compareGemini":True})
        self.assertEqual(429,e.exception.code)
        self.assertEqual("incierto", self.send(a,"analyze",{"text":"El archivo no me llegó"})["category"])

    def test_invalid_reference_before_review(self):
        client=build_opener(ProxyHandler({}))
        with patch.object(server,"route") as flow, self.assertRaises(HTTPError) as e:
            self.send(client,"analyze",{"text":"V-001 demora","checkId":"V-003","compareGemini":True})
        self.assertEqual(400,e.exception.code)
        flow.assert_not_called()
        self.assertFalse(server.REVIEWS)

    def test_demo_access(self):
        import base64
        client=build_opener(ProxyHandler({}))
        with patch.dict(os.environ,{"PRISM_DEMO_PASSWORD":"test-only"}):
            for path in ("sample","history"):
                with self.assertRaises(HTTPError) as e:
                    self.send(client,path)
                self.assertEqual(401,e.exception.code)
            client.addheaders=[("Authorization","Basic "+base64.b64encode(b"prism:test-only").decode())]
            self.assertEqual(200,len(self.send(client,"sample")["checks"]))
            with self.assertRaises(HTTPError) as e:
                self.send(client,"internal/analyze",{"guided":True})
            self.assertEqual(403,e.exception.code)

    def test_closed_local_webhook(self):
        with patch.dict(os.environ,{"PRISM_N8N_URL":"http://127.0.0.1:5679/webhook/prism","PRISM_N8N_TOKEN":"fake"}):
            with patch("urllib.request.urlopen", side_effect=URLError(ConnectionRefusedError())):
                result=prism_flow.route({"guided":True})
                self.assertEqual(len(result["silent"]),45)
                self.assertIn("Python",result["flow"])

    def test_human_review_on_conflict(self):
        with patch.object(prism_flow, "second_opinion", return_value={"available":True,"category":"descarga"}):
            result=prism_flow.analyze({"text":"El informe tarda demasiado","checkId":"V-003","compareGemini":True})
            self.assertEqual(result["status"],"review")
