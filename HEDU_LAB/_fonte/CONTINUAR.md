# HEDU LAB — ponto de retomada (atualizado em 03/12/2026)

Pedido do Airon: ler a conversa do ChatGPT (https://chatgpt.com/share/6b108dd0-b4cc-83e9-a49c-71b627802748),
estruturar o que foi proposto e produzir as aulas no modelo PhET, narradas com a voz do Short
https://youtube.com/shorts/IGSPEr04u8g, para a HEDU usar como reforço.

## Já decidido / medido
- Proposta do ChatGPT: "HEDU LAB — Laboratórios Digitais de Aprendizagem", Ensino Médio, 6 laboratórios x 6 aulas = 36 aulas,
  rota de 50 min em 7 etapas (problematização 3, fundamentação 7, hipóteses 5, experimentação 15, desafio 10, avaliação 7, síntese 3),
  registro STAR, fases 36/180/360 aulas. Matriz completa em `matriz.json`.
- Voz do Short: comparação de timbre (wespeaker) contra as 30 vozes do Google deu **Zubenelgenubi** em 1º nos dois conjuntos
  de amostras oficiais (0,54 e 0,40; 2ª colocada 0,29 e 0,27). Ritmo do Short: 190 palavras em 61 s (3,1 palavras/s), tom casual,
  curioso, com perguntas ao ouvinte. Gerar essa voz exige GEMINI_API_KEY (não existe neste PC). `VOZ_IA/narrar.py` já tem o motor gemini.
- PhET: os 32 simuladores existem em pt_BR. Licença atual = CC BY-NC 4.0: uso comercial (produto pago, programa institucional)
  exige licença da Universidade do Colorado (phet-partnerships@colorado.edu). Por isso as aulas INCORPORAM o simulador do site
  oficial (iframe), com a atribuição obrigatória ao lado, e não redistribuem cópias nem usam fotos dos simuladores.
- `sims_html`, `sims_textos` (rótulos reais em pt_BR) e `sims_fotos` servem só para escrever os roteiros; não entram na entrega.

## Formato
- Conteúdo de cada aula: `_fonte/conteudo/<lab>/<NN>.json` (padrão = `fisica/02.json`; regras em `ESPECIFICACAO.md`; conferir com `motor/validar.py`).
- Site gerado por `motor/montar.py` em `HEDU_LAB/` (abrir `ABRIR HEDU LAB.html`), áudios por `motor/narrar_aulas.py`.

## Falta (marcar aqui o que for ficando pronto)
- [ ] 35 aulas restantes em JSON
- [ ] motor/montar.py + app (css/js) + página do professor
- [ ] narração (provisória com voz Antonio; definitiva Zubenelgenubi quando houver chave)
- [ ] documento "ESTRUTURA DO PROJETO"
- [ ] conferência no navegador

## Estado em 08/12/2026 (tarefa da nuvem concluída)

Pronto e conferido:
- 36 aulas; `motor/validar.py` passa nas 36.
- Revisão independente dos 6 laboratórios (contas, gabaritos e passos refeitos no simulador real).
- Narração (edge, pt-BR-ThalitaMultilingualNeural, voz escolhida pelo dono): 324 de 324 trechos, em dia com o texto.
- 36 roteiros de vídeo (`conteudo/<lab>/<NN>.demo.json`) e 36 vídeos em `videos/` (cerca de 2,5 a 3 min cada, 191 MB no total).
- Site remontado (`motor/montar.py`): 36 aulas, 36 páginas do professor, início e ESTRUTURA DO PROJETO.
- Teste de ponta a ponta no navegador (computador e celular) nas 36 aulas, depois da troca de voz: 72 de 72 sem falhas.
- Áudios: 324 com duração coerente com o texto (2,4 a 3,4 palavras por segundo). Vídeos: 36 com som do início ao fim e volume uniforme.
  As 36 páginas de aula apontam para um vídeo existente.

Não conferido:
- Nenhum vídeo foi assistido inteiro com som; conferi folhas de quadros de 8 deles (qui-01, mat-01, ter-03, ter-06,
  bio-01, bio-03, bio-04, bio-05). Sincronia fala/ação depende do ritmo da voz.
- Simuladores com sorteio (Plinko, Amostragem, Seleção Natural, Efeito Estufa/Fótons, Expressão Genética) dão números
  diferentes a cada gravação; as falas não citam números exatos. bio-03: se regravar com outra voz, conferir a cena 4
  (coleta da proteína).
- Motor de voz do Google (gemini): nunca testado, depende da chave do dono. Trocar a voz muda a duração das falas:
  rodar `GERAR VOZ DO GOOGLE.bat` regrava áudios e vídeos; conferir depois ter-03, fis-04 e bio-03 (cenas sensíveis a tempo).
- Itens que os revisores deixaram sem teste: bio-01 cotransportador; bio-02 tempos a 100 K e 500 K; bio-06 inversão dos
  sinais de Cargas; ter-06 valor com 2 camadas e Intensidade 200%; est-05 passos 2 a 4 refeitos só em parte;
  dados do mundo real conferidos de memória.
- BNCC: 20 códigos combinam, 15 em parte, 1 não combina (Estatística 6, EM13MAT102); ver ESTRUTURA DO PROJETO.

Observações de uso:
- ter-01: o botão laranja de reiniciar desmarca Grade, Valor da Velocidade, Centro de Massa e Força Gravitacional.
- bio-04: sem lobos, a população estoura por volta da Geração 6; marcar Lobos logo.
- Gravar em paralelo é seguro (até 4 processos). Se o ffmpeg travar, há limite de 5 min e basta rodar de novo.

Depende do dono:
- Chave do Google (variável GEMINI_API_KEY, nunca em arquivo) para a voz definitiva.
- Licença do PhET para uso comercial (CC BY-NC): vale para o simulador embutido e para os vídeos que o mostram.

## Revisão de 10/12/2026 (ajustes para bater com a conversa de origem)

- BNCC: 12 aulas passaram a usar o código que combina com o texto oficial (matriz.json, aulas e bncc_conferencia.json);
  o código original ficou como complementar quando combinava em parte. Em 4 aulas (fis-01, mat-04, qui-01, bio-02) a BNCC
  não tem habilidade mais específica e o código foi mantido.
- Competências: mapa de 7 competências calculado pelas evidências da aula (app/hedu.js), também no registro em PDF, e botão
  "Copiar registro para análise por IA" (texto com rubrica, pronto para colar em um assistente). Não há chamada a serviço de IA.
- Páginas novas: TODOS OS CONTEUDOS.html (motor/catalogo.py) e PROJETO DE ENTREGA.html (motor/projeto.py), geradas pelo montar.py.
- Conferido: validador 36/36; teste de ponta a ponta em fisica-03, estatistica-06 e biologia-04; mapa e botão de copiar
  testados em estatistica-06; páginas novas sem estouro em computador e celular. As outras 33 aulas não foram retestadas
  depois desta mudança no hedu.js.
