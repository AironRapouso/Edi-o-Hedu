# Confere os arquivos de aula. Uso (na pasta _fonte): python -X utf8 motor/validar.py [conteudo/<lab> ...]
import json, os, re, sys, glob

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTE = os.path.join(AQUI, "..")
MATRIZ = json.load(open(os.path.join(FONTE, "matriz.json"), encoding="utf8"))
PREF = {"fisica": "fis", "matematica": "mat", "estatistica": "est", "quimica": "qui", "terra-espaco": "ter", "biologia": "bio"}
FAIXAS = {"problematizacao": (170, 230), "bloco": (120, 170), "hipoteses": (50, 85), "experimentacao": (50, 85),
          "desafio": (45, 80), "avaliacao": (30, 55), "sintese": (90, 130)}
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
RUIM_FALA = re.compile(r"[()\[\]{}=*/#_<>]|\d\s*[·x×]\s*\d|—|–")


def palavras(t):
    return len(re.findall(r"\w+", t, re.UNICODE))


def conferir(p):
    erros, avisos = [], []
    E, A = erros.append, avisos.append
    try:
        a = json.load(open(p, encoding="utf8"))
    except Exception as e:
        return [f"JSON inválido: {e}"], []
    lab = os.path.basename(os.path.dirname(p))
    n = int(os.path.basename(p)[:2])
    m = next(l for l in MATRIZ["labs"] if l["id"] == lab)
    ma = next(x for x in m["aulas"] if x["n"] == n)
    if a.get("id") != f"{PREF[lab]}-{n:02d}": E(f"id deveria ser {PREF[lab]}-{n:02d}")
    if a.get("lab") != lab: E("lab errado")
    if a.get("numero") != n: E("numero errado")
    if a.get("bncc") != ma["bncc"]: E(f"bncc deveria ser {ma['bncc']}")
    if a.get("sim", {}).get("slug") != ma["sim"]: E(f"sim.slug deveria ser {ma['sim']}")
    for k in ("nome", "tela", "tela_numero"):
        if k not in a.get("sim", {}): E(f"sim.{k} faltando")
    for k in ("titulo", "objeto", "resumo"):
        if not a.get(k): E(f"{k} faltando")
    if len(a.get("objetivos", [])) != 3: E("objetivos: precisam ser 3")
    if not 4 <= len(a.get("glossario", [])) <= 6: E("glossario: 4 a 6 termos")
    et = a.get("etapas", {})
    for k in ("problematizacao", "fundamentacao", "hipoteses", "experimentacao", "desafio", "avaliacao", "sintese"):
        if k not in et: E(f"etapa {k} faltando")
    if erros: return erros, avisos

    def fala(nome, texto, faixa):
        q = palavras(texto or "")
        lo, hi = FAIXAS[faixa]
        if q < lo or q > hi: E(f"{nome}: {q} palavras (faixa {lo}-{hi})")
        r = RUIM_FALA.search(texto or "")
        if r: E(f"{nome}: caractere que não se fala: '{r.group(0)}' em \"...{texto[max(0, r.start()-25):r.end()+15]}...\"")

    fala("problematizacao.narracao", et["problematizacao"].get("narracao"), "problematizacao")
    if not et["problematizacao"].get("pergunta_norteadora"): E("pergunta_norteadora faltando")
    if len(et["problematizacao"].get("contexto", [])) != 3: E("problematizacao.contexto: 3 itens")
    bl = et["fundamentacao"].get("blocos", [])
    if len(bl) != 3: E("fundamentacao: exatamente 3 blocos")
    for i, b in enumerate(bl):
        fala(f"bloco {i+1}", b.get("narracao"), "bloco")
        if len(b.get("resumo", [])) != 3: E(f"bloco {i+1}: resumo com 3 frases")
        if not b.get("exemplo"): E(f"bloco {i+1}: exemplo faltando")
        pp = b.get("pare_e_pense", {})
        if not pp.get("pergunta") or not pp.get("resposta"): E(f"bloco {i+1}: pare_e_pense incompleto")
        if "formula" in b and not (b["formula"].get("expressao") and b["formula"].get("legenda")): E(f"bloco {i+1}: formula incompleta")
    fala("hipoteses.narracao", et["hipoteses"].get("narracao"), "hipoteses")
    hp = et["hipoteses"].get("perguntas", [])
    if len(hp) != 3: E("hipoteses: 3 perguntas")
    for i, h in enumerate(hp):
        if len(h.get("opcoes", [])) != 3 or not h.get("conferir") or not h.get("pergunta"): E(f"hipótese {i+1} incompleta (3 opcoes + conferir)")
    ex = et["experimentacao"]
    fala("experimentacao.narracao", ex.get("narracao"), "experimentacao")
    if not 3 <= len(ex.get("preparo", [])) <= 4: E("preparo: 3 a 4 itens")
    if not 5 <= len(ex.get("passos", [])) <= 6: E("passos: 5 ou 6")
    for i, s in enumerate(ex.get("passos", [])):
        for k in ("faca", "observe", "registre"):
            if not s.get(k): E(f"passo {i+1}: {k} faltando")
    tb = ex.get("tabela", {})
    if not (tb.get("titulo") and 3 <= len(tb.get("colunas", [])) <= 4 and 2 <= len(tb.get("linhas", [])) <= 4): E("tabela: titulo, 3-4 colunas, 2-4 linhas")
    d = et["desafio"]
    fala("desafio.narracao", d.get("narracao"), "desafio")
    if not (d.get("situacao") and 2 <= len(d.get("tarefas", [])) <= 3 and d.get("dica") and d.get("resposta_esperada")): E("desafio incompleto")
    av = et["avaliacao"]
    fala("avaliacao.narracao", av.get("narracao"), "avaliacao")
    qs = av.get("questoes", [])
    if len(qs) != 5: E("avaliacao: 5 questões")
    pos = []
    for i, q in enumerate(qs):
        if len(q.get("alternativas", [])) != 4: E(f"questão {i+1}: 4 alternativas")
        if q.get("correta") not in (0, 1, 2, 3): E(f"questão {i+1}: correta 0-3")
        if q.get("nivel") not in ("lembrar", "compreender", "aplicar", "analisar"): E(f"questão {i+1}: nivel inválido")
        if palavras(q.get("comentario", "")) < 15: E(f"questão {i+1}: comentário curto demais")
        pos.append(q.get("correta"))
    if len(set(pos)) < 3: E(f"avaliacao: varie a posição da alternativa correta (está {pos})")
    if sum(1 for q in qs if q.get("nivel") in ("aplicar", "analisar")) < 2: E("avaliacao: pelo menos 2 questões de aplicar/analisar")
    s = et["sintese"]
    fala("sintese.narracao", s.get("narracao"), "sintese")
    if len(s.get("ideias", [])) != 3: E("sintese.ideias: 3")
    if set(s.get("star", {})) != {"situacao", "tarefa", "acao", "resultado", "aprendizado"}: E("sintese.star: 5 chaves")
    if not s.get("para_casa"): E("para_casa faltando")
    pr = a.get("professor", {})
    if len(pr.get("antes", [])) != 3 or len(pr.get("durante", [])) != 3: E("professor: antes e durante com 3 itens")
    if len(pr.get("erros_comuns", [])) != 3: E("professor.erros_comuns: 3")
    if not pr.get("adaptacoes"): E("professor.adaptacoes faltando")
    if not 3 <= len(pr.get("competencias", [])) <= 4: E("professor.competencias: 3 ou 4")
    rb = pr.get("rubrica", [])
    if len(rb) != 3 or any(set(r) != {"criterio", "iniciante", "proficiente", "avancado"} for r in rb): E("professor.rubrica: 3 critérios completos")
    bruto = open(p, encoding="utf8").read()
    if EMOJI.search(bruto): E("tem emoji")
    return erros, avisos


alvos = sys.argv[1:] or [os.path.join(FONTE, "conteudo", l["id"]) for l in MATRIZ["labs"]]
total = ruins = 0
for alvo in alvos:
    arqs = sorted(glob.glob(os.path.join(alvo, "[0-9][0-9].json"))) if os.path.isdir(alvo) else [alvo]
    for p in arqs:
        total += 1
        e, a = conferir(p)
        rot = os.path.relpath(p, FONTE)
        if e:
            ruins += 1
            print(f"ERRO  {rot}")
            for x in e: print("   -", x)
        else:
            print(f"ok    {rot}")
print(f"\n{total} aula(s) conferida(s), {ruins} com erro.")
sys.exit(1 if ruins else 0)
