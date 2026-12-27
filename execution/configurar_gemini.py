"""Activa la segunda opinión del laboratorio sin escribir la clave en el chat."""
from getpass import getpass
from pathlib import Path
import re


def main():
    path = Path(__file__).resolve().parents[1] / ".env"
    lines = path.read_text("utf-8-sig").splitlines() if path.exists() else []
    if any(line.startswith("GEMINI_API_KEY=") and line.split("=",1)[1].strip() for line in lines):
        raise SystemExit("Ya hay una clave configurada. No se ha modificado.")
    print("Crea una clave en https://aistudio.google.com/apikey vinculada a un proyecto del nivel gratuito.")
    print("Este asistente no comprueba la facturación. Cancela con Enter si no confirmaste el nivel gratuito.")
    key = getpass("Clave de Gemini (oculta, solo se guardará en .env): ").strip()
    if not re.fullmatch(r"[A-Za-z0-9._-]{20,256}",key):
        raise SystemExit("Cancelado. No se ha escrito ninguna clave.")
    lines = [v for v in lines if not v.startswith(("GEMINI_API_KEY=", "PRISM_GEMINI_MODEL="))]
    lines += ["GEMINI_API_KEY="+key, "PRISM_GEMINI_MODEL=gemini-3.1-flash-lite", ""]
    path.write_text("\n".join(lines), "utf-8")
    print("Listo. Reinicia PRISM y elige Segunda opinión en el Laboratorio. Aún no se ha hecho ninguna consulta.")


if __name__ == "__main__":
    main()

