from pathlib import Path
import subprocess
import sys

base = Path(__file__).resolve().parent
for f in ("B5_preparar_analizar.py", "B6_generar_figuras.py"):
    subprocess.run([sys.executable, "-I", "-B", str(base / f)], cwd=base, check=True)
