# Monta o site do HEDU LAB a partir dos arquivos de aula (conteudo/<lab>/<NN>.json).
# Uso (a partir da pasta _fonte):  python -X utf8 motor/montar.py
# Gera, na pasta HEDU_LAB:  "ABRIR HEDU LAB.html", "ESTRUTURA DO PROJETO.html", aulas/*.html e recursos/.
# Tudo é HTML estático: abre direto do disco, sem servidor. Só o simulador PhET precisa de internet.
import html, json, os, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comum

RAIZ, FONTE = comum.RAIZ, comum.FONTE
M = comum.matriz()
ROTA = M["rota"]
ESTADO_AUDIO = comum.ler_estado()
ATRIB_EN = "Simulation by PhET Interactive Simulations, University of Colorado Boulder, licensed under CC BY-NC 4.0 (https://phet.colorado.edu)"
ATRIB = ('Simulação de <a href="https://phet.colorado.edu" target="_blank" rel="noopener">PhET Interactive Simulations</a>, '
         'University of Colorado Boulder, licenciada sob CC BY-NC 4.0 (https://phet.colorado.edu). '
         '<span lang="en">Simulation by PhET Interactive Simulations, University of Colorado Boulder, licensed under CC BY-NC 4.0.</span>')
try:
    TELAS = json.load(open(os.path.join(FONTE, "sims_telas.json"), encoding="utf8"))
except Exception:
    TELAS = {}
try:
    BNCC = json.load(open(os.path.join(FONTE, "bncc_conferencia.json"), encoding="utf8"))
except Exception:
    BNCC = None


def e(t):
    return html.escape(str(t), quote=True)


def lista(itens, tag="ul"):
    return f"<{tag}>" + "".join(f"<li>{e(i)}</li>" for i in itens) + f"</{tag}>"


def nome_arq(lab_id, n):
    return f"{lab_id}-{n:02d}"


def pagina(titulo, corpo, raiz="", cor="#4285F4", attrs="", scripts=True, extra_head=""):
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<link rel="stylesheet" href="{raiz}recursos/hedu.css">
<style>:root{{--lab:{cor}}}</style>{extra_head}
</head>
<body {attrs}>
<div class="faixa4"></div>
{corpo}
{'<script src="' + raiz + 'recursos/hedu.js"></script>' if scripts else ''}
</body>
</html>
"""


def url_sim(sim):
    u = f"https://phet.colorado.edu/sims/html/{sim['slug']}/latest/{sim['slug']}_all.html?locale=pt_BR"
    if TELAS.get(sim["slug"], {}).get("telas", 1) > 1:
        u += f"&initialScreen={int(sim.get('tela_numero', 1))}"
    return u


def audio(aula, nome, texto, raiz="../"):
    rel = f"audios/{aula['id']}/{nome}.mp3"
    tem = os.path.exists(os.path.join(RAIZ, rel))
    if tem:
        tocador = f'<audio controls preload="none" src="{raiz}{rel}"></audio>'
        return (f'<div class="audio"><div class="linha">{tocador}'
                f'<button type="button" class="btn leve btn-transc" aria-expanded="false">Transcrição</button></div>'
                f'<div class="transc" hidden><p>{e(texto)}</p></div></div>')
    return (f'<div class="audio"><div class="linha"><p class="aviso">A narração deste trecho ainda não foi gravada. '
            f'Leia o texto do narrador abaixo.</p></div><div class="transc"><p>{e(texto)}</p></div></div>')


def cabeca_etapa(i, et, titulo_extra=""):
    return (f'<header><span class="rotulo">Etapa {i + 1} de 7 · <span class="tempo">{et["min"]} minutos</span></span>'
            f'<h2>{e(et["nome"])}</h2><p class="sub">{e(titulo_extra or et["desc"])}</p></header>')


def avancar(i, et):
    ant = f'<button type="button" class="btn leve" data-ir="{ROTA[i - 1]["id"]}">Voltar</button>' if i else "<span></span>"
    txt = "Concluir etapa e seguir" if i < 6 else "Concluir a aula"
    return f'<div class="avancar nao-imprime">{ant}<button type="button" class="btn" data-concluir="{et["id"]}">{txt}</button></div>'


# ------------------------------------------------------------------ página da aula
def pagina_aula(lab, n, a):
    E = a["etapas"]
    arq = nome_arq(lab["id"], n)
    s = []
    # 1 problematização
    p = E["problematizacao"]
    s.append(f'<section class="etapa" data-etapa="problematizacao">{cabeca_etapa(0, ROTA[0])}'
             + audio(a, "1-problematizacao", p["narracao"])
             + f'<p class="rotulo">A pergunta desta aula</p><p class="norte">{e(p["pergunta_norteadora"])}</p>'
             + '<p class="rotulo">Onde isso aparece</p><div class="grade3">' + "".join(f'<div class="card marcado"><p style="margin:0">{e(c)}</p></div>' for c in p["contexto"]) + '</div>'
             + '<div class="grade2"><details open><summary>O que você vai conseguir fazer ao final</summary>' + lista(a["objetivos"]) + '</details>'
             + '<details><summary>Palavras importantes (glossário)</summary><dl>' + "".join(f'<dt>{e(g["termo"])}</dt><dd>{e(g["definicao"])}</dd>' for g in a["glossario"]) + '</dl></details></div>'
             + avancar(0, ROTA[0]) + '</section>')
    # 2 fundamentação
    b_html = ""
    for i, b in enumerate(E["fundamentacao"]["blocos"], 1):
        f = b.get("formula")
        b_html += (f'<article class="card bloco"><h3><span class="num">{i}</span>{e(b["titulo"])}</h3>'
                   + audio(a, f"2-fundamentacao-{i}", b["narracao"])
                   + '<p class="rotulo">Resumo</p>' + lista(b["resumo"])
                   + (f'<div class="formula"><div class="exp">{e(f["expressao"])}</div><div class="leg">{e(f["legenda"])}</div></div>' if f else "")
                   + f'<div class="exemplo"><span class="rotulo">Exemplo</span><p style="margin:0">{e(b["exemplo"])}</p></div>'
                   + f'<div class="pense"><span class="rotulo">Pare e pense</span><p style="margin:0">{e(b["pare_e_pense"]["pergunta"])}</p>'
                   + f'<div class="resp"><button type="button" class="btn leve nao-imprime" data-revelar="pp-{i}">Ver a resposta</button>'
                   + f'<p id="pp-{i}" hidden style="margin:0"><b>Resposta:</b> {e(b["pare_e_pense"]["resposta"])}</p></div></div></article>')
    s.append(f'<section class="etapa" data-etapa="fundamentacao">{cabeca_etapa(1, ROTA[1])}'
             '<p class="sub">Ouça cada bloco, leia o resumo e responda ao "pare e pense" antes de ver a resposta.</p>'
             + b_html + avancar(1, ROTA[1]) + '</section>')
    # 3 hipóteses
    h = E["hipoteses"]
    h_html = ""
    for i, q in enumerate(h["perguntas"], 1):
        ops = "".join(f'<label class="opcao"><input type="radio" name="hip-{i}" data-k="hip-{i}" value="{e(o)}"><span>{e(o)}</span></label>' for o in q["opcoes"])
        h_html += (f'<div class="card marcado"><h3>{i}. {e(q["pergunta"])}</h3><div class="opcoes">{ops}</div>'
                   f'<p class="conferir"><b>Como você vai conferir:</b> {e(q["conferir"])}</p></div>')
    s.append(f'<section class="etapa" data-etapa="hipoteses">{cabeca_etapa(2, ROTA[2])}' + audio(a, "3-hipoteses", h["narracao"])
             + h_html + '<p class="sub">Suas previsões ficam guardadas e voltam na Síntese, para você comparar com o que observou.</p>'
             + avancar(2, ROTA[2]) + '</section>')
    # 4 experimentação
    x = E["experimentacao"]
    sim = a["sim"]
    video_rel = f"videos/{a['id']}.mp4"
    video = ""
    if os.path.exists(os.path.join(RAIZ, video_rel)):
        video = ('<div class="card marcado"><span class="rotulo">Demonstração gravada</span><h3>Veja o professor usando o simulador</h3>'
                 f'<video controls preload="metadata" playsinline style="width:100%;border-radius:8px;background:#000;display:block" src="../{video_rel}"></video>'
                 f'<p class="atrib">O vídeo mostra o simulador {e(sim["nome"])}. {ATRIB}</p>'
                 '<p class="sub" style="margin:.5rem 0 0">Assista primeiro. Depois, abra o simulador e faça você mesmo os passos abaixo.</p></div>')
    passos = ""
    for i, ps in enumerate(x["passos"], 1):
        passos += (f'<div class="card passo"><h3>Passo {i}</h3><p><b>Faça:</b> {e(ps["faca"])}</p><p><b>Observe:</b> {e(ps["observe"])}</p>'
                   f'<label><b>Registre:</b> {e(ps["registre"])}<textarea data-k="reg-{i}" data-pergunta="{e(ps["registre"])}" placeholder="Escreva com as suas palavras o que você observou."></textarea></label></div>')
    tb = x["tabela"]
    linhas = "".join("<tr><th scope=\"row\">" + e(l) + "</th>" + "".join(f'<td><input type="text" data-k="tab-{i}-{j}" aria-label="{e(l)}: {e(c)}"></td>' for j, c in enumerate(tb["colunas"][1:])) + "</tr>" for i, l in enumerate(tb["linhas"]))
    tabela = (f'<div class="card"><h3>{e(tb["titulo"])}</h3><div class="tabela-wrap"><table id="tabela-registro" data-titulo="{e(tb["titulo"])}"><tr>'
              + "".join(f"<th>{e(c)}</th>" for c in tb["colunas"]) + f"</tr>{linhas}</table></div></div>")
    sim_html = (f'<div class="sim-caixa"><div class="sim-quadro" data-src="{e(url_sim(sim))}" data-titulo="Simulador PhET: {e(sim["nome"])}">'
                f'<div class="espera"><div><p><b>{e(sim["nome"])}</b><br><span class="sub">Tela usada nesta aula: {e(sim["tela"])}. O simulador precisa de internet.</span></p>'
                '<button type="button" class="btn" data-sim-abrir>Abrir o simulador</button></div></div></div>'
                '<div class="sim-barra nao-imprime"><button type="button" class="btn leve" data-sim-cheia>Tela cheia</button>'
                f'<a class="btn leve" href="{e(url_sim(sim))}" target="_blank" rel="noopener">Abrir em outra aba</a></div>'
                f'<p class="atrib">{ATRIB}</p>'
                '<p class="atrib">No celular, vire o aparelho e use Tela cheia para enxergar melhor os controles.</p></div>')
    s.append(f'<section class="etapa" data-etapa="experimentacao">{cabeca_etapa(3, ROTA[3])}' + audio(a, "4-experimentacao", x["narracao"])
             + '<div class="exp-grade">' + sim_html + '<div>' + video
             + '<div class="card"><h3>Antes de começar</h3>' + lista(x["preparo"], "ol") + '</div>' + passos + tabela + '</div></div>'
             + avancar(3, ROTA[3]) + '</section>')
    # 5 desafio
    d = E["desafio"]
    tarefas = "".join(f'<label class="card"><b>{i}.</b> {e(t)}<textarea data-k="desafio-{i}" data-pergunta="{e(t)}" placeholder="Sua resposta"></textarea></label>' for i, t in enumerate(d["tarefas"], 1))
    s.append(f'<section class="etapa" data-etapa="desafio">{cabeca_etapa(4, ROTA[4])}' + audio(a, "5-desafio", d["narracao"])
             + f'<div class="card marcado"><span class="rotulo">Situação-problema</span><p style="margin:0;font-size:1.08rem">{e(d["situacao"])}</p></div>'
             + tarefas + f'<details><summary>Preciso de uma dica</summary><p style="margin:0">{e(d["dica"])}</p></details>'
             + '<div class="card"><h3>Resposta comentada</h3><p class="sub" id="aviso-resposta"></p>'
             '<button type="button" class="btn nao-imprime" id="ver-resposta" disabled>Ver a resposta comentada</button>'
             f'<p id="resposta-desafio" hidden style="margin:0">{e(d["resposta_esperada"])}</p></div>'
             + avancar(4, ROTA[4]) + '</section>')
    # 6 avaliação
    av = E["avaliacao"]
    qs = ""
    for i, q in enumerate(av["questoes"], 1):
        alts = "".join(f'<button type="button" class="opcao"><span class="letra">{"ABCD"[j]}</span><span>{e(t)}</span></button>' for j, t in enumerate(q["alternativas"]))
        qs += (f'<div class="card questao" data-certa="{q["correta"]}"><h3>{i}. {e(q["enunciado"])}<span class="nivel">{e(q["nivel"])}</span></h3>'
               f'<div class="opcoes">{alts}</div><div class="retorno" hidden><p style="margin:0"><b class="veredito"></b> {e(q["comentario"])}</p></div></div>')
    s.append(f'<section class="etapa" data-etapa="avaliacao">{cabeca_etapa(5, ROTA[5])}' + audio(a, "6-avaliacao", av["narracao"]) + qs
             + '<div class="card marcado"><p class="nota" id="nota" style="margin:0 0 .6rem"></p><button type="button" class="btn leve nao-imprime" id="refazer">Refazer a avaliação</button></div>'
             + avancar(5, ROTA[5]) + '</section>')
    # 7 síntese
    st = E["sintese"]
    comp = ""
    for i, q in enumerate(h["perguntas"], 1):
        comp += (f'<div class="card comp"><h3>{i}. {e(q["pergunta"])}</h3><p><b>Sua previsão:</b> <span data-previsao="hip-{i}"></span></p>'
                 f'<label><b>Depois da experimentação, a sua previsão:</b><select data-k="conf-{i}"><option value="">escolha</option>'
                 '<option>se confirmou</option><option>se confirmou em parte</option><option>não se confirmou</option></select></label></div>')
    nomes_star = [("situacao", "S", "Situação"), ("tarefa", "T", "Tarefa"), ("acao", "A", "Ação"), ("resultado", "R", "Resultado"), ("aprendizado", "A", "Aprendizado")]
    star = "".join(f'<label><span class="letra">{l}</span><b>{nm}.</b> {e(st["star"][k])}<textarea data-k="star-{k}" data-pergunta="{e(st["star"][k])}"></textarea></label>' for k, l, nm in nomes_star)
    s.append(f'<section class="etapa" data-etapa="sintese">{cabeca_etapa(6, ROTA[6])}' + audio(a, "7-sintese", st["narracao"])
             + '<div class="card marcado"><h3>O que você leva desta aula</h3>' + lista(st["ideias"]) + '</div>'
             + '<h3>Suas hipóteses e o que você observou</h3>' + comp
             + '<details><summary>Rever os meus registros da experimentação</summary><div id="meus-registros"></div></details>'
             + '<div class="card star"><h3>Registro STAR</h3><p class="sub">É assim que você mostra o que aprendeu: Situação, Tarefa, Ação, Resultado e Aprendizado.</p>' + star + '</div>'
             + '<div class="card"><h3>Mapa de competências</h3><p class="sub">Indicadores calculados a partir do que você registrou nesta aula. '
             f'Competências em foco: {e(", ".join(a["professor"]["competencias"]))}. A avaliação final é do professor, com a rubrica da aula.</p>'
             '<div id="mapa-comp" class="tabela-wrap"></div></div>'
             + f'<div class="card"><h3>Para casa</h3><p style="margin:0">{e(st["para_casa"])}</p></div>'
             + '<div class="card marcado"><h3>Registro de aprendizagem</h3><p class="sub">Preencha os seus dados e gere o registro com todas as suas respostas. Na janela de impressão, escolha "Salvar como PDF" para enviar ao professor.</p>'
             '<div class="ident"><label>Nome<input type="text" data-g="nome" autocomplete="name"></label><label>Turma<input type="text" data-g="turma"></label><label>Data<input type="date" data-k="data"></label></div>'
             '<p style="margin:1rem 0 0" class="nao-imprime"><button type="button" class="btn" id="imprimir-registro">Imprimir ou salvar em PDF</button> '
             '<button type="button" class="btn leve" id="copiar-registro">Copiar registro para análise por IA</button> '
             '<button type="button" class="btn leve" id="limpar-aula">Apagar minhas respostas desta aula</button></p></div>'
             + avancar(6, ROTA[6]) + '</section>')

    rota = '<nav class="rota nao-imprime" aria-label="Etapas da aula">' + "".join(
        f'<button type="button" data-ir="{r["id"]}"><span class="n">{i + 1}</span><span><span class="t">{e(r["nome"])}</span><span class="m">{r["min"]} min</span></span></button>'
        for i, r in enumerate(ROTA)) + '</nav>'
    dados = {"lab": lab["nome"], "numero": n, "titulo": a["titulo"], "objeto": a["objeto"], "bncc": ", ".join(a["bncc"]),
             "pergunta": p["pergunta_norteadora"], "hipoteses": [q["pergunta"] for q in h["perguntas"]],
             "situacao": d["situacao"], "sim": sim["nome"],
             "competencias": a["professor"]["competencias"], "rubrica": a["professor"]["rubrica"]}
    corpo = (f'<header class="topo"><a class="marca" href="../ABRIR HEDU LAB.html">HEDU LAB</a><span class="onde">{e(lab["nome"])} · Aula {n}</span>'
             f'<span class="dir nao-imprime"><a href="../ABRIR HEDU LAB.html">Todas as aulas</a><a href="{arq}-professor.html">Material do professor</a></span></header>'
             + rota + '<main class="pagina">'
             + f'<div class="cabeca"><h1>{e(a["titulo"])}</h1><p class="sub" style="margin:0">{e(a["resumo"])}</p>'
             f'<ul class="chips"><li><b>{e(a["objeto"])}</b></li><li>BNCC <b>{e(", ".join(a["bncc"]))}</b></li><li>Simulador <b>{e(sim["nome"])}</b></li><li><b>50 minutos</b></li></ul></div>'
             + "".join(s) + '</main>'
             + f'<footer class="rodape">HEDU LAB · Laboratórios Digitais de Aprendizagem · {ATRIB}</footer>'
             + '<section id="registro" class="so-impressao"></section>'
             + '<script>window.HEDU_AULA=' + json.dumps(dados, ensure_ascii=False).replace("</", "<\\/") + ';</script>')
    return pagina(f'{a["titulo"]} · HEDU LAB', corpo, raiz="../", cor=lab["cor"], attrs=f'data-aula="{a["id"]}"')


# ------------------------------------------------------------------ material do professor
def pagina_professor(lab, n, a):
    E, pr, sim = a["etapas"], a["professor"], a["sim"]
    arq = nome_arq(lab["id"], n)
    c = [f'<header class="topo"><a class="marca" href="../ABRIR HEDU LAB.html">HEDU LAB</a><span class="onde">{e(lab["nome"])} · Aula {n} · Material do professor</span>'
         f'<span class="dir nao-imprime"><a href="{arq}.html">Abrir a aula do aluno</a><a href="#" onclick="window.print();return false">Imprimir</a></span></header>',
         '<main class="pagina doc">',
         f'<div class="cabeca"><span class="rotulo">Material do professor</span><h1>{e(a["titulo"])}</h1><p class="sub" style="margin:0">{e(a["resumo"])}</p>'
         f'<ul class="chips"><li>Laboratório <b>{e(lab["nome"])}</b></li><li>Objeto de conhecimento <b>{e(a["objeto"])}</b></li><li>BNCC <b>{e(", ".join(a["bncc"]))}</b></li>'
         f'<li>Simulador <b>{e(sim["nome"])}</b>, tela <b>{e(sim["tela"])}</b></li><li>Duração <b>50 minutos</b></li></ul></div>']
    if BNCC:
        for cod in a["bncc"]:
            txt = BNCC["habilidades"].get(cod)
            item = next((x for x in BNCC["aulas"] if x["lab"] == lab["id"] and x["n"] == n and x["codigo"] == cod), None)
            if txt:
                c.append(f'<div class="card"><span class="rotulo">Habilidade da BNCC indicada para a aula</span><p><b>({e(cod)})</b> {e(txt)}</p>'
                         + (f'<p class="sub" style="margin:0"><b>Conferência com o texto oficial: {e(item["veredito"].replace("nao", "não"))}.</b> {e(item["justificativa"])}'
                            + (f' Sugestão: {e(item["sugestao"]["codigo"])}. {e(item["sugestao"]["motivo"])}' if item.get("sugestao") else "") + '</p>' if item else "") + '</div>')
    c.append('<h2>Objetivos de aprendizagem</h2>' + lista(a["objetivos"]))
    c.append('<h2>Rota da aula (50 minutos)</h2><div class="tabela-wrap"><table><tr><th>Etapa</th><th>Tempo</th><th>O que acontece</th></tr>'
             + "".join(f'<tr><td>{i + 1}. {e(r["nome"])}</td><td>{r["min"]} min</td><td>{e(r["desc"])}</td></tr>' for i, r in enumerate(ROTA)) + '</table></div>')
    c.append('<h2>Antes da aula</h2>' + lista(pr["antes"]) + '<h2>Durante a aula</h2>' + lista(pr["durante"]))
    c.append('<h2>Erros comuns e como intervir</h2><div class="tabela-wrap"><table><tr><th>Erro do estudante</th><th>Como intervir</th></tr>'
             + "".join(f'<tr><td>{e(x["erro"])}</td><td>{e(x["como_intervir"])}</td></tr>' for x in pr["erros_comuns"]) + '</table></div>')
    c.append(f'<h2>Adaptações</h2><p>{e(pr["adaptacoes"])}</p>')
    c.append(f'<h2>1. Problematização</h2><p><b>Pergunta norteadora:</b> {e(E["problematizacao"]["pergunta_norteadora"])}</p>' + lista(E["problematizacao"]["contexto"]))
    c.append('<h2>2. Fundamentação teórica</h2>')
    for b in E["fundamentacao"]["blocos"]:
        f = b.get("formula")
        c.append(f'<h3>{e(b["titulo"])}</h3>' + lista(b["resumo"]) + (f'<p><b>Fórmula:</b> {e(f["expressao"])} ({e(f["legenda"])})</p>' if f else "")
                 + f'<p><b>Exemplo:</b> {e(b["exemplo"])}</p><p><b>Pare e pense:</b> {e(b["pare_e_pense"]["pergunta"])} <b>Resposta:</b> {e(b["pare_e_pense"]["resposta"])}</p>')
    c.append('<h2>3. Formulação de hipóteses</h2><ol>' + "".join(f'<li>{e(q["pergunta"])} <span class="sub">Opções: {e(" / ".join(q["opcoes"]))}. Conferência: {e(q["conferir"])}</span></li>' for q in E["hipoteses"]["perguntas"]) + '</ol>')
    x = E["experimentacao"]
    c.append(f'<h2>4. Experimentação (tutorial)</h2><p><b>Simulador:</b> {e(sim["nome"])}, tela {e(sim["tela"])}. Endereço: <a href="{e(url_sim(sim))}">{e(url_sim(sim))}</a></p>'
             f'<p class="atrib">{ATRIB}</p><h3>Preparo</h3>' + lista(x["preparo"], "ol")
             + '<div class="tabela-wrap"><table><tr><th>Passo</th><th>Faça</th><th>Observe</th><th>Registre</th></tr>'
             + "".join(f'<tr><td>{i}</td><td>{e(p["faca"])}</td><td>{e(p["observe"])}</td><td>{e(p["registre"])}</td></tr>' for i, p in enumerate(x["passos"], 1)) + '</table></div>'
             + f'<p><b>Tabela de registro do aluno:</b> {e(x["tabela"]["titulo"])}. Colunas: {e("; ".join(x["tabela"]["colunas"]))}. Linhas: {e("; ".join(x["tabela"]["linhas"]))}.</p>')
    d = E["desafio"]
    c.append(f'<h2>5. Desafio de aprendizagem</h2><p>{e(d["situacao"])}</p>' + lista(d["tarefas"], "ol") + f'<p><b>Dica dada ao aluno:</b> {e(d["dica"])}</p><p><b>Resposta esperada:</b> {e(d["resposta_esperada"])}</p>')
    c.append('<h2>6. Avaliação: questões comentadas e gabarito</h2>')
    for i, q in enumerate(E["avaliacao"]["questoes"], 1):
        c.append(f'<div class="card"><p><b>{i}. {e(q["enunciado"])}</b> <span class="sub">(nível: {e(q["nivel"])})</span></p><ol type="A">'
                 + "".join(f'<li>{e(t)}</li>' for t in q["alternativas"]) + f'</ol><p style="margin:0"><b>Gabarito: {"ABCD"[q["correta"]]}.</b> {e(q["comentario"])}</p></div>')
    st = E["sintese"]
    c.append('<h2>7. Síntese</h2>' + lista(st["ideias"]) + '<h3>Registro STAR (evidência de aprendizagem)</h3><div class="tabela-wrap"><table>'
             + "".join(f'<tr><th scope="row">{nm}</th><td>{e(st["star"][k])}</td></tr>' for k, nm in [("situacao", "Situação"), ("tarefa", "Tarefa"), ("acao", "Ação"), ("resultado", "Resultado"), ("aprendizado", "Aprendizado")])
             + f'</table></div><p><b>Para casa:</b> {e(st["para_casa"])}</p>')
    c.append('<h2>Avaliação por competências</h2><p><b>Competências observáveis nesta aula:</b> ' + e("; ".join(pr["competencias"])) + '.</p>'
             '<div class="tabela-wrap"><table><tr><th>Critério</th><th>Iniciante</th><th>Proficiente</th><th>Avançado</th></tr>'
             + "".join(f'<tr><td>{e(r["criterio"])}</td><td>{e(r["iniciante"])}</td><td>{e(r["proficiente"])}</td><td>{e(r["avancado"])}</td></tr>' for r in pr["rubrica"]) + '</table></div>'
             '<p class="sub">Use o "Registro de aprendizagem" que o aluno gera ao final da aula (PDF ou impresso) como evidência para preencher a rubrica.</p>')
    c.append('<h2>Glossário</h2><dl>' + "".join(f'<dt>{e(g["termo"])}</dt><dd>{e(g["definicao"])}</dd>' for g in a["glossario"]) + '</dl>')
    c.append('<h2>Transcrição completa da narração</h2>')
    nomes = {r["id"]: r["nome"] for r in ROTA}
    for nome, etapa, texto in comum.trechos(a):
        rot = nomes[etapa] + (f', bloco {nome[-1]}' if etapa == "fundamentacao" else "")
        c.append(f'<p><b>{e(rot)}.</b> {e(texto)}</p>')
    c.append(f'</main><footer class="rodape">HEDU LAB · Laboratórios Digitais de Aprendizagem · {ATRIB}</footer>')
    return pagina(f'Professor · {a["titulo"]} · HEDU LAB', "".join(c), raiz="../", cor=lab["cor"], scripts=False)


# ------------------------------------------------------------------ página inicial
def pagina_inicial(prontas):
    c = ['<header class="topo"><span class="marca">HEDU LAB</span><span class="onde">Laboratórios Digitais de Aprendizagem</span>'
         '<span class="dir"><a href="TODOS OS CONTEUDOS.html">Todos os conteúdos</a><a href="PROJETO DE ENTREGA.html">Projeto de entrega</a><a href="ESTRUTURA DO PROJETO.html">Estrutura do projeto</a></span></header><main class="pagina">',
         '<div class="heroi"><h1>HEDU LAB</h1><p><b style="color:#fff">Da teoria à experimentação científica.</b> Seis laboratórios digitais para o Ensino Médio, '
         'alinhados à BNCC. Em cada aula você ouve a explicação, faz as suas previsões, testa no simulador, resolve um desafio e registra o que aprendeu.</p></div>',
         '<span class="rotulo">Toda aula segue a mesma rota de 50 minutos</span><ol class="rota-vis">'
         + "".join(f'<li><b>{i}. {e(r["nome"])}</b><span>{r["min"]} min · {e(r["desc"])}</span></li>' for i, r in enumerate(ROTA, 1)) + '</ol>']
    for lab in M["labs"]:
        cards = ""
        for a in lab["aulas"]:
            d = prontas.get((lab["id"], a["n"]))
            if d:
                cards += (f'<a class="aula-card" href="aulas/{nome_arq(lab["id"], a["n"])}.html" data-progresso="{d["id"]}"><span class="num">Aula {a["n"]} · {e(a["objeto"])}</span>'
                          f'<h3>{e(d["titulo"])}</h3><p>{e(d["resumo"])}</p><p>Simulador: {e(a["sim_nome"])}</p>'
                          '<div class="prog"><span class="txt">Não iniciada</span><div class="trilho"><i></i></div></div></a>')
            else:
                cards += f'<div class="aula-card falta"><span class="num">Aula {a["n"]} · {e(a["objeto"])}</span><h3>Em produção</h3><p>Simulador: {e(a["sim_nome"])}</p></div>'
        c.append(f'<section class="lab" style="--lab:{lab["cor"]}"><h2>{e(lab["nome"])}</h2><p class="sub">{e(lab["lema"])}</p><div class="aulas">{cards}</div></section>')
    c.append('<section class="lab"><h2>Para o professor</h2><p class="sub">Cada aula tem uma página "Material do professor" (link no alto da aula), pronta para imprimir: objetivos, '
             'tutorial da experimentação, gabarito comentado, erros comuns, rubrica de competências e a transcrição da narração. '
             'A visão geral do projeto está em <a href="ESTRUTURA DO PROJETO.html">Estrutura do projeto</a>.</p></section>')
    c.append(f'</main><footer class="rodape">HEDU LAB · Menos barreiras. Mais experimentação. Mais aprendizagem.<br>{ATRIB}<br>'
             'As respostas ficam guardadas apenas neste aparelho. O simulador precisa de internet; o restante funciona sem conexão.</footer>')
    return pagina("HEDU LAB · Laboratórios Digitais de Aprendizagem", "".join(c))


# ------------------------------------------------------------------ principal
def main():
    rec = os.path.join(RAIZ, "recursos")
    os.makedirs(os.path.join(rec, "fontes"), exist_ok=True)
    os.makedirs(os.path.join(RAIZ, "aulas"), exist_ok=True)
    for f in ("hedu.css", "hedu.js"):
        shutil.copyfile(os.path.join(FONTE, "app", f), os.path.join(rec, f))
    fontes = os.path.join(FONTE, "app", "fontes")
    for f in os.listdir(fontes):
        shutil.copyfile(os.path.join(fontes, f), os.path.join(rec, "fontes", f))
    prontas = {}
    n_audio = n_trechos = n_video = 0
    for lab, n, a in comum.aulas():
        prontas[(lab["id"], n)] = a
        arq = nome_arq(lab["id"], n)
        open(os.path.join(RAIZ, "aulas", arq + ".html"), "w", encoding="utf8", newline="\n").write(pagina_aula(lab, n, a))
        open(os.path.join(RAIZ, "aulas", arq + "-professor.html"), "w", encoding="utf8", newline="\n").write(pagina_professor(lab, n, a))
        for nome, _e, _t in comum.trechos(a):
            n_trechos += 1
            n_audio += os.path.exists(os.path.join(RAIZ, "audios", a["id"], nome + ".mp3"))
        n_video += os.path.exists(os.path.join(RAIZ, "videos", a["id"] + ".mp4"))
    open(os.path.join(RAIZ, "ABRIR HEDU LAB.html"), "w", encoding="utf8", newline="\n").write(pagina_inicial(prontas))
    try:
        import estrutura
        open(os.path.join(RAIZ, "ESTRUTURA DO PROJETO.html"), "w", encoding="utf8", newline="\n").write(
            estrutura.montar(pagina, e, M, ROTA, prontas, BNCC, ESTADO_AUDIO, dict(audio=n_audio, trechos=n_trechos, video=n_video), ATRIB, ATRIB_EN))
    except ImportError:
        pass
    try:
        import catalogo
        open(os.path.join(RAIZ, "TODOS OS CONTEUDOS.html"), "w", encoding="utf8", newline="\n").write(
            catalogo.montar(pagina, e, M, prontas, RAIZ, nome_arq, comum.trechos, ATRIB_EN))
    except ImportError:
        pass
    try:
        import projeto
        open(os.path.join(RAIZ, "PROJETO DE ENTREGA.html"), "w", encoding="utf8", newline="\n").write(
            projeto.montar(pagina, e, dict(aulas=len(prontas), audio=n_audio, trechos=n_trechos, video=n_video), ATRIB_EN))
    except ImportError:
        pass
    print(f"Site montado: {len(prontas)} aula(s), {n_audio} de {n_trechos} trechos com áudio, {n_video} vídeo(s) de demonstração.")
    print("Abra:", os.path.join(RAIZ, "ABRIR HEDU LAB.html"))


if __name__ == "__main__":
    main()
