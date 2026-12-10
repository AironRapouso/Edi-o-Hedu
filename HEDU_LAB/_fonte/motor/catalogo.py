# Página "TODOS OS CONTEUDOS": catálogo de tudo o que foi produzido (aula, material do professor, vídeo, áudios),
# laboratório por laboratório, e a conferência com os requisitos da conversa de origem. Chamado por montar.py.
import json
import os


def montar(pagina, e, M, prontas, RAIZ, nome_arq, trechos, ATRIB_EN):
    try:
        ev = json.load(open(os.path.join(RAIZ, "videos", "_estado.json"), encoding="utf8"))
    except Exception:
        ev = {}

    def est(tipo, txt):
        return f'<span class="estado {tipo}">{e(txt)}</span>'

    def tempo(s):
        return f"{int(s) // 60} min {int(s) % 60:02d} s" if s else ""

    n_aulas = len(prontas)
    n_video = sum(os.path.exists(os.path.join(RAIZ, "videos", a["id"] + ".mp4")) for a in prontas.values())
    n_audio = sum(os.path.exists(os.path.join(RAIZ, "audios", a["id"], t[0] + ".mp3")) for a in prontas.values() for t in trechos(a))
    seg_v = sum(v.get("seg", 0) for v in ev.values())
    c = ['<header class="topo"><a class="marca" href="ABRIR HEDU LAB.html">HEDU LAB</a><span class="onde">Todos os conteúdos</span>'
         '<span class="dir nao-imprime"><a href="ABRIR HEDU LAB.html">Abrir as aulas</a><a href="PROJETO DE ENTREGA.html">Projeto de entrega</a><a href="ESTRUTURA DO PROJETO.html">Estrutura do projeto</a>'
         '<a href="#" onclick="window.print();return false">Imprimir</a></span></header>',
         '<main class="pagina doc">',
         '<div class="cabeca"><span class="rotulo">Catálogo da entrega</span><h1>Todos os conteúdos do HEDU LAB</h1>'
         f'<p class="sub" style="margin:0">{n_aulas} aulas com simulador, {n_video} vídeos de demonstração ({seg_v // 60} minutos no total) '
         f'e {n_audio} trechos narrados. Cada linha abre a aula do aluno, o material do professor e o vídeo.</p></div>',
         '<h2>Onde está cada coisa na pasta</h2><div class="tabela-wrap"><table><tr><th>Pasta ou arquivo</th><th>O que tem</th></tr>'
         '<tr><td>ABRIR HEDU LAB.html</td><td>Entrada do aluno: os 6 laboratórios e as 36 aulas.</td></tr>'
         '<tr><td>aulas/</td><td>Uma página por aula e uma página de material do professor por aula (72 páginas).</td></tr>'
         '<tr><td>videos/</td><td>Um vídeo por aula: o simulador sendo usado, com narração.</td></tr>'
         '<tr><td>audios/</td><td>Nove trechos narrados por aula, um para cada momento da rota.</td></tr>'
         '<tr><td>PROJETO DE ENTREGA.html</td><td>O plano para entregar o produto completo: etapas, responsáveis, critérios de aceite e riscos.</td></tr>'
         '<tr><td>ESTRUTURA DO PROJETO.html</td><td>Matriz, rota de 50 minutos, BNCC conferida, voz e licença do PhET.</td></tr>'
         '<tr><td>_fonte/</td><td>Textos das aulas, roteiros dos vídeos e os programas que geram tudo.</td></tr></table></div>']
    for lab in M["labs"]:
        c.append(f'<h2 style="border-left:4px solid {lab.get("cor", "#4285F4")};padding-left:12px">{e(lab["nome"])}</h2>'
                 '<div class="tabela-wrap"><table><tr><th>Aula</th><th>Tema e pergunta da aula</th><th>Simulador (tela)</th><th>BNCC</th><th>Abrir</th></tr>')
        for (lid, n), a in sorted(prontas.items(), key=lambda kv: kv[0][1]):
            if lid != lab["id"]:
                continue
            arq = nome_arq(lid, n)
            sim = a["sim"]
            v = os.path.exists(os.path.join(RAIZ, "videos", a["id"] + ".mp4"))
            links = [f'<a href="aulas/{arq}.html">Aula</a>', f'<a href="aulas/{arq}-professor.html">Professor</a>']
            if v:
                links.append(f'<a href="videos/{a["id"]}.mp4">Vídeo ({tempo(ev.get(a["id"], {}).get("seg", 0))})</a>')
            c.append(f'<tr><td>{n:02d}</td><td><strong>{e(a["titulo"])}</strong><br>{e(a["objeto"])}</td>'
                     f'<td>{e(sim["nome"])}<br><span style="opacity:.7">{e(sim.get("tela", ""))}</span></td>'
                     f'<td>{e(", ".join(a["bncc"]))}</td><td>{"<br>".join(links)}</td></tr>')
        c.append('</table></div>')
    req = [
        ("6 laboratórios com 6 aulas cada (Fase 1: 36 aulas)", "ok", "atende", "36 aulas, uma por tema da matriz proposta."),
        ("Rota padronizada de 50 minutos em 7 etapas", "ok", "atende", "Problematização 3, Fundamentação 7, Hipóteses 5, Experimentação 15, Desafio 10, Avaliação 7, Síntese 3."),
        ("Seis aulas-piloto com o roteiro proposto", "ok", "atende", "Mesmo título, mesma linha de experimentação, desafio e evidência; conferidas na revisão."),
        ("Fundamentação pedagógica na BNCC", "ok", "atende", "Códigos conferidos com o texto oficial e ajustados em 12 aulas: 32 aulas com habilidade que combina; em 4 a BNCC não tem habilidade mais específica."),
        ("Conteúdo teórico", "ok", "atende", "Três blocos de fundamentação por aula, com glossário."),
        ("Áudio narrado em português brasileiro", "ok", "atende", "Todas as etapas narradas (voz Thalita)."),
        ("Simulação interativa", "ok", "atende", "Simulador PhET real embutido na etapa de experimentação, na tela certa."),
        ("Tutorial de experimentação", "ok", "atende", "Passos conferidos no simulador real, mais um vídeo de demonstração por aula (além do que foi pedido)."),
        ("Atividades práticas", "ok", "atende", "Hipóteses, tabela de registro, desafio com situação-problema e tarefa para casa."),
        ("Banco de questões comentadas", "ok", "atende", "5 questões por aula (180 no total), todas com comentário imediato."),
        ("Avaliação por competências (STAR)", "ok", "atende", "Registro STAR, rubrica do professor e mapa de competências calculado pelas evidências da aula. Para a análise por inteligência artificial, a aula gera o registro pronto para colar em um assistente."),
        ("Material de apoio ao professor", "ok", "atende", "Uma página por aula: antes, durante, erros comuns, adaptações, rubrica e gabaritos."),
        ("Transcrição do áudio para acessibilidade", "ok", "atende", "Texto de cada narração disponível junto do áudio."),
        ("Licenciamento do PhET", "dono", "depende do dono", "Atribuição visível em todas as páginas e vídeos; o uso comercial exige licença da Universidade do Colorado."),
        ("Fases 2 e 3 (180 e 360 aulas)", "dono", "fora desta entrega", "Metas futuras da proposta; a estrutura de produção já serve para elas."),
    ]
    c.append('<h2>Confere com o que a conversa de origem pediu?</h2><div class="tabela-wrap"><table><tr><th>Requisito</th><th>Situação</th><th>Como foi atendido</th></tr>'
             + "".join(f'<tr><td>{e(a)}</td><td>{est(t, s)}</td><td>{e(o)}</td></tr>' for a, t, s, o in req) + '</table></div>')
    c.append(f'<p class="sub" style="margin-top:28px;font-size:.85rem">{e(ATRIB_EN)}</p></main>')
    return pagina("Todos os conteúdos | HEDU LAB", "".join(c), scripts=False)
