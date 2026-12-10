# Página "PROJETO DE ENTREGA": o plano para entregar o HEDU LAB completo. Chamado por montar.py.


def montar(pagina, e, cont, ATRIB_EN):
    def est(tipo, txt):
        return f'<span class="estado {tipo}">{e(txt)}</span>'

    def tabela(cab, linhas):
        return ('<div class="tabela-wrap"><table><tr>' + "".join(f'<th>{e(x)}</th>' for x in cab) + '</tr>'
                + "".join('<tr>' + "".join(f'<td>{x}</td>' for x in l) + '</tr>' for l in linhas) + '</table></div>')

    OK, DONO, PROP = est("ok", "pronto"), est("dono", "depende do dono"), est("parte", "proposta")
    c = ['<header class="topo"><a class="marca" href="ABRIR HEDU LAB.html">HEDU LAB</a><span class="onde">Projeto de entrega</span>'
         '<span class="dir nao-imprime"><a href="ABRIR HEDU LAB.html">Abrir as aulas</a><a href="TODOS OS CONTEUDOS.html">Todos os conteúdos</a>'
         '<a href="#" onclick="window.print();return false">Imprimir</a></span></header><main class="pagina doc">',
         '<div class="cabeca"><span class="rotulo">Plano de entrega</span><h1>Projeto de entrega do HEDU LAB</h1>'
         '<p class="sub" style="margin:0">O que já está pronto, o que foi corrigido para bater com a proposta de origem e o caminho, etapa por etapa, '
         'para o produto chegar completo às escolas.</p></div>']

    c.append('<h2>1. Objetivo e escopo</h2><p>Entregar a Fase 1 do HEDU LAB: 36 aulas de 50 minutos, em 6 laboratórios, para estudantes do Ensino Médio de escolas públicas e privadas, '
             'com experimentação em simulador, narração, avaliação por competências e material do professor. As Fases 2 e 3 (180 e 360 aulas) entram como continuação planejada, não como parte desta entrega.</p>')

    c.append('<h2>2. O que está pronto</h2>' + tabela(["Entrega", "Quantidade", "Como foi conferido"], [
        ["Aulas completas", f'{cont["aulas"]} de 36', "Conferidor automático e revisão independente, com os passos refeitos no simulador real."],
        ["Páginas do aluno e do professor", "72", "Teste de ponta a ponta das 36 aulas, em computador e celular."],
        ["Narração de todas as etapas", f'{cont["audio"]} de {cont["trechos"]} trechos', "Duração de cada áudio comparada com o tamanho do texto."],
        ["Vídeos de demonstração do simulador", f'{cont["video"]} de 36', "Som do início ao fim em todos; quadros conferidos por amostragem."],
        ["Questões comentadas", "180", "Gabaritos refeitos na revisão."],
        ["Documentos", "4", "Leia-me, Estrutura do projeto, Todos os conteúdos e este Projeto de entrega."]]))

    c.append('<h2>3. Correções desta revisão</h2><p>Três pontos não batiam por inteiro com a proposta de origem. Dois foram corrigidos; o terceiro não tem correção possível dentro do texto oficial.</p>'
             + tabela(["Ponto", "Como estava", "Como ficou", "Situação"], [
                 ["Códigos da BNCC", "20 aulas com código que combinava, 15 em parte e 1 que não combinava.",
                  "12 aulas passaram a usar a habilidade que combina com o texto oficial; o código original ficou como complementar quando combinava em parte.", est("ok", "corrigido")],
                 ["BNCC sem habilidade específica", "4 aulas (Física 1, Matemática 4, Química 1 e Biologia 2) usam código que combina só em parte.",
                  "Mantido: a BNCC do Ensino Médio não tem habilidade mais específica para esses temas. A justificativa está no material do professor.", est("parte", "sem correção possível")],
                 ["Avaliação por competências", "Registro STAR e rubrica, sem identificação das competências.",
                  "Cada aula mostra um mapa de 7 competências calculado pelas evidências registradas, que também sai no registro em PDF. Um botão copia o registro, com a rubrica, pronto para análise em um assistente de inteligência artificial.", est("ok", "corrigido")]]))

    c.append('<h2>4. Etapas até a entrega completa</h2>' + tabela(["Etapa", "O que fazer", "Responsável", "Situação"], [
        ["1. Conferência do dono", "Abrir as 6 aulas-piloto do começo ao fim e ouvir pelo menos um vídeo por laboratório. Anotar o que mudar.", "HEDU", DONO],
        ["2. Licença do PhET", "Pedir a licença comercial à Universidade do Colorado, pelo contato indicado na página de licenciamento do PhET, descrevendo o uso (seção 6). Sem ela, o uso fica restrito a fins não comerciais.", "HEDU", DONO],
        ["3. Publicação", "Escolher a forma de entrega (seção 5) e publicar. A pasta já funciona aberta direto do disco.", "HEDU, com apoio técnico", DONO],
        ["4. Piloto em sala", "Aplicar as 6 aulas-piloto em turmas reais e recolher os registros em PDF (seção 7).", "HEDU e escola parceira", PROP],
        ["5. Ajustes pós-piloto", "Corrigir textos e passos apontados por professores e alunos; regravar só os áudios e vídeos afetados.", "Produção", PROP],
        ["6. Entrega da Fase 1", "Pasta final, com licença resolvida e ajustes do piloto, liberada para as escolas.", "HEDU", PROP],
        ["7. Fases 2 e 3", "Produzir as próximas aulas com a mesma linha de produção (seção 8).", "Produção", PROP]]))

    c.append('<h2>5. Formas de publicação</h2>' + tabela(["Forma", "Como funciona", "Quando usar"], [
        ["Pasta compactada", "Enviar a pasta HEDU_LAB; a escola abre ABRIR HEDU LAB.html. As respostas ficam no aparelho do aluno.", "Piloto e escolas com pouca estrutura."],
        ["Site estático", "Hospedar a pasta como está em qualquer servidor de arquivos. Não precisa de banco de dados.", "Acesso por link, em vários aparelhos."],
        ["Ambiente virtual da HEDU", "Incorporar as páginas à plataforma e guardar os registros na conta do aluno. Exige desenvolvimento de integração.", "Produto final, com acompanhamento por turma."]])
             + '<p class="sub">Em qualquer forma, o simulador é carregado do site do PhET e precisa de internet; textos, áudios e vídeos funcionam sem conexão. A pasta completa tem cerca de 270 MB.</p>')

    c.append('<h2>6. Licença do PhET</h2><p>As simulações são distribuídas sob CC BY-NC 4.0: uso educacional não comercial é livre, com atribuição, que já aparece em todas as páginas e vídeos. '
             'Vender o HEDU LAB ou incluí-lo em produto pago exige licença comercial. O pedido deve informar:</p>'
             '<ul><li>quem é a HEDU e o público atendido (Ensino Médio, escolas públicas e privadas);</li>'
             '<li>as 32 simulações usadas e como aparecem (incorporadas na página da aula e mostradas em vídeos de demonstração narrados);</li>'
             '<li>o modelo de cobrança pretendido e a estimativa de escolas e alunos;</li>'
             '<li>que as simulações não são alteradas nem redistribuídas: são carregadas do site do PhET.</li></ul>'
             '<p class="sub">Este resumo não substitui a leitura da licença nem orientação jurídica.</p>')

    c.append('<h2>7. Piloto em sala (proposta)</h2>' + tabela(["Item", "Proposta"], [
        ["Aulas", "As 6 aulas-piloto, uma por laboratório."],
        ["Turmas", "Pelo menos duas turmas por aula, de preferência uma de escola pública e uma de escola privada."],
        ["Evidências", "Registro de aprendizagem em PDF de cada aluno, com o mapa de competências, e a rubrica preenchida pelo professor."],
        ["O que observar", "Se a aula cabe em 50 minutos, em que passo os alunos travam, se o simulador abre nos aparelhos da escola e se o vídeo ajuda."],
        ["Critério de sucesso", "A maioria dos alunos conclui as 7 etapas no tempo e o professor consegue avaliar pela rubrica sem ajuda externa."]]))

    c.append('<h2>8. Linha de produção para as Fases 2 e 3</h2><p>A Fase 1 deixou pronta uma linha de produção que se repete para cada aula nova:</p>'
             '<ol><li>escolher o tema, a habilidade da BNCC e o simulador, e incluir a aula na matriz;</li>'
             '<li>escrever a aula no formato da especificação e passar no conferidor automático;</li>'
             '<li>revisão independente, refazendo contas, gabaritos e passos no simulador real;</li>'
             '<li>narrar os nove trechos;</li>'
             '<li>escrever e ensaiar o roteiro do vídeo de demonstração, e gravar;</li>'
             '<li>remontar o site e rodar o teste de ponta a ponta.</li></ol>'
             '<p class="sub">Os programas de cada passo estão em _fonte/motor; o passo a passo está em _fonte/CONTINUAR.md. As metas de 180 e 360 aulas são da proposta de origem; '
             'o ritmo de produção deve ser definido depois do piloto.</p>')

    c.append('<h2>9. Critérios de aceite da Fase 1</h2>' + tabela(["Critério", "Situação"], [
        ["36 aulas com as 7 etapas e os tempos da rota de 50 minutos", OK],
        ["Cada aula com teoria, áudio, simulação, tutorial, atividades, 5 questões comentadas, STAR, material do professor e transcrição", OK],
        ["Seis aulas-piloto fiéis ao roteiro de origem", OK],
        ["Habilidade da BNCC conferida com o texto oficial em todas as aulas", OK],
        ["Mapa de competências e registro para análise por inteligência artificial", OK],
        ["Site abre do disco, em computador e celular, sem falhas no teste", OK],
        ["Atribuição do PhET visível em páginas e vídeos", OK],
        ["Aprovação da voz e dos vídeos por quem ouve", DONO],
        ["Licença comercial do PhET", DONO],
        ["Validação em sala de aula", PROP]]))

    c.append('<h2>10. Riscos</h2>' + tabela(["Risco", "Efeito", "O que fazer"], [
        ["Licença do PhET negada ou cara", "O produto não pode ser vendido com os simuladores.", "Usar em modelo não comercial ou negociar; os textos, áudios e a rota pertencem à HEDU e continuam válidos."],
        ["O PhET mudar um simulador", "Passos e vídeos de uma aula deixam de bater com a tela.", "Refazer a revisão e a gravação só daquela aula; os roteiros de vídeo estão guardados."],
        ["Escola sem internet estável", "O simulador não carrega.", "O vídeo de demonstração e os textos funcionam sem conexão e permitem conduzir a aula."],
        ["Respostas guardadas só no aparelho", "O aluno perde o registro se trocar de aparelho.", "Gerar o PDF no fim da aula; a guarda em conta depende da integração com a plataforma."]]))
    c.append(f'<p class="sub" style="margin-top:28px;font-size:.85rem">{e(ATRIB_EN)}</p></main>')
    return pagina("Projeto de entrega | HEDU LAB", "".join(c), scripts=False)
