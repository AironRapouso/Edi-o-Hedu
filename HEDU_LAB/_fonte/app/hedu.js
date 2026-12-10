/* HEDU LAB: comportamento das páginas de aula e da página inicial. Sem dependências, funciona em file:// */
(function () {
  'use strict';
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function ler(ch) { try { var v = localStorage.getItem(ch); return v ? JSON.parse(v) : null; } catch (e) { return null; } }
  function gravar(ch, v) { try { localStorage.setItem(ch, JSON.stringify(v)); } catch (e) { /* sem armazenamento: segue só na memória */ } }
  function esc(t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  /* ---------- página inicial: progresso ---------- */
  $$('[data-progresso]').forEach(function (el) {
    var d = ler('hedulab.' + el.getAttribute('data-progresso'));
    var feitas = 0, k;
    if (d && d.et) for (k in d.et) if (d.et[k]) feitas++;
    var txt = feitas ? (feitas >= 7 ? 'Aula concluída' : feitas + ' de 7 etapas') : 'Não iniciada';
    if (d && d.nota != null) txt += ' · avaliação ' + d.nota + ' de 5';
    var t = $('.txt', el); if (t) t.textContent = txt;
    var b = $('.trilho i', el); if (b) b.style.width = Math.round(feitas / 7 * 100) + '%';
  });

  var ID = document.body.getAttribute('data-aula');
  if (!ID) return;

  /* ---------- estado da aula ---------- */
  var CH = 'hedulab.' + ID;
  var E = ler(CH) || {};
  E.c = E.c || {}; E.et = E.et || {}; E.q = E.q || {};
  var G = ler('hedulab.aluno') || {};
  function salvar() { gravar(CH, E); if (typeof montarMapa === 'function') { try { montarMapa(); } catch (e) { } } }
  var ORDEM = $$('.etapa').map(function (s) { return s.getAttribute('data-etapa'); });

  /* ---------- campos que se salvam sozinhos ---------- */
  $$('[data-k]').forEach(function (el) {
    var k = el.getAttribute('data-k');
    if (el.type === 'radio') {
      if (E.c[k] === el.value) el.checked = true;
      el.addEventListener('change', function () { if (el.checked) { E.c[k] = el.value; salvar(); } });
    } else {
      if (E.c[k] != null) el.value = E.c[k];
      el.addEventListener('input', function () { E.c[k] = el.value; salvar(); aoDigitar(); });
      el.addEventListener('change', function () { E.c[k] = el.value; salvar(); });
    }
  });
  $$('[data-g]').forEach(function (el) {
    var k = el.getAttribute('data-g');
    if (G[k] != null) el.value = G[k];
    el.addEventListener('input', function () { G[k] = el.value; gravar('hedulab.aluno', G); });
  });

  /* ---------- áudio e transcrição ---------- */
  $$('.audio').forEach(function (cx) {
    var au = $('audio', cx), bt = $('.btn-transc', cx), tr = $('.transc', cx);
    function abrir(sim) { tr.hidden = !sim; if (bt) { bt.textContent = sim ? 'Ocultar transcrição' : 'Transcrição'; bt.setAttribute('aria-expanded', sim ? 'true' : 'false'); } }
    if (bt) bt.addEventListener('click', function () { abrir(tr.hidden); });
    if (au) {
      au.addEventListener('error', function () {
        var p = document.createElement('p'); p.className = 'aviso';
        p.textContent = 'O áudio deste trecho não está disponível. Leia a transcrição abaixo.';
        au.parentNode.replaceChild(p, au); abrir(true);
      });
      au.addEventListener('play', function () { $$('audio').forEach(function (o) { if (o !== au) o.pause(); }); });
    }
  });

  /* ---------- navegação entre etapas ---------- */
  function pintarRota(atual) {
    $$('.rota button').forEach(function (b) {
      var e = b.getAttribute('data-ir');
      b.classList.toggle('ativa', e === atual);
      b.classList.toggle('feita', !!E.et[e]);
      b.setAttribute('aria-current', e === atual ? 'step' : 'false');
      $('.n', b).textContent = E.et[e] ? 'ok' : String(ORDEM.indexOf(e) + 1);
    });
  }
  function mostrar(etapa, rolar) {
    if (ORDEM.indexOf(etapa) < 0) etapa = ORDEM[0];
    $$('audio').forEach(function (a) { a.pause(); });
    $$('.etapa').forEach(function (s) { s.classList.toggle('ativa', s.getAttribute('data-etapa') === etapa); });
    document.body.setAttribute('data-etapa-atual', etapa);
    $('.pagina').classList.toggle('larga', etapa === 'experimentacao');
    pintarRota(etapa);
    E.onde = etapa; salvar();
    if (etapa === 'sintese') montarSintese();
    var bt = $('.rota button.ativa');
    if (bt && bt.scrollIntoView) { try { bt.scrollIntoView({ block: 'nearest', inline: 'center' }); } catch (e) { } }
    if (rolar) { var r = $('.rota'); window.scrollTo(0, r ? r.offsetTop : 0); }
    try { history.replaceState(null, '', '#' + etapa); } catch (e) { }
  }
  $$('[data-ir]').forEach(function (b) { b.addEventListener('click', function () { mostrar(b.getAttribute('data-ir'), true); }); });
  $$('[data-concluir]').forEach(function (b) {
    b.addEventListener('click', function () {
      var e = b.getAttribute('data-concluir'); E.et[e] = true; salvar();
      var i = ORDEM.indexOf(e);
      if (i < ORDEM.length - 1) mostrar(ORDEM[i + 1], true); else { pintarRota(e); b.textContent = 'Aula concluída'; }
    });
  });

  /* ---------- pare e pense / revelar ---------- */
  $$('[data-revelar]').forEach(function (b) {
    b.addEventListener('click', function () {
      var alvo = document.getElementById(b.getAttribute('data-revelar'));
      if (alvo) { alvo.hidden = false; b.hidden = true; }
    });
  });

  /* ---------- simulador ---------- */
  var quadro = $('.sim-quadro');
  if (quadro) {
    var carregar = function () {
      if ($('iframe', quadro)) return;
      var f = document.createElement('iframe');
      f.src = quadro.getAttribute('data-src');
      f.title = quadro.getAttribute('data-titulo');
      f.setAttribute('allowfullscreen', '');
      f.setAttribute('allow', 'fullscreen');
      var esp = $('.espera', quadro); if (esp) esp.parentNode.removeChild(esp);
      quadro.appendChild(f);
    };
    $$('[data-sim-abrir]').forEach(function (b) { b.addEventListener('click', carregar); });
    var cheia = $('[data-sim-cheia]');
    if (cheia) cheia.addEventListener('click', function () {
      carregar();
      var el = quadro, fn = el.requestFullscreen || el.webkitRequestFullscreen;
      if (fn) { try { var p = fn.call(el); if (p && p.catch) p.catch(function () { }); } catch (e) { } }
    });
  }

  /* ---------- desafio: resposta só depois de escrever ---------- */
  var btResp = $('#ver-resposta'), MIN = 40;
  function escritoDesafio() { return $$('[data-k^="desafio-"]').reduce(function (n, t) { return n + t.value.trim().length; }, 0); }
  function aoDigitar() {
    if (!btResp) return;
    var falta = MIN - escritoDesafio(), dica = $('#aviso-resposta');
    btResp.disabled = falta > 0 && !E.c.respostaVista;
    if (dica) dica.textContent = btResp.disabled ? 'Escreva a sua resposta primeiro (faltam cerca de ' + falta + ' caracteres) para liberar o comentário.' : '';
  }
  if (btResp) {
    btResp.addEventListener('click', function () { $('#resposta-desafio').hidden = false; btResp.hidden = true; E.c.respostaVista = 1; salvar(); });
    if (E.c.respostaVista) { $('#resposta-desafio').hidden = false; btResp.hidden = true; }
    aoDigitar();
  }

  /* ---------- avaliação ---------- */
  var QS = $$('.questao');
  function pintarQuestao(q, i) {
    var marc = E.q[i], certa = parseInt(q.getAttribute('data-certa'), 10), ret = $('.retorno', q);
    $$('.opcao', q).forEach(function (o, j) {
      o.classList.remove('certa', 'errada'); o.disabled = marc != null;
      if (marc != null) { if (j === certa) o.classList.add('certa'); else if (j === marc) o.classList.add('errada'); }
    });
    if (marc == null) { ret.hidden = true; return; }
    ret.hidden = false; ret.classList.toggle('certo', marc === certa); ret.classList.toggle('errado', marc !== certa);
    $('.veredito', ret).textContent = marc === certa ? 'Resposta correta.' : 'Resposta incorreta. A correta é a alternativa ' + 'ABCD'[certa] + '.';
  }
  function nota() {
    var resp = 0, ac = 0;
    QS.forEach(function (q, i) { if (E.q[i] != null) { resp++; if (E.q[i] === parseInt(q.getAttribute('data-certa'), 10)) ac++; } });
    var el = $('#nota'); if (!el) return;
    if (resp < QS.length) { el.textContent = resp ? resp + ' de ' + QS.length + ' questões respondidas.' : ''; delete E.nota; }
    else { el.textContent = 'Nota: ' + ac + ' de ' + QS.length + ' (' + (ac * 10 / QS.length).toFixed(1).replace('.', ',') + ').'; E.nota = ac; }
    salvar();
  }
  QS.forEach(function (q, i) {
    $$('.opcao', q).forEach(function (o, j) {
      o.addEventListener('click', function () { if (E.q[i] != null) return; E.q[i] = j; pintarQuestao(q, i); nota(); });
    });
    pintarQuestao(q, i);
  });
  nota();
  var refazer = $('#refazer');
  if (refazer) refazer.addEventListener('click', function () { E.q = {}; QS.forEach(pintarQuestao); nota(); });

  /* ---------- síntese: previsões x registros ---------- */
  function valor(k) { var v = E.c[k]; return v == null ? '' : String(v).trim(); }
  function bloco(t) { return t ? '<span class="resp-aluno">' + esc(t) + '</span>' : '<span class="vazio">sem resposta</span>'; }
  function montarSintese() {
    $$('[data-previsao]').forEach(function (el) { el.innerHTML = bloco(valor(el.getAttribute('data-previsao'))); });
    var cx = $('#meus-registros'); if (!cx) return;
    var h = '';
    $$('[data-k^="reg-"]').forEach(function (t, i) {
      h += '<p><b>Passo ' + (i + 1) + '.</b> ' + esc(t.getAttribute('data-pergunta')) + '<br>' + bloco(t.value.trim()) + '</p>';
    });
    cx.innerHTML = h;
    montarMapa();
  }

  /* ---------- mapa de competências (indicadores a partir das evidências da aula) ---------- */
  function palavras(sel) { return $$(sel).reduce(function (n, t) { return n + (t.value.trim() ? t.value.trim().split(/\s+/).length : 0); }, 0); }
  function cheios(sel) { var l = $$(sel); return { n: l.filter(function (t) { return t.value.trim().length > 0; }).length, t: l.length }; }
  function competencias() {
    var A = window.HEDU_AULA || {}, nh = (A.hipoteses || []).length, i, hip = 0, conf = 0;
    for (i = 1; i <= nh; i++) { if (valor('hip-' + i)) hip++; if (valor('conf-' + i)) conf++; }
    var reg = cheios('[data-k^="reg-"]'), tab = cheios('#tabela-registro input'), des = cheios('[data-k^="desafio-"]'), star = cheios('[data-k^="star-"]');
    var pd = palavras('[data-k^="desafio-"]'), ps = palavras('[data-k^="star-"]');
    var feitas = ORDEM.filter(function (e) { return E.et[e]; }).length, resp = 0, cert = 0;
    QS.forEach(function (q, j) { if (E.q[j] != null) { resp++; if (E.q[j] === parseInt(q.getAttribute('data-certa'), 10)) cert++; } });
    function nv(parte, total, extra) { if (!total || !parte) return 0; return (parte >= total && extra !== false) ? 2 : 1; }
    return [
      ['Formulação de hipóteses', nv(hip, nh), hip + ' de ' + nh + ' previsões registradas antes do experimento'],
      ['Interpretação de dados', nv(reg.n + tab.n, reg.t + tab.t), reg.n + ' de ' + reg.t + ' registros de passos e ' + tab.n + ' de ' + tab.t + ' células da tabela'],
      ['Resolução de problemas', nv(des.n, des.t, pd >= 12 * des.t), des.n + ' de ' + des.t + ' tarefas do desafio respondidas (' + pd + ' palavras)'],
      ['Raciocínio lógico e científico', resp < QS.length ? (resp ? 1 : 0) : (cert >= Math.ceil(QS.length * 0.6) ? 2 : 1), resp ? cert + ' de ' + QS.length + ' acertos na avaliação' : 'avaliação não respondida'],
      ['Pensamento crítico', nv(conf, nh), conf + ' de ' + nh + ' previsões confrontadas com o que foi observado'],
      ['Argumentação científica', nv(star.n, star.t, ps >= 40), star.n + ' de ' + star.t + ' campos do registro STAR (' + ps + ' palavras)'],
      ['Autonomia na aprendizagem', nv(feitas, ORDEM.length), feitas + ' de ' + ORDEM.length + ' etapas concluídas']
    ];
  }
  var NIVEL = ['sem evidência ainda', 'em desenvolvimento', 'evidência registrada'], CLN = ['nao', 'parte', 'ok'];
  function montarMapa() {
    var cx = $('#mapa-comp'); if (!cx) return;
    cx.innerHTML = '<table><tr><th>Competência</th><th>Indicador</th><th>Evidência nesta aula</th></tr>' + competencias().map(function (c) {
      return '<tr><td>' + esc(c[0]) + '</td><td><span class="estado ' + CLN[c[1]] + '">' + NIVEL[c[1]] + '</span></td><td>' + esc(c[2]) + '</td></tr>';
    }).join('') + '</table>';
  }
  function registroTexto() {
    var A = window.HEDU_AULA || {}, L = [], i;
    function campo(sel, rot) { $$(sel).forEach(function (t, j) { L.push(rot + ' ' + (j + 1) + ' - ' + (t.getAttribute('data-pergunta') || '') + '\nResposta: ' + (t.value.trim() || '(em branco)')); }); }
    L.push('Você é um avaliador pedagógico do Ensino Médio. Analise o registro de aprendizagem abaixo, de uma aula com simulador, e identifique o nível do estudante (iniciante, proficiente ou avançado) em cada critério da rubrica e em cada competência listada. Justifique cada nível citando trechos do registro, aponte um ponto forte e um próximo passo. Não invente informações que não estejam no registro.');
    L.push('AULA: ' + A.lab + ', aula ' + A.numero + ' - ' + A.titulo + ' | Objeto: ' + A.objeto + ' | BNCC: ' + A.bncc + ' | Simulador: ' + A.sim);
    L.push('PERGUNTA DA AULA: ' + A.pergunta);
    L.push('COMPETÊNCIAS EM FOCO: ' + (A.competencias || []).join('; '));
    L.push('RUBRICA:\n' + (A.rubrica || []).map(function (r) { return '- ' + r.criterio + ' | iniciante: ' + r.iniciante + ' | proficiente: ' + r.proficiente + ' | avançado: ' + r.avancado; }).join('\n'));
    L.push('--- REGISTRO DO ESTUDANTE ---');
    (A.hipoteses || []).forEach(function (p, j) { L.push('Hipótese ' + (j + 1) + ' - ' + p + '\nPrevisão: ' + (valor('hip-' + (j + 1)) || '(em branco)') + ' | Depois do experimento: ' + (valor('conf-' + (j + 1)) || '(não avaliou)')); });
    campo('[data-k^="reg-"]', 'Experimentação, passo');
    L.push('Desafio: ' + A.situacao); campo('[data-k^="desafio-"]', 'Desafio, tarefa');
    var resp = 0, cert = 0; QS.forEach(function (q, j) { if (E.q[j] != null) { resp++; if (E.q[j] === parseInt(q.getAttribute('data-certa'), 10)) cert++; } });
    L.push('Avaliação objetiva: ' + cert + ' acertos em ' + QS.length + ' questões (' + resp + ' respondidas).');
    campo('[data-k^="star-"]', 'STAR, campo');
    L.push('INDICADORES AUTOMÁTICOS: ' + competencias().map(function (c) { return c[0] + ': ' + NIVEL[c[1]] + ' (' + c[2] + ')'; }).join('; '));
    return L.join('\n\n');
  }
  var btCop = $('#copiar-registro');
  if (btCop) btCop.addEventListener('click', function () {
    var t = registroTexto(), ok = function () { btCop.textContent = 'Copiado. Cole no assistente de IA'; }, falha = function () {
      var ta = document.createElement('textarea'); ta.value = t; ta.setAttribute('readonly', ''); ta.style.cssText = 'width:100%;height:12rem;margin-top:1rem';
      btCop.parentNode.parentNode.appendChild(ta); ta.select(); try { document.execCommand('copy'); ok(); } catch (e) { btCop.textContent = 'Selecione o texto abaixo e copie'; }
    };
    try { navigator.clipboard.writeText(t).then(ok, falha); } catch (e) { falha(); }
  });

  /* ---------- registro de aprendizagem (impressão / PDF) ---------- */
  function montarRegistro() {
    var A = window.HEDU_AULA || {}, h = '', R = $('#registro');
    function q(p, r) { return '<p class="q">' + esc(p) + '</p><p class="r">' + esc(r || '') + '</p>'; }
    h += '<h1>Registro de aprendizagem</h1>';
    h += '<p><b>HEDU LAB</b> · ' + esc(A.lab) + ' · Aula ' + esc(A.numero) + ': ' + esc(A.titulo) + '<br>Objeto de conhecimento: ' + esc(A.objeto) + ' · BNCC: ' + esc(A.bncc) + '</p>';
    h += '<p>Estudante: <b>' + esc(G.nome || '____________________________') + '</b> · Turma: <b>' + esc(G.turma || '________') + '</b> · Data: <b>' + esc(valor('data') ? valor('data').split('-').reverse().join('/') : '___/___/_____') + '</b></p>';
    var feitas = ORDEM.filter(function (e) { return E.et[e]; }).length;
    h += '<p>Etapas concluídas: ' + feitas + ' de ' + ORDEM.length + (E.nota != null ? ' · Avaliação: ' + E.nota + ' de ' + QS.length + ' acertos' : ' · Avaliação: não concluída') + '</p>';
    h += '<h2>Pergunta da aula</h2><p>' + esc(A.pergunta) + '</p>';
    h += '<h2>Hipóteses e conferência</h2>';
    (A.hipoteses || []).forEach(function (p, i) {
      h += q((i + 1) + '. ' + p, 'Previsão: ' + (valor('hip-' + (i + 1)) || 'sem resposta') + '\nDepois da experimentação: ' + (valor('conf-' + (i + 1)) || 'não avaliou'));
    });
    h += '<h2>Registros da experimentação</h2>';
    $$('[data-k^="reg-"]').forEach(function (t, i) { h += q('Passo ' + (i + 1) + '. ' + t.getAttribute('data-pergunta'), t.value); });
    var tb = $('#tabela-registro');
    if (tb) {
      h += '<p class="q">' + esc(tb.getAttribute('data-titulo')) + '</p><table>';
      $$('tr', tb).forEach(function (tr) {
        h += '<tr>';
        $$('th,td', tr).forEach(function (c) { var inp = $('input', c); h += (c.tagName === 'TH' ? '<th>' : '<td>') + esc(inp ? inp.value : c.textContent) + (c.tagName === 'TH' ? '</th>' : '</td>'); });
        h += '</tr>';
      });
      h += '</table>';
    }
    h += '<h2>Desafio de aprendizagem</h2><p>' + esc(A.situacao) + '</p>';
    $$('[data-k^="desafio-"]').forEach(function (t, i) { h += q((i + 1) + '. ' + t.getAttribute('data-pergunta'), t.value); });
    h += '<h2>Avaliação</h2><p>';
    QS.forEach(function (qq, i) {
      var c = parseInt(qq.getAttribute('data-certa'), 10), m = E.q[i];
      h += 'Questão ' + (i + 1) + ': ' + (m == null ? 'sem resposta' : 'marcou ' + 'ABCD'[m] + (m === c ? ' (correta)' : ' (incorreta; correta: ' + 'ABCD'[c] + ')')) + '<br>';
    });
    h += '</p><h2>Registro STAR</h2>';
    [['star-situacao', 'Situação'], ['star-tarefa', 'Tarefa'], ['star-acao', 'Ação'], ['star-resultado', 'Resultado'], ['star-aprendizado', 'Aprendizado']].forEach(function (s) {
      var t = $('[data-k="' + s[0] + '"]'); if (t) h += q(s[1] + ': ' + t.getAttribute('data-pergunta'), t.value);
    });
    h += '<h2>Mapa de competências (indicadores automáticos)</h2><table><tr><th>Competência</th><th>Indicador</th><th>Evidência</th></tr>' + competencias().map(function (c) { return '<tr><td>' + esc(c[0]) + '</td><td>' + NIVEL[c[1]] + '</td><td>' + esc(c[2]) + '</td></tr>'; }).join('') + '</table>';
    h += '<div class="assin"><div>Assinatura do estudante</div><div>Visto do professor</div></div>';
    h += '<p style="font-size:8.5pt;margin-top:14pt">Simulador usado na aula: ' + esc(A.sim) + '. Simulation by PhET Interactive Simulations, University of Colorado Boulder, licensed under CC BY-NC 4.0 (https://phet.colorado.edu).</p>';
    R.innerHTML = h;
  }
  var btImp = $('#imprimir-registro');
  if (btImp) {
    btImp.addEventListener('click', function () {
      montarRegistro(); document.body.classList.add('imprime-registro');
      setTimeout(function () { window.print(); }, 50);
    });
    window.addEventListener('afterprint', function () { document.body.classList.remove('imprime-registro'); });
  }
  var btLimpar = $('#limpar-aula');
  if (btLimpar) btLimpar.addEventListener('click', function () {
    if (!window.confirm('Apagar todas as respostas desta aula neste aparelho?')) return;
    try { localStorage.removeItem(CH); } catch (e) { }
    location.hash = ''; location.reload();
  });

  /* ---------- início ---------- */
  var ini = (location.hash || '').replace('#', '');
  mostrar(ORDEM.indexOf(ini) >= 0 ? ini : (E.onde || ORDEM[0]), false);
})();
