"""Comportamiento del seguimiento al comparar o repetir simulaciones."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
from execution import prism_flow as flow
from execution.prism_store import Store


class TrackingTests(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, {
            "PRISM_DB_PATH":str(Path(folder)/"test.db"), "SUPABASE_SECRET_KEY":"",
            "SUPABASE_URL":"", "PRISM_N8N_URL":"", "GEMINI_API_KEY":""
        }))
        self.db=Store()
        self.params={"choice":"pilot","budget":3600,"ceiling":300}

    def test_repeat_preserves_closure_and_date(self):
        original=flow.resolve_case("first")
        note={**original["task"],"result":"Resultado de la prueba","status":"Cerrado","date":"2027-01-25"}
        flow.follow({"id":original["id"],**note},"first")
        again=flow.resolve_case("first")
        self.assertEqual(original["id"],again["id"])
        self.assertEqual(original["created_at"],again["created_at"])
        self.assertEqual(again["task"],note)
        self.assertTrue(again["reused"])
        self.assertEqual(len(self.db.history(session="first")),1)
        self.assertEqual(flow.proposals(self.db,"other"),[])
        with self.assertRaises(ValueError):
            flow.follow({"id":again["id"],"read":True},"other")

    def test_previous_duplicates_keep_manual_edits(self):
        r=flow.resolve_case("one")
        flow.follow({"id":r["id"],**r["task"],"owner":"Soporte","status":"En curso"},"one")
        prior=self.db.history(session="one")[0]
        for _ in range(14):
            uid=self.db.save("decision",prior["inputs"],prior["outputs"])
            self.db.save("follow",{"parent":uid,"session":"one"},r["task"])
        current=flow.proposals(self.db,"one")
        self.assertEqual(len(current),1)
        self.assertEqual(current[0]["task"]["owner"],"Soporte")
        self.assertEqual(flow.resolve_case("one")["task"]["status"],"En curso")
        self.assertEqual(len(self.db.history(limit=50,session="one")),15)

    def test_limits_and_budgets_are_distinct(self):
        for budget,cap,choice in [(0,300,"review"),(1800,300,"pilot"),(3600,300,"pilot"),(3600,200,"review"),(6000,300,"pilot")]:
            for _ in range(2):
                flow.decide(dict(budget=budget,ceiling=cap,choice=choice),session="first")
        rows=flow.proposals(self.db,"first")
        self.assertEqual([row["outputs"]["after"] for row in rows],[176,165,165,158,152])
        self.assertEqual(len({row["id"] for row in rows}),5)
        self.assertTrue(all(row["task"]["date"] for row in rows))
        self.assertEqual(len(self.db.history(kind="follow")),5)
        with self.assertRaises(ValueError):
            flow.decide({**self.params,"ceiling":200},session="first")

    def test_concurrent_saves(self):
        with ThreadPoolExecutor(max_workers=3) as team:
            ids=list(team.map(lambda _: flow.decide(self.params,session="first")["id"],range(3)))
        self.assertEqual(len(set(ids)),1)
        self.assertEqual(len(self.db.history(kind="follow")),1)

