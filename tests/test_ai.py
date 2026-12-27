"""Pruebas sin red, incluso si hay credenciales presentes en la máquina."""

from io import BytesIO
import json
import os
import unittest
from unittest.mock import patch

from execution.prism_ai import TRAINING, classify, classify_batch
from execution.prism_engine import dataset


# Ejemplos sintéticos para detectar regresiones, no datos de usuarios reales.
EXAMPLES = {
    "demora": [
        "Arranqué hace treinta minutos y continúo esperando.",
        "¿Por qué tarda tanto la revisión de mi moto?",
        "El proveedor se retrasó otra vez.",
        "Más de una hora en estado pendiente.",
        "Hace rato la plataforma está procesando.",
    ],
    "descarga": [
        "Me salta un error cuando descargo el archivo.",
        "El link del PDF está roto en mi computador.",
        "Sigo intentando bajar el documento y se corta.",
        "En el teléfono no funciona el botón para descargar.",
        "El archivo vino dañado.",
    ],
    "otro": [
        "¿Cómo puedo pagar mi factura?",
        "Olvidé la contraseña de mi usuario.",
        "La consulta terminó sin demoras.",
        "Aparece mal escrito mi segundo nombre.",
        "No hay ningún problema con la descarga.",
    ],
    "incierto": [
        "V-144",
        "¿Y los resultados?",
        "Informe de antecedentes.",
        "zznxxww",
        "La consulta va lenta. Además no puedo descargar el PDF.",
    ],
}


class TestLocal(unittest.TestCase):
    def test_missing_delivery_does_not_identify_stage(self):
        for comment in ("Ya terminé el registro, pero el archivo nunca llegó.", "El PDF no me llegó."):
            self.assertEqual("incierto", classify(comment)["category"])

    def test_categories_and_literal_evidence(self):
        for label, texts in EXAMPLES.items():
            for text in texts:
                with self.subTest(text=text):
                    result = classify(text)
                    self.assertEqual(label, result["category"])
                    self.assertTrue(result["evidence"])
                    self.assertIn(result["evidence"], text)
                    self.assertTrue(0 <= result["confidence"] <= 1)

    def test_demo_classification(self):
        rows = dataset()["messages"]
        self.assertEqual(23, len(rows))
        for row in rows:
            with self.subTest(message=row["id"]):
                label = "demora" if row["checkId"] in {"V-018", "V-042", "V-107"} else "descarga"
                self.assertEqual(label, classify(row["text"])["category"])

    def test_held_apart(self):
        training = {t.casefold() for samples in TRAINING.values() for t in samples}
        examples = {t.casefold() for samples in EXAMPLES.values() for t in samples}
        demo = {row["text"].casefold() for row in dataset()["messages"]}
        self.assertFalse(training & (examples | demo))
        self.assertFalse(examples & demo)

    def test_negation_and_contrast(self):
        text = "No hubo demora, pero no consigo descargar el archivo."
        self.assertEqual("descarga", classify(text)["category"])
        self.assertNotIn("No hubo demora", classify(text)["evidence"])
        self.assertEqual("demora", classify("La descarga funciona bien pero la consulta tarda")["category"])
        self.assertEqual("otro", classify("No se demoró")["category"])
        self.assertEqual("incierto", classify("")["category"])


def _response(rows):
    record = {"finishReason": "STOP", "content": {"parts": [{"text": json.dumps(rows)}]}}
    return BytesIO(json.dumps({"candidates": [record]}).encode())


@patch.dict(os.environ, {"GEMINI_API_KEY": "mock", "PRISM_GEMINI_MODEL": "gemini-test"})
@patch("urllib.request.urlopen")
class TestOptionalModel(unittest.TestCase):
    def test_missing_config_is_local(self, post):
        for key in ("GEMINI_API_KEY", "PRISM_GEMINI_MODEL"):
            with patch.dict(os.environ, {key: ""}):
                self.assertIn("local", classify_batch(["da error"], compare_gemini=True)[0]["model"])
        self.assertIn("local", classify_batch(["Nunca llegó el informe"])[0]["model"])
        self.assertEqual([], classify_batch([], compare_gemini=True))
        post.assert_not_called()

    def test_preserves_input_order(self, post):
        post.return_value = _response([
            {"category": "demora", "evidence": "tarda", "index": 1, "confidence": .93, "clarification": "ninguna"},
            {"category": "otro", "evidence": "gracias", "index": 0, "confidence": .90, "clarification": "ninguna"},
        ])
        rows = classify_batch(["gracias", "tarda mucho"], compare_gemini=True)
        self.assertEqual(["otro", "demora"], [r["category"] for r in rows])
        self.assertEqual("gemini-test", rows[0]["model"])
        post.assert_called_once()

    def test_invalid_responses_fall_back(self, post):
        base = {"category": "descarga", "index": 0, "confidence": .7, "evidence": "PDF", "clarification": "ninguna"}
        for overrides in ({"evidence": "inventada"}, {"confidence": 4}, {"category": "culpable"},
                          {"index": -1}, {"index": True}, {"confidence": False},
                          {"category": "incierto"}, {"clarification": "no reconocida"}):
            with self.subTest(overrides=overrides):
                post.return_value = _response([{**base, **overrides}])
                row = classify_batch(["El PDF no abre"], compare_gemini=True)[0]
                self.assertIn("respaldo", row["model"])
                self.assertEqual("descarga", row["category"])

    def test_timeout_no_retry(self, post):
        post.side_effect = TimeoutError()
        self.assertIn("respaldo", classify_batch(["sigo esperando"], compare_gemini=True)[0]["model"])
        post.assert_called_once()
