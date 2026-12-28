import csv
import datetime as dt
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

F = Path(__file__).resolve().parent
E = F.parent
CHECKS = [
    ("Chien_2025", "https://pmc.ncbi.nlm.nih.gov/articles/PMC12431472/", "Chien et al. (2025)", "10.3390/s25175308"),
    ("Gajewski_2026", "https://doi.org/10.26636/jtit.2026.2.2545", "Gajewski y Sałabun (2026)", "10.26636/jtit.2026.2.2545"),
    ("Gentile_2024", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11086354/", "Gentile et al. (2024)", "10.3390/s24092781"),
    ("revista", "https://www.jtit.pl/jtit/about/submissions", "JTIT instructions for authors", ""),
    ("revista_about", "https://www.jtit.pl/jtit/about", "JTIT about / indexing / open access", ""),
]

sys.stdout.reconfigure(encoding="utf8")
from playwright.sync_api import sync_playwright


def capture():
    rows = []
    with sync_playwright() as play:
        cached = Path(r"C:\Users\hola\AppData\Local\ms-playwright\chromium_headless_shell-1237\chrome-headless-shell-win64\chrome-headless-shell.exe")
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
                (F / (key + ".txt")).write_text(body, encoding="utf8")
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
                if key.startswith("Chien") or key.startswith("Gajewski") or key.startswith("Wilkinson"):
                    page.locator("h1").last.evaluate('(e)=>e.scrollIntoView({block:"start"})')
                    page.mouse.wheel(0, -104)
                    page.wait_for_timeout(500)
                page.screenshot(path=str(F / (key + ".png")))
                (F / (key + ".json")).write_text(json.dumps(item, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
                rows.append(item)
                print(key, r.status, page.url, title[:90])
            except Exception as exc:
                print("ERR", key, str(exc)[:180])
            finally:
                page.close()
        browser.close()
    with (F / "verificacion.csv").open("w", encoding="utf8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["id", "cite", "doi", "fecha_host", "url", "final", "titulo", "http", "navegador", "captura"])
        w.writeheader()
        for row in rows:
            w.writerow({k: row[k] for k in w.fieldnames})


def combine():
    keys = ["Chien_2025", "Gajewski_2026", "Gentile_2024"]
    dst = Image.new("RGB", (1450, 908 * len(keys)), "#f2f6f9")
    d = ImageDraw.Draw(dst)
    for j, key in enumerate(keys):
        a = json.loads((F / (key + ".json")).read_text(encoding="utf8"))
        y = j * 908
        d.rectangle((0, y, 1450, y + 71), fill="#12334b")
        d.text((21, y + 7), f"{j + 1}   {a['cite']}   |   {a['url']}   |   HTTP {a['http']}   |   {a['fecha_host']}", font=ImageFont.truetype("arialbd.ttf", 20), fill="white")
        d.text((21, y + 39), "Destino: " + a["final"] + "   |   " + a["titulo"][:110], font=ImageFont.truetype("arial.ttf", 18), fill="#a5e2dc")
        dst.paste(Image.open(F / (key + ".png")), (20, y + 80))
    dst.save(E / "B1_verificacion.png")


if __name__ == "__main__":
    if sys.argv[1:] == ["unir"]:
        combine()
    else:
        capture()
