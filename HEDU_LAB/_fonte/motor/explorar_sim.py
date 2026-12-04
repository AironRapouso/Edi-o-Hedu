# Abre uma tela de um simulador PhET (cópia local em sims_html), faz cliques/arrastes e tira uma foto.
# Serve só para conferir se um controle existe e o que acontece ao usá-lo (as fotos não entram na entrega).
# Uso: python -X utf8 motor/explorar_sim.py <slug> <tela> <saida.jpg> [ações...]
#   ações: c:X,Y (clique)   d:X1,Y1,X2,Y2 (arraste)   e:MS (esperar)   t:TECLA (tecla)   f:arquivo.jpg (foto intermediária)
#   A janela tem 1024x640, as mesmas coordenadas das fotos em sims_fotos.
import sys, os
from playwright.sync_api import sync_playwright

slug, tela, saida = sys.argv[1], sys.argv[2], sys.argv[3]
acoes = sys.argv[4:]
aqui = os.path.dirname(os.path.abspath(__file__))
arq = os.path.abspath(os.path.join(aqui, "..", "sims_html", slug + ".html"))
with sync_playwright() as p:
    b = None
    tentativas = [dict(channel="msedge"), dict(channel="chrome")]
    for exe in ("/opt/pw-browsers/chromium", os.environ.get("CHROMIUM", "")):
        if exe and os.path.exists(exe):
            tentativas.insert(0, dict(executable_path=exe, args=["--no-sandbox", "--use-gl=swiftshader", "--enable-unsafe-swiftshader"]))
    for t in tentativas + [dict()]:
        try:
            b = p.chromium.launch(headless=True, **t)
            break
        except Exception:
            pass
    pg = b.new_page(viewport={"width": 1024, "height": 640})
    pg.goto("file:///" + arq.replace("\\", "/").lstrip("/") + f"?screens={tela}", wait_until="load")
    pg.wait_for_timeout(4500)
    for a in acoes:
        tipo, _, val = a.partition(":")
        if tipo == "c":
            x, y = map(float, val.split(","))
            pg.mouse.click(x, y)
            pg.wait_for_timeout(500)
        elif tipo == "d":
            x1, y1, x2, y2 = map(float, val.split(","))
            pg.mouse.move(x1, y1); pg.mouse.down()
            pg.mouse.move((x1 + x2) / 2, (y1 + y2) / 2, steps=8); pg.mouse.move(x2, y2, steps=8)
            pg.mouse.up(); pg.wait_for_timeout(500)
        elif tipo == "e":
            pg.wait_for_timeout(int(val))
        elif tipo == "t":
            pg.keyboard.press(val); pg.wait_for_timeout(300)
        elif tipo == "f":
            pg.screenshot(path=val, type="jpeg", quality=70)
    pg.screenshot(path=saida, type="jpeg", quality=70)
    print("ok", saida)
    b.close()
