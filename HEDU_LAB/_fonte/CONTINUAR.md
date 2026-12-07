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

## Estado em 07/12/2026 (trabalho pausado a pedido do dono)

Pronto:
- 36 aulas escritas; `motor/validar.py` passa nas 36.
- Revisão independente concluída: Química, Matemática, Física, Estatística.
- Site (`motor/montar.py`), página do professor, ESTRUTURA DO PROJETO, LEIA-ME, GERAR VOZ DO GOOGLE.bat.
- Roteiros de vídeo (`conteudo/<lab>/<NN>.demo.json`) ensaiados: Química 01-06, Matemática 01-06, Física 01-06, Estatística 01-06.
- Vídeos gravados: fis-01, fis-02, mat-01, mat-04, qui-01 (fis-02 é anterior à correção do cursor nos arrastes: regravar).

Falta:
- Revisão de Terra e Espaço e de Biologia (interrompidas no meio; conferir `git diff` do que mudaram).
- Roteiros de vídeo de Terra e Espaço e Biologia (12), depois da revisão.
- Gravar os demais vídeos: `python3 -X utf8 motor/gravar_demo.py <ids>` (uns 5 min por vídeo; até 4 em paralelo).
- Física 05, passo 3: voltar de 100 para 50 partículas pode mudar muito a temperatura (298 a 425 K), e a aula diz "um pouco". Corrigir (esvaziar e colocar 50 de novo).
- Renarrar tudo: `python3 -X utf8 motor/narrar_aulas.py --motor edge` (só refaz trechos alterados) e rodar `motor/montar.py`.
- Teste completo de mais uma aula no navegador (só fisica-02 foi testada de ponta a ponta, antes das revisões).
- Motor de voz do Google (gemini) nunca foi testado: depende da chave do dono.
- Licença: PhET é CC BY-NC; uso comercial (inclusive os vídeos que mostram o simulador) depende de licença do PhET.
