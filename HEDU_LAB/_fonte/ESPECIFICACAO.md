# Como escrever uma aula do HEDU LAB

Cada aula é um arquivo JSON em `conteudo/<lab>/<NN>.json`. O padrão de qualidade e de formato é
`conteudo/fisica/02.json`: leia-o inteiro antes de escrever e copie a estrutura campo a campo
(mesmas chaves, mesmos tipos). O site e a narração são gerados a partir desses arquivos.

## Quem é o aluno e como falar com ele
- Estudante de Ensino Médio (15 a 17 anos), escola pública ou privada, usando a aula como reforço.
- A narração é lida em voz alta por um narrador jovem, casual e curioso, no estilo de um vídeo curto
  de curiosidades: fala direto com "você", faz perguntas ("Agora, pensa comigo."), frases curtas,
  liga o assunto à vida real. Nada de "Olá, alunos", "nesta aula iremos", "prezado estudante".
- Português do Brasil, simples e correto. Termo técnico sempre explicado na primeira vez, com um
  exemplo do cotidiano brasileiro. Uma ideia por frase.

## Regras do texto de narração (campos `narracao`)
- É texto para ser FALADO: sem listas, sem parênteses, sem símbolos, sem siglas soltas, sem emojis,
  sem travessão. Escreva fórmulas por extenso ("massa, vezes gravidade, vezes altura"), unidades por
  extenso ("metros por segundo"), números pequenos por extenso quando soar melhor.
- Não cite "clique no botão X" na narração da fundamentação; nomes de controles só aparecem na
  narração de hipóteses/experimentação se forem os rótulos reais.
- Tamanhos (em palavras), obrigatórios:
  - problematizacao.narracao: 170 a 230
  - cada fundamentacao.blocos[i].narracao (são exatamente 3 blocos): 120 a 170
  - hipoteses.narracao: 50 a 85
  - experimentacao.narracao: 50 a 85
  - desafio.narracao: 45 a 80
  - avaliacao.narracao: 30 a 55
  - sintese.narracao: 90 a 130
- A problematização abre com uma cena ou pergunta do cotidiano, nunca com definição, e termina
  anunciando a pergunta que guia a aula. A síntese responde a essa mesma pergunta.

## Fidelidade ao simulador (o ponto mais importante)
- O simulador de cada aula está em `matriz.json`. Os rótulos reais em português estão em
  `sims_textos/<slug>.txt` e as fotos das telas em `sims_fotos/<slug>_<n>.jpg` (n = número da tela;
  uma foto com mensagem de erro significa que essa tela não existe). OLHE AS FOTOS (ferramenta Read)
  e leia os rótulos antes de escrever a experimentação.
- Use os nomes dos controles EXATAMENTE como aparecem na tela em português (ex.: "Gráfico de setores",
  "Repor Atleta", "Manter na pista"). Não invente botões. Se não tiver certeza de que um controle
  existe naquela tela, descreva a ação pelo que se vê ("arraste o controle deslizante de massa").
- `sim.tela` = nome da tela usada (como aparece na barra inferior do simulador) e `sim.tela_numero`
  = posição dela (1 = primeira). Use UMA tela principal por aula; se precisar de outra, diga
  claramente no passo ("Troque para a tela Medições, na barra de baixo").
- Tudo o que a aula pede para observar tem de ser realmente observável naquele simulador.
- Quando duas aulas usam o mesmo simulador (Quadráticas, Plinko, Efeito Estufa, Seleção Natural),
  elas devem usar telas, controles ou perguntas diferentes e não repetir a mesma experiência.

## Conteúdo por campo
- `titulo`: uma pergunta ou frase curta e instigante (as aulas-piloto já têm título em `matriz.json`,
  campo `piloto`: use-o). `objeto`: copie de `matriz.json`. `resumo`: uma frase (até 25 palavras).
- `bncc`: copie os códigos de `matriz.json` (não acrescente outros).
- `objetivos`: 3, começando por verbo, verificáveis.
- `glossario`: 4 a 6 termos com definição de uma ou duas frases.
- `problematizacao.contexto`: 3 exemplos reais curtos (viram cartões na tela).
- `fundamentacao.blocos`: exatamente 3, em progressão (do mais simples ao que amarra tudo). Cada um:
  `titulo`, `narracao`, `resumo` (3 frases curtas), `formula` (opcional: `expressao` + `legenda`; use
  texto simples, com · para multiplicação e ² ³ para potências; omita a chave se não houver fórmula),
  `exemplo` (um caso numérico ou concreto resolvido) e `pare_e_pense` (`pergunta` + `resposta`).
- `hipoteses.perguntas`: exatamente 3 previsões que o aluno vai CONFERIR na experimentação, cada
  uma com 3 `opcoes` curtas e `conferir` (o que olhar no simulador para testar; não dê a resposta).
- `experimentacao`: `preparo` (3 a 4 ajustes iniciais), `passos` (5 ou 6; cada um com `faca`,
  `observe`, `registre` — `registre` é uma pergunta que o aluno responde por escrito) e `tabela`
  (`titulo`, `colunas` com 3 ou 4 nomes sendo a primeira o nome da linha, `linhas` com 2 a 4 rótulos).
  Os passos devem testar as 3 hipóteses e levar à ideia central por descoberta.
- `desafio`: `situacao` real brasileira, 2 ou 3 `tarefas` (uma delas com cálculo ou decisão
  justificada quando o tema permitir), `dica` que não entrega a resposta, `resposta_esperada` completa.
- `avaliacao.questoes`: exatamente 5, 4 alternativas cada, `correta` = índice (0 a 3) — varie a
  posição da correta —, `comentario` que explica o raciocínio (e por que o erro mais comum é erro),
  `nivel` em: lembrar, compreender, aplicar, analisar (pelo menos 2 de aplicar/analisar). Alternativas
  erradas devem ser erros plausíveis de aluno, não absurdos. Confira TODAS as contas duas vezes.
- `sintese`: `ideias` (3 frases que o aluno leva), `star` (5 perguntas-guia adaptadas ao tema:
  situacao, tarefa, acao, resultado, aprendizado) e `para_casa` (uma tarefa curta, sem computador).
- `professor`: `antes` (3), `durante` (3), `erros_comuns` (3, com `erro` e `como_intervir`),
  `adaptacoes` (um parágrafo: poucos computadores, sem internet), `competencias` (3 ou 4 entre:
  Raciocínio lógico e científico, Formulação de hipóteses, Resolução de problemas, Interpretação de
  dados e gráficos, Pensamento crítico, Argumentação científica, Autonomia na aprendizagem) e
  `rubrica` (3 critérios com níveis iniciante, proficiente, avancado).

## Rigor
- Conteúdo cientificamente correto e no nível do Ensino Médio. Sem dados inventados: se citar um
  número do mundo real, use valores consagrados (g = 10 m/s², pH do suco de limão por volta de 2 etc.).
- Sem emojis em lugar nenhum. Sem aspas tipográficas quebradas; JSON válido em UTF-8.
- `id` = prefixo do lab + número: fis, mat, est, qui, ter, bio (ex.: "qui-03"). `lab` = id do lab em
  `matriz.json`. `numero` = número da aula.

## Antes de entregar
Rode `python -X utf8 motor/validar.py conteudo/<lab>` (a partir da pasta `_fonte`) e corrija até não
sobrar nenhum ERRO.
