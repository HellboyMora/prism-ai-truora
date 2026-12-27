"""Clasificación temporal de comentarios ficticios, sin persistencia ni modelos externos."""
import csv
import io
import re
from collections import Counter
from .prism_ai import classify_batch

SENSITIVE = re.compile(
    r"@|https?://|www\.|(?:\d[\s()+.-]*){6}|"
    r"\b(?:c[eé]dula|dni|pasaporte|tel[eé]fono|celular|direcci[oó]n|me llamo|mi nombre es)\b", re.I)


def classify_csv(value):
    if not isinstance(value, str) or not value or len(value.encode("utf-8")) > 32768:
        raise ValueError("Usa un archivo CSV de hasta 32 KB.")
    text = value.lstrip("\ufeff")
    separator = ";" if ";" in text.partition("\n")[0] else ","
    reader = csv.reader(io.StringIO(text), delimiter=separator, strict=True)
    comments = []
    try:
        header = next(reader, [])
        if len(header) != 1 or header[0].strip().lower() not in ("comentario", "mensaje"):
            raise ValueError("Usa una sola columna llamada comentario. Descarga el ejemplo para ver el formato.")
        for row in reader:
            if not row:
                continue
            line = reader.line_num
            if len(row) != 1:
                raise ValueError(f"Fila {line}. Usa una sola columna y entrecomilla los mensajes con comas.")
            message = row[0].strip()
            if not 5 <= len(message) <= 600 or not re.search(r"[a-záéíóúñ]", message, re.I):
                raise ValueError(f"Fila {line}. Escribe entre 5 y 600 caracteres con palabras.")
            if SENSITIVE.search(message) or message[0] in "=+-@" or any(ord(c) < 32 for c in message):
                raise ValueError(f"Fila {line}. Quita los posibles datos personales, enlaces o fórmulas.")
            comments.append(message)
            if len(comments) > 100:
                raise ValueError("Admite hasta 100 comentarios por archivo.")
    except csv.Error as exc:
        raise ValueError("Revisa las comillas y separadores del archivo.") from exc
    if not comments:
        raise ValueError("Agrega al menos un comentario debajo del encabezado.")
    predictions = classify_batch(comments)
    rows = [{"text": msg, "category": pred["category"], "evidence": pred["evidence"]}
            for msg, pred in zip(comments, predictions, strict=True)]
    return {"rows": rows, "counts": dict(Counter(row["category"] for row in rows)),
            "model": predictions[0]["model"]}

