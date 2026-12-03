# Extrai os rótulos em português (pt_BR) de cada simulador PhET baixado em sims_html
# e grava um .txt por simulador em sims_textos (usado só para escrever os roteiros com
# os nomes reais dos botões). Uso: python -I -X utf8 extrair_textos.py
import json, os, re, sys, glob

AQUI = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(AQUI, "..", "sims_html")
DEST = os.path.join(AQUI, "..", "sims_textos")
os.makedirs(DEST, exist_ok=True)


def achar_json(txt, marca):
    i = txt.find(marca)
    if i < 0:
        return None
    i = txt.find("{", i)
    prof, j, em_str, esc = 0, i, False, False
    while j < len(txt):
        c = txt[j]
        if em_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                em_str = False
        else:
            if c == '"':
                em_str = True
            elif c == "{":
                prof += 1
            elif c == "}":
                prof -= 1
                if prof == 0:
                    return txt[i:j + 1]
        j += 1
    return None


for p in sorted(glob.glob(os.path.join(ORIG, "*.html"))):
    nome = os.path.basename(p)[:-5]
    txt = open(p, encoding="utf8", errors="replace").read()
    bruto = achar_json(txt, "window.phet.chipper.strings")
    if not bruto:
        print("SEM TEXTOS:", nome)
        continue
    try:
        dados = json.loads(bruto)
    except Exception as e:
        print("JSON falhou:", nome, e)
        continue
    pt = dados.get("pt_BR") or {}
    en = dados.get("en") or {}
    linhas = []
    for k in sorted(set(pt) | set(en)):
        if "a11y" in k or "/a11y." in k or k.startswith(("JOIST/", "SCENERY_PHET/", "SUN/", "TAMBO/", "VEGAS/", "SCENERY/", "PHET_CORE/")) and "screen" not in k.lower():
            continue
        v = pt.get(k, en.get(k))
        if isinstance(v, dict):
            v = v.get("value", "")
        v = str(v).replace("\n", " ").strip()
        v = re.sub(r"[‪-‮⁦-⁩]", "", v)
        if not v or len(v) > 160:
            continue
        marca = "" if k in pt else "  [sem tradução, aparece em inglês]"
        linhas.append(f"{k.split('/', 1)[-1]} = {v}{marca}")
    with open(os.path.join(DEST, nome + ".txt"), "w", encoding="utf8") as f:
        f.write(f"# Rótulos do simulador PhET '{nome}' em português do Brasil (chave interna = texto na tela)\n")
        f.write("\n".join(linhas) + "\n")
    print(nome, len(linhas), "rótulos; pt_BR:", len(pt))
