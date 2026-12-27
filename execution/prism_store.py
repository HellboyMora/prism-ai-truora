"""PRISM. Una fila por ejecución, con las entradas y las salidas del flujo."""

import json
import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from http.client import HTTPException
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4


DEFAULT_DB = Path(__file__).resolve().parents[1] / ".tmp" / "prism.sqlite3"
FIELDS = ("id", "kind", "inputs", "outputs", "created_at")


class StoreError(RuntimeError):
    """Error apto para mostrar al usuario, sin credenciales ni entradas."""


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def _json(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False)


class Store:
    def __init__(self):
        url = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
        key = os.getenv("SUPABASE_SECRET_KEY", "").strip()
        if bool(url) != bool(key):
            raise StoreError("Configura SUPABASE_URL y SUPABASE_SECRET_KEY juntas.")
        self.mode = "supabase" if url else "sqlite"
        if url:
            try:
                base = urlsplit(url)
            except ValueError:
                raise StoreError("URL de Supabase inválida.") from None
            if (base.scheme != "https" or not base.hostname or base.username is not None
                    or base.path or base.query or base.fragment):
                raise StoreError("SUPABASE_URL debe ser el origen HTTPS del proyecto.")
            self._url = url + "/rest/v1/prism_runs"
            self._headers = {"apikey": key, "Content-Type": "application/json"}
            # Las claves sb_secret_ solo viajan como apikey. Las antiguas son JWT.
            if key.startswith("eyJ") and key.count(".") == 2:
                self._headers["Authorization"] = "Bearer " + key
            self._opener = build_opener(_NoRedirect())
        else:
            self.path = Path(os.getenv("PRISM_DB_PATH") or DEFAULT_DB)
            try:
                self.path.parent.mkdir(parents=True, exist_ok=True)
                with closing(sqlite3.connect(self.path)) as db:
                    db.executescript("""
                        CREATE TABLE IF NOT EXISTS prism_runs (
                            id TEXT PRIMARY KEY, kind TEXT NOT NULL,
                            inputs TEXT NOT NULL, outputs TEXT NOT NULL,
                            created_at TEXT NOT NULL
                        );
                        CREATE INDEX IF NOT EXISTS prism_runs_kind_time
                            ON prism_runs (kind, created_at DESC);
                    """)
            except (OSError, sqlite3.Error):
                raise StoreError("No se pudo preparar la base local.") from None

    def _rest(self, query="", data=None):
        try:
            request = Request(self._url + query, data=data, headers=self._headers)
            with self._opener.open(request, timeout=8) as response:
                if data is None:
                    return json.load(response)
        except (OSError, ValueError, HTTPException) as exc:
            code = getattr(exc, "code", None)
            detail = f"HTTP {code}" if isinstance(code, int) else "conexión o respuesta inválida"
            raise StoreError(f"Supabase no confirmó la operación ({detail}).") from None

    def save(self, kind: str, inputs: dict, outputs: dict, *, created_at=None) -> str:
        if not isinstance(kind, str) or not kind.strip():
            raise ValueError("Falta el tipo de ejecución.")
        if not isinstance(inputs, dict) or not isinstance(outputs, dict):
            raise ValueError("Las entradas y salidas deben ser objetos.")
        uid = str(uuid4())
        now = created_at or datetime.now(timezone.utc).isoformat(timespec="microseconds")
        if self.mode == "supabase":
            row = dict(zip(FIELDS, (uid, kind, inputs, outputs, now)))
            self._rest(data=_json(row).encode("utf-8"))
        else:
            try:
                with closing(sqlite3.connect(self.path)) as db, db:
                    db.execute(
                        "INSERT INTO prism_runs (id, kind, inputs, outputs, created_at) VALUES (?,?,?,?,?)",
                        (uid, kind, _json(inputs), _json(outputs), now),
                    )
            except sqlite3.Error:
                raise StoreError("No se pudo guardar la ejecución local.") from None
        return uid

    def history(self, limit=12, *, session=None, kind='decision', parent=None, offset=0) -> list[dict]:
        if type(limit) is not int or limit < 0:
            raise ValueError("El límite debe ser un entero no negativo.")
        if parent:
            limit=1
        if not limit:
            return []
        if self.mode == "supabase":
            filters = {"select": ",".join(FIELDS), "kind": "eq."+kind,
                       "order": "created_at.desc", "limit": limit}
            if session is not None:
                filters["inputs->>session"] = "eq." + session
            if parent:
                filters["inputs->>parent"]="eq."+parent
            if offset:
                filters["offset"] = offset
            query = urlencode(filters)
            rows = self._rest("?" + query)
            if not isinstance(rows, list) or any(
                not isinstance(row, dict) or row.get("kind") != kind
                or not set(FIELDS).issubset(row) for row in rows
            ):
                raise StoreError("Supabase devolvió un historial inesperado.")
            return rows
        try:
            with closing(sqlite3.connect(self.path)) as db:
                rows = db.execute("""
                    SELECT id, kind, inputs, outputs, created_at FROM prism_runs
                    WHERE kind=? AND (? IS NULL OR json_extract(inputs, '$.parent') = ?) AND (? IS NULL OR json_extract(inputs, '$.session') = ?)
                    ORDER BY created_at DESC, rowid DESC LIMIT ? OFFSET ?
                """, (kind,parent,parent,session,session,limit,offset)).fetchall()
            return [
                dict(id=uid, kind=kind, inputs=json.loads(i), outputs=json.loads(o), created_at=ts)
                for uid, kind, i, o, ts in rows
            ]
        except (sqlite3.Error, ValueError):
            raise StoreError("No se pudo leer el historial local.") from None
