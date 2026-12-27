"""Empaqueta código y versión compilada. Nunca recorre .env, datos ni cachés."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
FIXED = (
    "Dockerfile", ".dockerignore", "orchestration/Dockerfile", "orchestration/bootstrap.cjs",
    "entrega/PRISM-Notas.pdf", "entrega/PRISM-Manual.pdf", "execution/brief.py",
    "entrega/00-Empezar.html", "tests/capturas.cjs", "public/prism-ejemplo.csv", "dist/prism-ejemplo.csv",
    "README.md", "Abrir PRISM.cmd", "iniciar.ps1", "server.py",
    "tsconfig.json", "vite.config.js", "package.json", "package-lock.json",
    "index.html", ".env.example", ".gitignore", "docs/arquitectura.md",
    "supabase/schema.sql", "orchestration/prism.json", "orchestration/README.md",
    "execution/package_demo.py", "tests/ui.cjs", "execution/configurar_gemini.py",
    "execution/setup_n8n.py", "execution/verify_stack.py", "Configurar Gemini.cmd",
    "iniciar-n8n.ps1", "iniciar-demo.ps1", "Iniciar demo completa.cmd",
)


def package():
    paths = [ROOT / name for name in FIXED]
    shots = "inicio hallazgo agrupacion mapa solucion presupuesto plan tarea mensaje csv".split()
    paths.extend(ROOT / "docs" / (name+".jpg") for name in shots)
    for glob in ("execution/prism_*.py", "tests/test_*.py", "src/*.tsx", "src/*.ts",
                 "src/*.css", "public/*.svg", "public/*.txt", "dist/*.html",
                 "dist/*.txt", "dist/*.svg", "dist/assets/*.js",
                 "dist/assets/*.woff2", "dist/assets/*.css"):
        paths.extend(sorted(ROOT.glob(glob)))
    if (ROOT / "dist/prism-ejemplo.csv").read_bytes() != (ROOT / "public/prism-ejemplo.csv").read_bytes():
        raise SystemExit("Vuelve a compilar para incluir el CSV vigente.")
    if not (ROOT / "dist/index.html").is_file():
        raise SystemExit("Compila con npm run build antes de empaquetar.")
    dest = ROOT / "entrega/PRISM-AI.zip"
    dest.parent.mkdir(exist_ok=True)
    with ZipFile(dest, "w", ZIP_DEFLATED) as archive:
        start = (ROOT/"entrega/00-Empezar.html").read_text("utf8")
        archive.writestr("PRISM-AI/00-Empezar.html", start.replace('href="PRISM-', 'href="entrega/PRISM-'))
        for path in paths:
            if path.is_symlink() or not path.resolve().is_relative_to(ROOT):
                raise ValueError("Enlace no admitido en la entrega.")
            archive.write(path, "PRISM-AI/" + path.relative_to(ROOT).as_posix())
    with ZipFile(dest) as archive:
        if archive.testzip() or any(Path(n).name == ".env" for n in archive.namelist()):
            raise ValueError("Revisa la distribución.")
        print(dest, len(archive.namelist()), "archivos")


if __name__ == "__main__":
    package()

