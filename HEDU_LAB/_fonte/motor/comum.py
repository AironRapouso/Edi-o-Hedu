# Funções usadas por montar.py e narrar_aulas.py.
import json, os, glob, hashlib

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTE = os.path.abspath(os.path.join(AQUI, ".."))
RAIZ = os.path.abspath(os.path.join(FONTE, ".."))          # pasta HEDU_LAB
AUDIOS = os.path.join(RAIZ, "audios")
PREF = {"fisica": "fis", "matematica": "mat", "estatistica": "est", "quimica": "qui", "terra-espaco": "ter", "biologia": "bio"}


def matriz():
    return json.load(open(os.path.join(FONTE, "matriz.json"), encoding="utf8"))


def aulas():
    """Lista (lab, n, dados) de todas as aulas que já têm JSON, na ordem da matriz."""
    out = []
    for lab in matriz()["labs"]:
        for a in lab["aulas"]:
            p = os.path.join(FONTE, "conteudo", lab["id"], f"{a['n']:02d}.json")
            if os.path.exists(p):
                out.append((lab, a["n"], json.load(open(p, encoding="utf8"))))
    return out


def trechos(aula):
    """Trechos narrados de uma aula: lista de (arquivo_sem_extensao, etapa, texto)."""
    e = aula["etapas"]
    t = [("1-problematizacao", "problematizacao", e["problematizacao"]["narracao"])]
    for i, b in enumerate(e["fundamentacao"]["blocos"], 1):
        t.append((f"2-fundamentacao-{i}", "fundamentacao", b["narracao"]))
    t += [("3-hipoteses", "hipoteses", e["hipoteses"]["narracao"]),
          ("4-experimentacao", "experimentacao", e["experimentacao"]["narracao"]),
          ("5-desafio", "desafio", e["desafio"]["narracao"]),
          ("6-avaliacao", "avaliacao", e["avaliacao"]["narracao"]),
          ("7-sintese", "sintese", e["sintese"]["narracao"])]
    return t


def marca(texto):
    return hashlib.sha1(texto.strip().encode("utf8")).hexdigest()[:12]


def ler_estado():
    p = os.path.join(AUDIOS, "_estado.json")
    try:
        return json.load(open(p, encoding="utf8"))
    except Exception:
        return {}


def gravar_estado(est):
    os.makedirs(AUDIOS, exist_ok=True)
    p = os.path.join(AUDIOS, "_estado.json")
    json.dump(est, open(p, "w", encoding="utf8"), ensure_ascii=False, indent=0, sort_keys=True)
