// Extrai os rótulos pt_BR de cada simulador PhET baixado em sims_html (só para escrever
// os roteiros com os nomes reais dos botões). Uso: node extrair_textos.mjs
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const aqui = path.dirname(fileURLToPath(import.meta.url));
const orig = path.join(aqui, '..', 'sims_html');
const dest = path.join(aqui, '..', 'sims_textos');
fs.mkdirSync(dest, { recursive: true });

for (const arq of fs.readdirSync(orig).filter(f => f.endsWith('.html')).sort()) {
  const nome = arq.slice(0, -5);
  const txt = fs.readFileSync(path.join(orig, arq), 'utf8');
  const scripts = [...txt.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1])
    .filter(s => /window\.phet\.chipper\.strings\s*=/.test(s));
  if (!scripts.length) { console.log('SEM TEXTOS', nome); continue; }
  const ctx = { window: { phet: { chipper: {} } } };
  ctx.window.window = ctx.window;
  ctx.phet = ctx.window.phet;
  vm.createContext(ctx);
  let strings = null;
  for (const s of scripts) {
    try { vm.runInContext(s, ctx, { timeout: 20000 }); } catch (e) { /* o resto do bloco pode depender do navegador */ }
    if (ctx.window.phet.chipper.strings) { strings = ctx.window.phet.chipper.strings; break; }
  }
  if (!strings) {
    // tenta só a atribuição
    for (const s of scripts) {
      const i = s.search(/window\.phet\.chipper\.strings\s*=/);
      let fim = s.indexOf('\n', i); if (fim < 0) fim = s.length;
      try { vm.runInContext(s.slice(i, fim), ctx, { timeout: 20000 }); } catch (e) { }
      if (ctx.window.phet.chipper.strings) { strings = ctx.window.phet.chipper.strings; break; }
    }
  }
  if (!strings) { console.log('FALHOU', nome); continue; }
  const pt = strings.pt_BR || {}, en = strings.en || {};
  const chaves = [...new Set([...Object.keys(pt), ...Object.keys(en)])].sort();
  const linhas = [];
  for (const k of chaves) {
    if (/a11y/i.test(k)) continue;
    if (/^(JOIST|SCENERY_PHET|SUN|TAMBO|VEGAS|SCENERY|PHET_CORE|TANDEM|BABEL|CHIPPER|QUERY_STRING_MACHINE)\//.test(k)) continue;
    let v = pt[k] ?? en[k];
    if (v && typeof v === 'object') v = v.value ?? '';
    v = String(v).replace(/[‪-‮⁦-⁩]/g, '').replace(/\s+/g, ' ').trim();
    if (!v || v.length > 140) continue;
    linhas.push(`${k.split('/').slice(1).join('/')} = ${v}${k in pt ? '' : '  [sem tradução: aparece em inglês]'}`);
  }
  fs.writeFileSync(path.join(dest, nome + '.txt'),
    `# Rótulos do simulador PhET "${nome}" em português do Brasil (chave interna = texto que aparece na tela)\n` + linhas.join('\n') + '\n');
  console.log(nome, linhas.length, 'rótulos');
}
