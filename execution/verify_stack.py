"""Prueba local del recorrido de PRISM. Solo usa datos sintéticos. No llama a Gemini."""
import json
from http.cookiejar import CookieJar
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, ProxyHandler, Request, build_opener
import argparse


def verify(url, require_n8n=False, require_supabase=False, password=None):
    def client():
        opener=build_opener(ProxyHandler({}), HTTPCookieProcessor(CookieJar()))
        if password:
            from base64 import b64encode
            assert url.startswith("https://")
            opener.addheaders=[("Authorization","Basic "+b64encode(("prism:"+password).encode()).decode())]
        return opener
    a, b = client(), client()

    def call(path, data=None, opener=a):
        request = Request(url + "/api/" + path, headers={"Content-Type": "application/json"},
                          data=json.dumps(data).encode() if data else None)
        try:
            with opener.open(request, timeout=35) as r:
                return json.load(r)
        except HTTPError as exc:
            raise RuntimeError(f"HTTP {exc.code} en {path}") from None

    config = call("sample")
    print(f"Base: {config['store']}. Orquestación configurada: {config['flow']}. Gemini configurado: {config['external']}.")
    if require_supabase:
        assert config["store"] == "supabase"
    assert len(config["checks"]) == 200 and len(config["messages"]) == 23
    guided = call("analyze", {"guided": True})
    assert len(guided["late"]) == 48 and len(guided["silent"]) == 45
    print("Guiado: 48 demoras y 45 sin reclamo.")
    lab = call("analyze", {"text":"Mi verificación lleva muchos minutos en proceso.", "checkId":"V-003"})
    print("Laboratorio:", lab["category"], lab["status"])
    assert lab["check"]["id"] == "V-003" and lab["status"] == "match"
    if require_n8n:
        assert config["flow"] == "n8n" and all("Python" not in row.get("flow", "") for row in (guided, lab))
    scenario = call("simulate", {"budget":3600})
    assert scenario["recovered"] == 13 and scenario["after"] == 165
    uid = call("decision", {"budget":3600, "choice":"review"})["id"]
    assert call("history")[0]["id"] == uid
    assert call("history", opener=b) == []
    print("Decisión guardada y aislada entre dos sesiones. 13 recuperaciones. OK.")


if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=8743)
    p.add_argument("--n8n", action="store_true")
    p.add_argument("--supabase", action="store_true")
    args=p.parse_args()
    verify(f"http://127.0.0.1:{args.port}", args.n8n, args.supabase)
