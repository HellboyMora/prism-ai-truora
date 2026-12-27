"""Prepara solo la instancia local de PRISM. No abre ni modifica n8n Cloud."""
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / ".prism-local"
CLI = ROOT / ".tmp/n8n-app/node_modules/n8n/bin/n8n"
WF = "PrismFeedback001"
CRED = "PrismTokenLocal1"
URL = "http://127.0.0.1:5679/webhook/prism"


def main():
    preferred = Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe"
    node = str(preferred) if preferred.exists() else shutil.which("node")
    if not node or not CLI.exists():
        raise SystemExit("Falta instalar Node y n8n local en .tmp/n8n-app.")
    STATE.mkdir(exist_ok=True)
    config = ROOT / ".env"
    lines = config.read_text("utf-8-sig").splitlines() if config.exists() else []
    env = {s.split("=", 1)[0]: s.split("=", 1)[1] for s in lines if "=" in s}
    if env.get("PRISM_N8N_URL") not in (None, "", URL):
        raise SystemExit("Ya hay otro proveedor de orquestación configurado.")
    if (STATE / "workflow-ready").exists():
        raise SystemExit("Flujo ya importado. Inicia n8n con iniciar-n8n.ps1.")
    token = env.get("PRISM_N8N_TOKEN") or secrets.token_urlsafe(36)
    local = {k:v for k,v in os.environ.items() if not k.upper().startswith(("N8N_", "DB_", "SUPABASE_", "PRISM_", "GEMINI_"))}
    local.update(N8N_USER_FOLDER=str(STATE), N8N_DIAGNOSTICS_ENABLED="false",
                 N8N_VERSION_NOTIFICATIONS_ENABLED="false", N8N_LISTEN_ADDRESS="127.0.0.1",
                 N8N_HOST="127.0.0.1", N8N_PORT="5679", N8N_RUNNERS_BROKER_PORT="5680",
                 N8N_COMMUNITY_PACKAGES_ENABLED="false", NODE_PATH="")
    def cli(*args):
        subprocess.run([node, str(CLI), *args], cwd=STATE, env=local, check=True)

    wf = json.loads((ROOT / "orchestration/prism.json").read_text("utf-8"))
    wf["id"] = WF
    for item in wf["nodes"]:
        if item["type"] in ("n8n-nodes-base.webhook","n8n-nodes-base.httpRequest"):
            item["credentials"]={"httpHeaderAuth":{"id":CRED,"name":"PRISM local"}}
        if item["type"]=="n8n-nodes-base.httpRequest":
            item["parameters"]["url"]="http://127.0.0.1:8743/api/internal/analyze"
    credential = {"id":CRED, "name":"PRISM local", "type":"httpHeaderAuth",
                  "data":{"name":"X-Prism-Token","value":token}}
    with tempfile.TemporaryDirectory(dir=STATE) as tmp:
        auth = Path(tmp) / "credential.json"
        workflow = Path(tmp) / "workflow.json"
        auth.write_text(json.dumps([credential]), "utf-8")
        workflow.write_text(json.dumps([wf]), "utf-8")
        cli("import:credentials", "--input="+str(auth))
        cli("import:workflow", "--input="+str(workflow))
        cli("publish:workflow", "--id="+WF)
    # La importación puede tardar varios minutos mientras se configuran otros servicios.
    lines = config.read_text("utf-8-sig").splitlines() if config.exists() else []
    cleaned=[s for s in lines if not s.startswith(("PRISM_N8N_TOKEN=","PRISM_N8N_URL="))]
    config.write_text("\n".join(cleaned + ["PRISM_N8N_URL="+URL,"PRISM_N8N_TOKEN="+token,""]), "utf-8")
    (STATE / "workflow-ready").write_text(WF,"utf-8")
    print("Flujo local de PRISM preparado.")


if __name__ == "__main__":
    main()

