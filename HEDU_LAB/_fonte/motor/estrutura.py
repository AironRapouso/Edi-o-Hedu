# Página "ESTRUTURA DO PROJETO": tudo o que a conversa com o ChatGPT propôs, organizado, com o estado de cada item.
# Chamado por montar.py.


def montar(pagina, e, M, ROTA, prontas, BNCC, estado_audio, cont, ATRIB, ATRIB_EN):
    def est(tipo, txt):
        return f'<span class="estado {tipo}">{e(txt)}</span>'

    total = sum(len(l["aulas"]) for l in M["labs"])
    n_prontas = len(prontas)
    motores = {v.get("motor") for v in estado_audio.values()}
    voz_def = motores == {"gemini"}
    c = ['<header class="topo"><a class="marca" href="ABRIR HEDU LAB.html">HEDU LAB</a><span class="onde">Estrutura do projeto</span>'
         '<span class="dir nao-imprime"><a href="ABRIR HEDU LAB.html">Abrir as aulas</a><a href="#" onclick="window.print();return false">Imprimir</a></span></header>',
         '<main class="pagina doc">',
         '<div class="cabeca"><span class="rotulo">Documento de estrutura</span><h1>HEDU LAB: Laboratórios Digitais de Aprendizagem</h1>'
         '<p class="sub" style="margin:0">Da teoria à experimentação científica. Tudo o que foi proposto na conversa de origem, organizado, com o que já está pronto e o que depende do dono do projeto.</p></div>']

    # resumo do estado
    c.append('<h2>Situação em uma olhada</h2><div class="tabela-wrap"><table><tr><th>Item</th><th>Situação</th><th>Observação</th></tr>'
             f'<tr><td>36 aulas da Fase 1 (conteúdo completo)</td><td>{est("ok" if n_prontas == total else "parte", f"{n_prontas} de {total} prontas")}</td><td>Escritas, validadas pelo conferidor automático e revisadas por um segundo revisor, aula por aula.</td></tr>'
             f'<tr><td>Site das aulas (abre do disco)</td><td>{est("ok", "pronto")}</td><td>Página inicial, uma página por aula e um material do professor por aula.</td></tr>'
             f'<tr><td>Narração de todas as etapas</td><td>{est("ok" if cont["audio"] == cont["trechos"] else "parte", str(cont["audio"]) + " de " + str(cont["trechos"]) + " trechos")}</td><td>'
             + ("Gravada com a voz definitiva (Zubenelgenubi, Google)." if voz_def else "Gravada com a voz Thalita (Microsoft), escolhida pelo dono. A voz do Google é opcional e depende da chave.") + '</td></tr>'
             f'<tr><td>Vídeo de demonstração do simulador em cada aula</td><td>{est("ok" if cont["video"] == total else "parte", str(cont["video"]) + " de " + str(total) + " vídeos")}</td><td>Gravação real do simulador sendo operado, com narração. Não são slides.</td></tr>'
             f'<tr><td>Voz definitiva (a mesma do Short)</td><td>{est("ok", "gravada") if voz_def else est("dono", "depende do dono")}</td><td>Criar a chave gratuita do Google e rodar "GERAR VOZ DO GOOGLE.bat".</td></tr>'
             f'<tr><td>Licença comercial do PhET</td><td>{est("dono", "depende do dono")}</td><td>Obrigatória antes de vender ou incluir em produto pago. Ver a seção de licença.</td></tr>'
             f'<tr><td>Códigos da BNCC</td><td>{est("ok", "conferidos e ajustados")}</td><td>Conferidos com o texto oficial; 12 aulas receberam o código que combina. Em 4 aulas a BNCC não tem habilidade mais específica. Ver a seção da BNCC.</td></tr>'
             '</table></div>')

    c.append('<h2>1. O projeto e o posicionamento</h2>'
             '<p>A plataforma de partida é a PhET Interactive Simulations, da Universidade do Colorado Boulder, criada a partir de uma iniciativa do Nobel de Física Carl Wieman. '
             'A conversa de origem registra mais de 1,8 bilhão de utilizações e cerca de 176 simuladores. O HEDU LAB não parte do zero: parte desse patrimônio e acrescenta o que falta para a escola brasileira.</p>'
             '<ul><li><b>O que a HEDU acrescenta:</b> curadoria curricular brasileira, arquitetura pedagógica, rotas de aprendizagem, contextualização, narração em português e avaliação por competências. '
             'Cada simulação passa a ter intenção pedagógica; o estudante não fica sozinho diante de uma biblioteca de simuladores.</li>'
             '<li><b>Para quem:</b> estudantes do Ensino Médio de escolas públicas e privadas, inclusive em municípios com pouca infraestrutura de laboratório.</li>'
             '<li><b>Posicionamento:</b> não é apenas reforço escolar. É uma solução de experimentação científica mediada por tecnologia, que complementa os laboratórios físicos.</li>'
             '<li><b>Filosofia:</b> fazer mais com menos, aproveitando tecnologia científica que já existe e somando inteligência pedagógica.</li>'
             '<li><b>Assinatura:</b> Menos barreiras. Mais experimentação. Mais aprendizagem.</li></ul>'
             '<p><b>Arquitetura pedagógica proposta:</b> competências e habilidades da BNCC; unidades temáticas e objetos de conhecimento; curadoria dos simuladores; rotas de aprendizagem HEDU; áudio, teoria, experimentação e desafios; avaliação e evidências de aprendizagem.</p>')

    c.append('<h2>2. Os seis laboratórios</h2><div class="tabela-wrap"><table><tr><th>Laboratório</th><th>Foco</th><th>Aulas</th></tr>'
             + "".join(f'<tr><td>{e(l["nome"])}</td><td>{e(l["lema"])}</td><td>{sum(1 for a in l["aulas"] if (l["id"], a["n"]) in prontas)} de {len(l["aulas"])} prontas</td></tr>' for l in M["labs"])
             + '</table></div><p class="sub">Na BNCC, Estatística faz parte de Matemática, e Terra e Espaço é tratado de forma interdisciplinar em Ciências da Natureza.</p>')

    c.append('<h2>3. Matriz das 36 aulas</h2><p class="sub">As seis aulas-piloto da conversa de origem estão marcadas. O título é o que aparece para o aluno.</p>')
    for l in M["labs"]:
        linhas = ""
        for a in l["aulas"]:
            d = prontas.get((l["id"], a["n"]))
            tit = e(d["titulo"]) if d else "em produção"
            link = f'<a href="aulas/{l["id"]}-{a["n"]:02d}.html">{tit}</a>' if d else tit
            linhas += (f'<tr><td>{a["n"]:02d}</td><td>{e(a["objeto"])}</td><td>{e(a["sim_nome"])}</td><td>{e(", ".join(a["bncc"]))}</td>'
                       f'<td>{link}{" " + est("ok", "piloto") if a.get("piloto") else ""}</td></tr>')
        c.append(f'<h3>{e(l["nome"])}</h3><div class="tabela-wrap"><table><tr><th>Aula</th><th>Objeto de conhecimento</th><th>Simulador PhET</th><th>BNCC</th><th>Título</th></tr>{linhas}</table></div>')

    c.append('<h2>4. A rota de aprendizagem de 50 minutos</h2><p>Todas as aulas têm a mesma arquitetura, o que permite produzir em escala sem perder qualidade.</p>'
             '<div class="tabela-wrap"><table><tr><th>Etapa</th><th>Tempo</th><th>Proposta</th><th>Como ficou na aula</th></tr>'
             + "".join(f'<tr><td>{i}. {e(r["nome"])}</td><td>{r["min"]} min</td><td>{e(r["desc"])}</td><td>{e(x)}</td></tr>' for i, (r, x) in enumerate(zip(ROTA, [
                 "Narração de abertura com uma cena do cotidiano, a pergunta que guia a aula e três exemplos reais.",
                 "Três blocos narrados, cada um com resumo, fórmula, exemplo resolvido e um \"pare e pense\" com resposta revelada ao clicar.",
                 "Três previsões que o aluno marca antes de abrir o simulador e que voltam na síntese.",
                 "Vídeo de demonstração, simulador PhET embutido ao lado dos passos (faça, observe, registre) e tabela de registro.",
                 "Situação-problema brasileira; a resposta comentada só abre depois que o aluno escreve a dele.",
                 "Cinco questões com correção e comentário imediatos e nota.",
                 "Ideias centrais, comparação das hipóteses com os registros, registro STAR e \"Registro de aprendizagem\" em PDF."]), 1))
             + '<tr><th>Total</th><th>50 min</th><th></th><th></th></tr></table></div>')

    c.append('<h2>5. O que cada aula contém</h2><div class="tabela-wrap"><table><tr><th>Item proposto</th><th>Situação</th><th>Onde está</th></tr>'
             + "".join(f'<tr><td>{e(a)}</td><td>{b}</td><td>{e(d)}</td></tr>' for a, b, d in [
                 ("Fundamentação pedagógica na BNCC", est("ok", "pronto"), "Código e texto oficial no material do professor; ver a conferência na seção 9."),
                 ("Conteúdo teórico", est("ok", "pronto"), "Etapa Fundamentação teórica."),
                 ("Áudio narrado em português brasileiro", est("ok", "pronto") if cont["audio"] == cont["trechos"] else est("parte", "parcial"), "Tocador em todas as etapas; voz provisória até a chave do Google."),
                 ("Simulação interativa", est("ok", "pronto"), "Simulador oficial do PhET embutido na etapa Experimentação (precisa de internet)."),
                 ("Tutorial de experimentação", est("ok", "pronto") if cont["video"] == total else est("parte", "parcial"), "Vídeo de demonstração gravado no simulador e passos escritos."),
                 ("Atividades práticas", est("ok", "pronto"), "Passos com registro, tabela e desafio."),
                 ("Banco de questões comentadas", est("ok", "pronto"), "Cinco questões por aula (180 no total), com gabarito comentado."),
                 ("Avaliação por competências", est("ok", "pronto"), "Registro STAR, mapa de competências por evidências e rubrica no material do professor."),
                 ("Material de apoio ao professor", est("ok", "pronto"), "Página \"Material do professor\" de cada aula, pronta para imprimir."),
                 ("Transcrição do áudio para acessibilidade", est("ok", "pronto"), "Botão Transcrição em cada tocador e texto completo no material do professor.")])
             + '</table></div>')

    c.append('<h2>6. Avaliação por competências e registro STAR</h2><p>A proposta é avaliar o que o estudante conseguiu aprender e demonstrar, e não apenas se assistiu à aula. '
             'O registro segue a metodologia STAR, já usada no ecossistema da HEDU.</p>'
             '<div class="tabela-wrap"><table><tr><th>Etapa</th><th>Registro do aluno</th></tr><tr><td>Situação</td><td>Qual era o fenômeno investigado?</td></tr><tr><td>Tarefa</td><td>Qual problema precisava resolver?</td></tr>'
             '<tr><td>Ação</td><td>Quais experiências realizou?</td></tr><tr><td>Resultado</td><td>O que os dados demonstraram?</td></tr><tr><td>Aprendizado</td><td>Que conhecimento construiu?</td></tr></table></div>'
             '<p><b>Competências mapeadas:</b> raciocínio lógico e científico; formulação de hipóteses; resolução de problemas; interpretação de dados; pensamento crítico; argumentação científica; autonomia na aprendizagem.</p>'
             f'<p>{est("ok", "pronto")} Em cada aula as perguntas STAR foram adaptadas ao tema; o aluno gera o "Registro de aprendizagem" (PDF) com hipóteses, registros, desafio, nota e STAR; o professor tem uma rubrica com três critérios e três níveis.</p>'
             f'<p>{est("dono", "depende do dono")} Cada aula calcula um mapa de competências a partir das evidências registradas e gera o registro pronto para ser colado em um assistente de inteligência artificial, com a rubrica. A análise automática dentro do ambiente virtual da HEDU depende de integração com a plataforma e de uma chave de serviço; ver o Projeto de entrega.</p>')

    c.append('<h2>7. Fases de produção</h2><div class="tabela-wrap"><table><tr><th>Fase</th><th>Meta</th><th>Carga</th><th>Situação</th></tr>'
             f'<tr><td>Fase 1: Validação (piloto)</td><td>36 aulas</td><td>30 horas de aprendizagem</td><td>{est("ok" if n_prontas == total else "parte", f"{n_prontas} de {total} aulas")}</td></tr>'
             f'<tr><td>Fase 2: Expansão</td><td>180 aulas</td><td>150 horas</td><td>{est("dono", "meta futura")}</td></tr>'
             f'<tr><td>Fase 3: Consolidação</td><td>360 aulas</td><td>300 horas</td><td>{est("dono", "meta futura")}</td></tr></table></div>'
             '<p class="sub">Os números das fases 2 e 3 são metas de produção, não aulas existentes. A estrutura desta entrega (arquivo de aula, conferidor, gerador do site, narração e gravador de demonstrações) foi feita para repetir o processo nas próximas fases.</p>')

    c.append('<h2>8. A voz da narração</h2>'
             '<p>O narrador do Short de referência foi comparado, pelo timbre, com as 30 vozes do Google AI Studio (Gemini TTS). A voz é a <b>Zubenelgenubi</b> (estilo "Casual"), primeira colocada com folga em dois conjuntos de amostras oficiais. '
             'O ritmo medido no Short é de 3,1 palavras por segundo, em tom casual e curioso, com perguntas ao ouvinte. As narrações das aulas foram escritas nesse tom.</p>'
             f'<ul><li>{est("ok", "pronto")} Programa de narração com dois motores (<code>_fonte/motor/narrar_aulas.py</code>): Google (Zubenelgenubi) e Microsoft (pt-BR-ThalitaMultilingualNeural).</li>'
             + (f'<li>{est("ok", "pronto")} Áudios e vídeos gravados com a voz definitiva.</li>' if voz_def else
                f'<li>{est("ok", "pronto")} Áudios e vídeos desta entrega gravados com a voz Thalita, escolhida pelo dono entre amostras.</li>'
                f'<li>{est("dono", "depende do dono")} Voz definitiva: criar a chave gratuita em https://aistudio.google.com/apikey e dar dois cliques em "GERAR VOZ DO GOOGLE.bat". O programa regrava tudo, para ao bater no limite diário gratuito e continua no dia seguinte de onde parou.</li>')
             + f'<li>{est("nao", "não testado")} O motor do Google foi escrito conforme a documentação, mas nunca foi executado com uma chave real. Pode precisar de ajuste na primeira execução.</li></ul>')

    c.append('<h2>9. Conferência dos códigos da BNCC</h2>')
    if BNCC:
        cont_v = {}
        for a in BNCC["aulas"]:
            cont_v[a["veredito"]] = cont_v.get(a["veredito"], 0) + 1
        nomes = {l["id"]: l["nome"] for l in M["labs"]}
        c.append(f'<p>Os códigos vieram da conversa com o ChatGPT, que já avisava que a associação precisaria ser validada. Cada um foi conferido com o texto oficial: {e(BNCC["fonte"]["documento"])} '
                 f'(<a href="{e(BNCC["fonte"]["url"])}">{e(BNCC["fonte"]["url"])}</a>, baixado em 04/12/2026). O texto das habilidades abaixo é o do documento oficial, sem reescrita.</p>'
                 f'<p><b>Resultado:</b> {cont_v.get("combina", 0)} combinam, {cont_v.get("combina em parte", 0)} combinam em parte e {cont_v.get("nao combina", 0)} não combina. '
                 'Na revisão de 10/12/2026, as 12 aulas que tinham sugestão passaram a usar o código que combina com o texto oficial; o código original ficou como complementar quando combinava em parte. Em 4 aulas a BNCC do Ensino Médio não tem habilidade mais específica, e o código original foi mantido.</p>'
                 '<div class="tabela-wrap"><table><tr><th>Aula</th><th>Código</th><th>Conferência</th><th>Justificativa</th><th>Sugestão</th></tr>')
        cls = {"combina": "ok", "combina em parte": "parte", "nao combina": "nao"}
        for a in BNCC["aulas"]:
            ma = next(x for l in M["labs"] if l["id"] == a["lab"] for x in l["aulas"] if x["n"] == a["n"])
            sug = a.get("sugestao")
            c.append(f'<tr><td>{e(nomes[a["lab"]])} {a["n"]:02d}<br><span class="sub">{e(ma["objeto"])}</span></td><td>{e(a["codigo"])}</td>'
                     f'<td>{est(cls.get(a["veredito"], "parte"), a["veredito"].replace("nao", "não"))}</td><td>{e(a["justificativa"])}</td>'
                     f'<td>{(e(sug["codigo"]) + ": " + e(sug["motivo"])) if sug else "nenhuma"}</td></tr>')
        c.append('</table></div><details><summary>Texto oficial das habilidades citadas</summary><dl>'
                 + "".join(f'<dt>{e(k)}</dt><dd>{e(v)}</dd>' for k, v in sorted(BNCC["habilidades"].items())) + '</dl>'
                 f'<p class="sub">{e(BNCC["fonte"].get("observacao", ""))}</p></details>')
    else:
        c.append(f'<p>{est("nao", "não conferido")} A conferência com o texto oficial não está disponível nesta montagem.</p>')

    c.append('<h2>10. Licença do PhET: o que a HEDU precisa fazer antes de vender</h2>'
             '<p>Os simuladores PhET são distribuídos sob a licença <b>Creative Commons Atribuição-NãoComercial 4.0 (CC BY-NC 4.0)</b>. O uso educacional não comercial é livre, com atribuição. '
             'O uso comercial (produto pago, assinatura, programa institucional vendido) exige licença comercial da Universidade do Colorado Boulder.</p>'
             '<div class="tabela-wrap"><table><tr><th>Ponto</th><th>Situação</th><th>Detalhe</th></tr>'
             f'<tr><td>Simulador usado direto do site oficial</td><td>{est("ok", "feito")}</td><td>As aulas incorporam o simulador do endereço oficial phet.colorado.edu; nenhuma cópia do simulador é distribuída na pasta entregue.</td></tr>'
             f'<tr><td>Atribuição obrigatória</td><td>{est("ok", "feito")}</td><td>Aparece junto de cada simulador, ao lado e no fim de cada vídeo, no registro do aluno e no material do professor. Logotipo PhET mantido intacto.</td></tr>'
             f'<tr><td>Vídeos de demonstração</td><td>{est("dono", "atenção")}</td><td>Os vídeos mostram a tela dos simuladores. Isso é permitido pela licença em uso não comercial e com atribuição; em produto pago, entra no mesmo pedido de licença comercial.</td></tr>'
             f'<tr><td>Licença comercial</td><td>{est("dono", "depende do dono")}</td><td>Antes de vender, cobrar assinatura ou incluir em programa institucional pago: escrever para phet-partnerships@colorado.edu, descrever o uso (aulas com simulador embutido e vídeos de demonstração) e obter a autorização por escrito.</td></tr>'
             f'<tr><td>Uso gratuito como reforço</td><td>{est("ok", "permitido")}</td><td>Enquanto o material for oferecido sem cobrança e com a atribuição, o uso está dentro da licença.</td></tr></table></div>'
             f'<p class="atrib">{e(ATRIB_EN)}.</p>'
             '<p class="sub">Este resumo não substitui a leitura da licença nem orientação jurídica. Fontes citadas na conversa de origem: catálogo de simuladores PhET, informações de licenciamento do PhET e documento oficial da BNCC.</p>')

    c.append('<h2>11. Como o material foi produzido e conferido</h2><ul>'
             '<li>Cada aula é um arquivo de dados (<code>_fonte/conteudo</code>) escrito a partir dos rótulos reais do simulador em português e de fotos das telas, para citar apenas controles que existem.</li>'
             '<li>Um conferidor automático (<code>_fonte/motor/validar.py</code>) verifica estrutura, tamanhos das narrações e formato de cada aula.</li>'
             '<li>Cada laboratório passou por uma revisão independente (contas, gabaritos, correção científica, clareza e fidelidade ao simulador).</li>'
             '<li>Os vídeos são gravados pelo programa <code>_fonte/motor/gravar_demo.py</code>, que opera o simulador de verdade seguindo um roteiro ensaiado cena a cena.</li>'
             '<li>O site é gerado por <code>_fonte/motor/montar.py</code>. O que foi e o que não foi conferido está em <code>_fonte/CONTINUAR.md</code>.</li></ul>')
    c.append(f'</main><footer class="rodape">HEDU LAB · Laboratórios Digitais de Aprendizagem · {ATRIB}</footer>')
    return pagina("Estrutura do projeto · HEDU LAB", "".join(c), scripts=False)
