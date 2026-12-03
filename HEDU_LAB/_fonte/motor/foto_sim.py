# Tira fotos das telas de um simulador PhET (só para conferência dos roteiros; as fotos não entram na entrega).
# Uso: python -X utf8 foto_sim.py <slug> [numero_de_telas]
import sys, os
from playwright.sync_api import sync_playwright

slug = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 4
aqui = os.path.dirname(os.path.abspath(__file__))
dest = os.path.join(aqui, "..", "sims_fotos")
os.makedirs(dest, exist_ok=True)
arq = os.path.abspath(os.path.join(aqui, "..", "sims_html", slug + ".html"))
with sync_playwright() as p:
    b = None
    for canal in ("msedge", "chrome"):
        try:
            b = p.chromium.launch(channel=canal, headless=True)
            break
        except Exception:
            pass
    pg = b.new_page(viewport={"width": 1024, "height": 640})
    for i in range(1, n + 1):
        pg.goto("file:///" + arq.replace("\\", "/") + f"?screens={i}", wait_until="load")
        pg.wait_for_timeout(4500)
        try:
            pg.screenshot(path=os.path.join(dest, f"{slug}_{i}.jpg"), type="jpeg", quality=70)
            print("ok", slug, i)
        except Exception as e:
            print("falhou", slug, i, e)
    b.close()
