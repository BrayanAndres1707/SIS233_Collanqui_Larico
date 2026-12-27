"""SHA-256 de todos los archivos entregables; no se incluye a sí mismo el listado."""
import sys, hashlib
from pathlib import Path

def listado(folder):
    base = Path(folder).resolve(strict=True)
    target = base / 'MANIFEST_SHA256.txt'
    lines = []
    for p in sorted(base.rglob('*')):
        rel = p.relative_to(base)
        if any(x in ('.git', '.venv', '__pycache__', '.cache') for x in rel.parts):
            continue
        if p.is_symlink():
            raise ValueError('Enlace no permitido: ' + str(p))
        if not p.is_file() or p == target:
            continue
        with p.open('rb') as f:
            d = hashlib.file_digest(f, 'sha256').hexdigest()
        lines.append(d + '  ' + rel.as_posix() + '\n')
    if not lines:
        raise ValueError('Carpeta vacía')
    return target, ''.join(lines).encode('utf-8')

if __name__ == '__main__':
    target, content = listado(sys.argv[1])
    mode = sys.argv[2:]
    if mode == ['--check']:
        if target.read_bytes() != content:
            raise SystemExit('Diferencia de archivos o hashes')
    elif not mode:
        target.write_bytes(content)
    else:
        raise SystemExit('Uso: python -I manifest.py evidencias [--check]')
    print('SHA-256 OK:', content.count(b'\n'), 'archivos; manifiesto:', hashlib.sha256(content).hexdigest())
