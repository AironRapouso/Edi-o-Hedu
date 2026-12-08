# Grava o vídeo de demonstração de uma aula: o simulador PhET sendo operado de verdade (cursor, cliques, arrastes),
# com a narração do professor. A gravação é feita quadro a quadro com relógio controlado, por isso o vídeo sai
# fluido (30 quadros por segundo) mesmo em computador lento.
#
# Uso (a partir da pasta _fonte):
#   python -X utf8 motor/gravar_demo.py fis-02                      grava HEDU_LAB/videos/fis-02.mp4 (voz edge)
#   python -X utf8 motor/gravar_demo.py --motor gemini              regrava todas com a voz do Google
#   python -X utf8 motor/gravar_demo.py --ensaio PASTA fis-02       ensaio rápido, sem voz: salva uma foto no fim de cada
#                                                                   cena (PASTA/fis-02_cNN.jpg) para conferir as ações
#
# Roteiro: conteudo/<lab>/<NN>.demo.json
#   {"tela": 1, "cenas": [{"fala": "texto narrado", "acoes": [ ... ]}, ...]}
#   Coordenadas na janela de 1280x720. Ações (executadas em ordem, a partir do início da fala da cena):
#     {"a": "mover", "x": 640, "y": 360}                        leva o cursor (0,6 s)
#     {"a": "clicar", "x": 640, "y": 360}                       leva o cursor e clica
#     {"a": "arrastar", "de": [x, y], "para": [x, y], "s": 1.2, "via": [[x, y], ...]}   segura, arrasta e solta
#     {"a": "apontar", "x": 640, "y": 360, "s": 1.5}            leva o cursor e destaca o ponto com um anel
#     {"a": "esperar", "s": 2}                                  deixa o simulador rodar
#     {"a": "tecla", "tecla": "ArrowRight", "vezes": 3}         tecla (para controles com foco)
#   Qualquer ação aceita "em": segundos desde o início da cena (espera até lá antes de começar).
#   A cena dura o maior entre a fala e as ações, mais uma pequena pausa.
# Precisa de: playwright (python), ffmpeg, e a cópia do simulador em sims_html/<slug>.html (baixe de
#   https://phet.colorado.edu/sims/html/<slug>/latest/<slug>_pt_BR.html). Os vídeos mostram o simulador PhET
#   (CC BY-NC 4.0): a atribuição aparece no fim de cada vídeo.
import argparse, json, math, os, re, subprocess, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comum, narrar_aulas

L, A, FPS = 1280, 720, 30
VIDEOS = os.path.join(comum.RAIZ, "videos")
CACHE = os.path.join(comum.FONTE, "demo_audio")
ATRIB = "Simulation by PhET Interactive Simulations, University of Colorado Boulder, licensed under CC BY-NC 4.0 (https://phet.colorado.edu)"

RELOGIO = r"""
(() => {
  const dn = Date.now.bind(Date), rAF = window.requestAnimationFrame.bind(window), pn = performance.now.bind(performance);
  let agora = 0, perf = 0, fila = [], id = 0, ligado = false;
  window.__vt = {
    ligar() { ligado = true; perf = pn(); agora = dn(); },
    passo(ms) { perf += ms; agora += ms; const f = fila; fila = []; for (const c of f) { try { c.fn(perf); } catch (e) { console.error(e); } } }
  };
  window.requestAnimationFrame = fn => { if (!ligado) return rAF(fn); fila.push({ id: ++id, fn }); return id; };
  window.cancelAnimationFrame = i => { fila = fila.filter(c => c.id !== i); };
  performance.now = () => ligado ? perf : pn();
  Date.now = () => ligado ? Math.round(agora) : dn();
})();
"""

CAMADA = r"""
(dados) => {
  const c = document.createElement('div');
  c.style.cssText = 'position:fixed;inset:0;z-index:2147483647;pointer-events:none;font-family:Poppins,Segoe UI,Arial,sans-serif';
  c.innerHTML = `
    <div id="hd-anel" style="position:absolute;width:0;height:0;border:4px solid #FBBC05;border-radius:50%;opacity:0;transform:translate(-50%,-50%)"></div>
    <div id="hd-onda" style="position:absolute;width:0;height:0;border:3px solid #111;border-radius:50%;opacity:0;transform:translate(-50%,-50%);box-shadow:0 0 0 2px #fff"></div>
    <svg id="hd-cursor" width="30" height="38" viewBox="0 0 30 38" style="position:absolute;left:640px;top:360px;filter:drop-shadow(0 2px 3px rgba(0,0,0,.55))">
      <path d="M2 2 L2 29 L9.5 22.5 L14.5 34.5 L19.5 32.3 L14.6 20.6 L24.5 20.6 Z" fill="#fff" stroke="#111" stroke-width="2.2" stroke-linejoin="round"/></svg>
    <div id="hd-cartao" style="position:absolute;inset:0;background:#09090b;color:#fff;display:flex;flex-direction:column;justify-content:center;padding:0 110px;opacity:1">
      <div style="position:absolute;top:0;left:0;right:0;height:8px;background:linear-gradient(90deg,#4285F4 0 25%,#EA4335 25% 50%,#FBBC05 50% 75%,#34A853 75% 100%)"></div>
      <div id="hd-c1" style="font-size:26px;letter-spacing:.14em;font-weight:700"></div>
      <div id="hd-c2" style="font-size:24px;color:#d0d0d8;margin-top:18px"></div>
      <div id="hd-c3" style="font-size:58px;font-weight:700;line-height:1.15;margin-top:10px"></div>
      <div id="hd-c4" style="font-size:24px;color:#d0d0d8;margin-top:26px;border-left:4px solid #fff;padding-left:18px"></div>
      <div id="hd-c5" style="position:absolute;bottom:34px;left:110px;right:110px;font-size:16px;color:#d0d0d8"></div>
    </div>`;
  document.body.appendChild(c);
  const q = i => document.getElementById(i);
  const cur = q('hd-cursor'), onda = q('hd-onda'), anel = q('hd-anel'), cartao = q('hd-cartao');
  let ondaT = -1, anelFim = -1, anelIni = 0, alvoOp = 1, op = 1;
  for (const ev of ['mousemove', 'pointermove']) window.addEventListener(ev, e => { cur.style.left = (e.clientX - 2) + 'px'; cur.style.top = (e.clientY - 2) + 'px'; }, true);
  for (const ev of ['mousedown', 'pointerdown']) window.addEventListener(ev, e => { ondaT = performance.now(); onda.style.left = e.clientX + 'px'; onda.style.top = e.clientY + 'px'; }, true);
  window.__hd = {
    cartao(l1, l2, l3, l4, l5) { q('hd-c1').textContent = l1; q('hd-c2').textContent = l2; q('hd-c3').textContent = l3; q('hd-c4').textContent = l4; q('hd-c5').textContent = l5; },
    mostrar(sim, jah) { alvoOp = sim ? 1 : 0; if (jah) { op = alvoOp; cartao.style.opacity = op; } },
    anel(x, y, s) { anel.style.left = x + 'px'; anel.style.top = y + 'px'; anelIni = performance.now(); anelFim = anelIni + s * 1000; },
    cursor(sim) { cur.style.display = sim ? '' : 'none'; }
  };
  function laco() {
    const t = performance.now();
    if (ondaT >= 0) { const p = (t - ondaT) / 450; if (p >= 1) { onda.style.opacity = 0; ondaT = -1; } else { const d = 14 + 46 * p; onda.style.width = d + 'px'; onda.style.height = d + 'px'; onda.style.opacity = 1 - p; } }
    if (anelFim >= 0) { if (t >= anelFim) { anel.style.opacity = 0; anelFim = -1; } else { const p = (t - anelIni) / 1000, d = 70 + 10 * Math.sin(p * 6.283 * 1.2); anel.style.width = d + 'px'; anel.style.height = d + 'px'; anel.style.opacity = Math.min(1, (anelFim - t) / 250, (t - anelIni) / 150); } }
    if (op !== alvoOp) { op += Math.sign(alvoOp - op) * Math.min(Math.abs(alvoOp - op), 1 / 14); cartao.style.opacity = op; }
    requestAnimationFrame(laco);
  }
  requestAnimationFrame(laco);
}
"""


def achar_navegador(p):
    tent = []
    for exe in ("/opt/pw-browsers/chromium", os.environ.get("CHROMIUM", "")):
        if exe and os.path.exists(exe):
            tent.append(dict(executable_path=exe, args=["--no-sandbox", "--use-gl=swiftshader", "--enable-unsafe-swiftshader"]))
    tent += [dict(channel="msedge"), dict(channel="chrome"), dict()]
    for t in tent:
        try:
            return p.chromium.launch(headless=True, **t)
        except Exception:
            pass
    raise narrar_aulas.Erro("Não consegui abrir um navegador (Edge, Chrome ou Chromium) pelo Playwright.")


class Gravador:
    def __init__(self, pg, saida_video=None, ffmpeg="ffmpeg"):
        self.pg, self.n, self.x, self.y = pg, 0, L / 2, A / 2
        self.ff = None
        if saida_video:
            self.ff = subprocess.Popen([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS),
                                        "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                                        "-preset", "veryfast", saida_video], stdin=subprocess.PIPE)

    @property
    def t(self):
        return self.n / FPS

    def quadros(self, n):
        for _ in range(max(0, int(n))):
            self.pg.evaluate("__vt.passo(%f)" % (1000 / FPS))
            if self.ff:
                self.ff.stdin.write(self.pg.screenshot(type="jpeg", quality=90))
            self.n += 1

    def seg(self, s):
        self.quadros(round(s * FPS))

    def mover(self, x, y, s=None):
        d = math.hypot(x - self.x, y - self.y)
        if s is None:
            s = min(1.0, max(0.35, d / 900))
        n = max(2, round(s * FPS))
        x0, y0 = self.x, self.y
        for i in range(1, n + 1):
            k = i / n
            k = k * k * (3 - 2 * k)                      # acelera e freia, como uma mão
            self.x, self.y = x0 + (x - x0) * k, y0 + (y - y0) * k
            self.pg.mouse.move(self.x, self.y)
            self.quadros(1)

    def clicar(self, x, y):
        self.mover(x, y)
        self.quadros(4)
        self.pg.mouse.down(); self.quadros(3); self.pg.mouse.up()
        self.quadros(10)

    def arrastar(self, de, para, s=1.2, via=None):
        self.mover(*de)
        self.quadros(4)
        self.pg.mouse.down(); self.quadros(4)
        pts = [tuple(v) for v in (via or [])] + [tuple(para)]
        cada = max(0.35, s / len(pts))
        for (x, y) in pts:
            self.mover(x, y, cada)
        self.quadros(4)
        self.pg.mouse.up(); self.quadros(8)

    def fechar(self):
        if self.ff:
            self.ff.stdin.close(); self.ff.wait()


def executar(g, ac):
    a = ac.get("a")
    if a == "mover": g.mover(ac["x"], ac["y"])
    elif a == "clicar": g.clicar(ac["x"], ac["y"])
    elif a == "arrastar": g.arrastar(ac["de"], ac["para"], ac.get("s", 1.2), ac.get("via"))
    elif a == "apontar":
        g.mover(ac["x"], ac["y"]); g.pg.evaluate("__hd.anel(%f,%f,%f)" % (ac["x"], ac["y"], ac.get("s", 1.5))); g.seg(ac.get("s", 1.5))
    elif a == "esperar": g.seg(ac.get("s", 1))
    elif a == "tecla":
        for _ in range(ac.get("vezes", 1)):
            g.pg.keyboard.press(ac["tecla"]); g.quadros(5)
    else:
        raise narrar_aulas.Erro(f"ação desconhecida no roteiro: {ac}")


def gravar(aula, lab, demo, motor, ensaio=None):
    from playwright.sync_api import sync_playwright
    ident, slug = aula["id"], aula["sim"]["slug"]
    arq = os.path.join(comum.FONTE, "sims_html", slug + ".html")
    if not os.path.exists(arq):
        raise narrar_aulas.Erro(f"Falta a cópia do simulador: {arq}")
    ffmpeg = narrar_aulas.achar_ffmpeg()
    cenas = demo["cenas"]
    # 1) narração de cada cena (ou duração estimada, no ensaio)
    durs, audios = [], []
    for i, c in enumerate(cenas):
        if ensaio:
            durs.append(len(re.findall(r"\w+", c["fala"])) / 2.6); audios.append(None)
            continue
        pasta = os.path.join(CACHE, ident)
        os.makedirs(pasta, exist_ok=True)
        mp3 = os.path.join(pasta, f"{i + 1:02d}-{comum.marca(c['fala'])}-{motor}.mp3")
        if not os.path.exists(mp3):
            narrar_aulas.sintetizar(motor, c["fala"], mp3, ffmpeg)
        durs.append(narrar_aulas.duracao(ffmpeg, mp3)); audios.append(mp3)
    # 2) gravação quadro a quadro
    os.makedirs(VIDEOS, exist_ok=True)
    mudo = os.path.join(VIDEOS, ident + ".mudo.mp4")
    inicios = []
    with sync_playwright() as p:
        b = achar_navegador(p)
        pg = b.new_page(viewport={"width": L, "height": A})
        pg.add_init_script(RELOGIO)
        url = "file:///" + os.path.abspath(arq).replace("\\", "/").lstrip("/") + f"?screens={demo.get('tela', aula['sim']['tela_numero'])}&randomSeed={demo.get('semente', 7)}"
        pg.goto(url, wait_until="load")
        pg.wait_for_function("() => window.phet && phet.joist && phet.joist.sim && !document.getElementById('splash-container')", timeout=90000, polling=250)
        pg.wait_for_timeout(1500)
        pg.evaluate(CAMADA, None)
        pg.evaluate("([a,b,c,d,e]) => __hd.cartao(a,b,c,d,e)", ["HEDU LAB", f"{lab['nome']} · Aula {aula['numero']}", aula["titulo"],
                                                              f"Demonstração no simulador {aula['sim']['nome']}", ""])
        pg.mouse.move(L / 2, A / 2)
        pg.evaluate("__vt.ligar()")
        g = Gravador(pg, None if ensaio else mudo, ffmpeg)
        if not ensaio:
            g.seg(2.6)
        pg.evaluate("__hd.mostrar(false, %s)" % ("true" if ensaio else "false"))
        g.seg(0.6)
        for i, c in enumerate(cenas):
            t0 = g.t
            inicios.append(t0)
            for ac in c.get("acoes", []):
                if "em" in ac and g.t - t0 < ac["em"]:
                    g.seg(ac["em"] - (g.t - t0))
                executar(g, ac)
            falta = durs[i] + 0.45 - (g.t - t0)
            if falta > 0:
                g.seg(falta)
            if ensaio:
                pg.screenshot(path=os.path.join(ensaio, f"{ident}_c{i + 1:02d}.jpg"), type="jpeg", quality=70)
                print(f"  cena {i + 1}: {g.t - t0:.1f} s (fala ~{durs[i]:.1f} s)", flush=True)
        if not ensaio:
            pg.evaluate("__hd.cursor(false)")
            pg.evaluate("([a,b,c,d,e]) => __hd.cartao(a,b,c,d,e)", ["HEDU LAB", f"{lab['nome']} · Aula {aula['numero']}", "Agora é a sua vez",
                                                                  "Abra o simulador na etapa Experimentação e refaça os passos, registrando o que você observar.", ATRIB])
            pg.evaluate("__hd.mostrar(true, false)")
            g.seg(4.5)
        g.fechar()
        total = g.t
        b.close()
    if ensaio:
        print(f"  ensaio de {ident}: {total:.0f} s no total")
        return
    # 3) junta a narração no tempo de cada cena
    final = os.path.join(VIDEOS, ident + ".mp4")
    ent, filtros, nomes = ["-i", mudo], [], []
    for i, (mp3, t0) in enumerate(zip(audios, inicios)):
        ent += ["-i", mp3]
        filtros.append(f"[{i + 1}:a]adelay={int(t0 * 1000)}:all=1[a{i}]"); nomes.append(f"[a{i}]")
    filtros.append("".join(nomes) + f"amix=inputs={len(nomes)}:normalize=0:dropout_transition=0,apad[a]")
    r = subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y"] + ent + ["-filter_complex", ";".join(filtros), "-map", "0:v", "-map", "[a]",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-maxrate", "600k", "-bufsize", "1500k", "-pix_fmt", "yuv420p", "-g", "90",
                        "-c:a", "aac", "-b:a", "64k", "-ac", "1", "-ar", "24000", "-shortest", "-movflags", "+faststart", final], capture_output=True)
    if r.returncode != 0:
        raise narrar_aulas.Erro("ffmpeg falhou ao montar o vídeo: " + r.stderr.decode("utf8", errors="replace")[-400:])
    os.remove(mudo)
    print(f"  ok  videos/{ident}.mp4  ({total:.0f} s, {os.path.getsize(final) / 1e6:.1f} MB)", flush=True)
    return total


def caminho_demo(lab_id, n):
    return os.path.join(comum.FONTE, "conteudo", lab_id, f"{n:02d}.demo.json")


def main():
    ap = argparse.ArgumentParser(description="Vídeos de demonstração do HEDU LAB")
    ap.add_argument("--motor", choices=["edge", "gemini"], default="edge")
    ap.add_argument("--ensaio", metavar="PASTA", help="não grava vídeo nem voz; salva uma foto no fim de cada cena")
    ap.add_argument("--refazer", action="store_true")
    ap.add_argument("alvos", nargs="*")
    a = ap.parse_args()
    if a.ensaio:
        os.makedirs(a.ensaio, exist_ok=True)
    p_est = os.path.join(VIDEOS, "_estado.json")
    try:
        estado = json.load(open(p_est, encoding="utf8"))
    except Exception:
        estado = {}
    for lab, n, aula in comum.aulas():
        if a.alvos and not any(aula["id"].startswith(x) for x in a.alvos):
            continue
        pd = caminho_demo(lab["id"], n)
        if not os.path.exists(pd):
            if a.alvos: print(f"  {aula['id']}: sem roteiro de demonstração ({os.path.basename(pd)})")
            continue
        demo = json.load(open(pd, encoding="utf8"))
        marca = comum.marca(json.dumps(demo, sort_keys=True, ensure_ascii=False) + aula["titulo"])
        final = os.path.join(VIDEOS, aula["id"] + ".mp4")
        reg = estado.get(aula["id"], {})
        if not a.ensaio and not a.refazer and os.path.exists(final) and reg.get("roteiro") == marca and reg.get("motor") == a.motor:
            continue
        print(f"{aula['id']}: {'ensaiando' if a.ensaio else 'gravando'} ({len(demo['cenas'])} cenas)", flush=True)
        try:
            seg = gravar(aula, lab, demo, a.motor, a.ensaio)
        except narrar_aulas.LimiteDiario as e:
            print("\nPAREI: o limite diário gratuito do Google foi atingido. Rode de novo amanhã; continua de onde parou.", str(e)[:150])
            return 2
        if not a.ensaio:
            try:  # relê: outra gravação em paralelo pode ter atualizado o arquivo
                estado = json.load(open(p_est, encoding="utf8"))
            except Exception:
                pass
            estado[aula["id"]] = {"roteiro": marca, "motor": a.motor, "seg": round(seg)}
            json.dump(estado, open(p_est, "w", encoding="utf8"), ensure_ascii=False, indent=0, sort_keys=True)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except narrar_aulas.Erro as e:
        print("\nERRO:", e); sys.exit(1)
