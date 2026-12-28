import csv
import datetime as dt
import json
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

F = Path(__file__).resolve().parent
E = F.parent
CHECKS = [
    ("Chien_2025", "https://pmc.ncbi.nlm.nih.gov/articles/PMC12431472/", "Chien et al. (2025)", "10.3390/s25175308"),
    ("Gajewski_2026", "https://doi.org/10.26636/jtit.2026.2.2545", "Gajewski y Sałabun (2026)", "10.26636/jtit.2026.2.2545"),
    ("Gentile_2024", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11086354/", "Gentile et al. (2024)", "10.3390/s24092781"),
    ("Has_2024", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11174974/", "Has et al. (2024)", "10.3390/s24113517"),
    ("revista", "https://www.jtit.pl/jtit/about/submissions", "JTIT instructions for authors", ""),
    ("revista_about", "https://www.jtit.pl/jtit/about", "JTIT about / indexing / open access", ""),
]

sys.stdout.reconfigure(encoding="utf8")
from playwright.sync_api import sync_playwright


def capture(folder):
    rows = []
    with sync_playwright() as play:
        cached = Path(os.getenv('LOCALAPPDATA', '.')) / 'ms-playwright/chromium_headless_shell-1237/chrome-headless-shell-win64/chrome-headless-shell.exe'
        browser = play.chromium.launch(headless=True, executable_path=str(cached) if cached.exists() else None)
        ctx = browser.new_context(viewport={"width": 1410, "height": 810}, locale="en-US")
        for key, url, cite, doi in CHECKS:
            page = ctx.new_page()
            try:
                r = page.goto(url, wait_until="domcontentloaded", timeout=45000)
                page.wait_for_timeout(1800)
                for sel in ["Accept necessary cookies", "Reject all", "Necessary only", "Only necessary", "Decline", "Reject All", "I understand"]:
                    b = page.get_by_role("button", name=sel, exact=True).first
                    if b.is_visible():
                        b.click(timeout=1500)
                        break
                page.wait_for_timeout(400)
                title = page.title().strip()
                body = page.locator("body").inner_text()
                if not r or r.status not in (200, 203) or (doi and doi.lower() not in body.lower()):
                    print('Revisar', key, r.status if r else None, title[:110])
                    continue
                text = '\n'.join(line.rstrip() for line in body.splitlines()) + '\n'
                (folder / (key + ".txt")).write_text(text, encoding="utf8")
                chain = []
                req = r.request
                while req is not None:
                    chain.insert(0, req.url)
                    req = req.redirected_from
                item = {
                    "id": key,
                    "cite": cite,
                    "doi": doi,
                    "fecha_host": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
                    "url": url,
                    "final": page.url,
                    "ruta": chain,
                    "titulo": title,
                    "http": r.status,
                    "navegador": "Chromium " + browser.version,
                    "captura": "fuentes/" + key + ".png",
                }
                if doi and page.locator('h1').count():
                    page.locator("h1").last.evaluate('(e)=>e.scrollIntoView({block:"start"})')
                    page.mouse.wheel(0, -104)
                    page.wait_for_timeout(500)
                page.screenshot(path=str(folder / (key + ".png")))
                (folder / (key + ".json")).write_text(json.dumps(item, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
                rows.append(item)
                print(key, r.status, page.url, title[:90])
            except Exception as exc:
                print("ERR", key, str(exc)[:180])
            finally:
                page.close()
        browser.close()
    if len(rows) != len(CHECKS) or sum(r['http']==200 and bool(r['doi']) for r in rows) < 3:
        raise SystemExit('Lote incompleto: se conservan las capturas anteriores')
    with (folder / "verificacion.csv").open("w", encoding="utf8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["id", "cite", "doi", "fecha_host", "url", "final", "titulo", "http", "navegador", "captura"])
        w.writeheader()
        for row in rows:
            w.writerow({k: row[k] for k in w.fieldnames})


def update_matrix(folder):
    """Sincroniza metadatos; el respaldo documental exige revisar los PDF."""
    name = 'B1_matriz_antecedentes.csv'
    with (E / name).open(encoding='utf8', newline='') as src:
        records = list(csv.DictReader(src))
    with (folder / 'verificacion.csv').open(encoding='utf8', newline='') as fh:
        checks = {r['doi']: r for r in csv.DictReader(fh) if r['doi']}
    for item in records:
        result = checks.pop(item['doi_url'].removeprefix('https://doi.org/'), None)
        if result:
            item.update(autor_anio=result['cite'], fecha_verificacion_host=result['fecha_host'],
                        url_verificada=result['final'], respuesta=result['http'], captura=result['captura'])
            item['respaldo'] = 'Título y DOI identificados; cotejo con PDF local, pp. ' + item['paginas_pdf']
            if result['http'] == '203':
                item['respaldo'] += '; respuesta no autoritativa, control adicional'
    if checks:
        raise ValueError('DOI sin correspondencia en B1')
    with (folder.parent / name).open('w', encoding='utf8', newline='') as out:
        writer = csv.DictWriter(out, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)


def combine(folder):
    with (folder / 'verificacion.csv').open(encoding='utf8', newline='') as fh:
        keys = [r['id'] for r in csv.DictReader(fh) if r['doi'] and r['http']=='200'][:3]
    if len(keys) != 3:
        raise SystemExit('Se necesitan tres referencias HTTP 200')
    dst = Image.new("RGB", (1450, 908 * len(keys)), "#f2f6f9")
    d = ImageDraw.Draw(dst)
    for j, key in enumerate(keys):
        a = json.loads((folder / (key + ".json")).read_text(encoding="utf8"))
        y = j * 908
        d.rectangle((0, y, 1450, y + 71), fill="#12334b")
        d.text((21, y + 7), f"{j + 1}   {a['cite']}   |   {a['url']}   |   HTTP {a['http']}   |   {a['fecha_host']}", font=ImageFont.truetype("arialbd.ttf", 20), fill="white")
        d.text((21, y + 39), "Destino: " + a["final"] + "   |   " + a["titulo"][:110], font=ImageFont.truetype("arial.ttf", 18), fill="#a5e2dc")
        with Image.open(folder / (key + ".png")) as shot:
            dst.paste(shot, (20, y + 80))
    dst.save(folder.parent / "B1_verificacion.png")


if __name__ == "__main__":
    if sys.argv[1:] == ["unir"]:
        combine(F)
    elif sys.argv[1:] == ['matriz']:
        update_matrix(F)
    else:
        with tempfile.TemporaryDirectory(dir=E) as tmp:
            target = Path(tmp) / 'fuentes'
            target.mkdir()
            capture(target)
            combine(target)
            update_matrix(target)
            for item in target.iterdir():
                item.replace(F / item.name)
            (target.parent / 'B1_verificacion.png').replace(E / 'B1_verificacion.png')
            (target.parent / 'B1_matriz_antecedentes.csv').replace(E / 'B1_matriz_antecedentes.csv')
