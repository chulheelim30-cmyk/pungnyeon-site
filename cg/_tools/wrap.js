// I18N_V1: 한 스크립트 본문의 한글 문자열을 __t('..') / __T`..` 로 감싼다.
// 사용: node wrap.js in.js out.js skip.json   (skip.json: 감싸지 않을 변수 이름 목록, 예: 욕설 목록 BAD)
// acorn 이 필요: npm i acorn acorn-walk (이 폴더나 상위에)
const acorn = require('acorn'), walk = require('acorn-walk'), fs = require('fs');
const [, , IN, OUT, SKIP] = process.argv;
const src = fs.readFileSync(IN, 'utf8');
const skip = new Set(SKIP ? JSON.parse(fs.readFileSync(SKIP, 'utf8')) : []);
const ast = acorn.parse(src, { ecmaVersion: 'latest' });
const H = /[가-힣]/, ed = [], KEYS = new Set();
function owner(anc) { for (let i = anc.length - 2; i >= 0; i--) { const a = anc[i]; if (a.type === 'VariableDeclarator' && a.id.name) return a.id.name; } return ''; }
walk.fullAncestor(ast, (node, st, anc) => {
  const p = anc[anc.length - 2] || {};
  if (skip.has(owner(anc))) return;
  if (node.type === 'Literal' && typeof node.value === 'string' && H.test(node.value)) {
    if (p.type === 'Property' && p.key === node) return;            // 객체 키는 그대로
    if (p.type === 'ImportDeclaration' || p.type === 'ExportNamedDeclaration') return;
    if (p.type === 'ExpressionStatement' && p.directive) return;
    if (p.type === 'CallExpression' && p.callee.type === 'Identifier' && p.callee.name === '__t') return; // 이미 감쌈
    KEYS.add(node.value); ed.push([node.start, '__t(']); ed.push([node.end, ')']);
  }
  if (node.type === 'TemplateLiteral' && p.type !== 'TaggedTemplateExpression' && H.test(node.quasis.map(q => q.value.cooked || '').join(''))) {
    if (node.quasis.some(q => q.value.cooked == null)) return;
    KEYS.add(node.quasis.map(q=>q.value.cooked).join('{#}').split('{#}').reduce((a,x,i)=>a+(i?'{'+(i-1)+'}':'')+x,'')); ed.push([node.start, '__T']);
  }
});
ed.sort((a, b) => b[0] - a[0]);
let out = src; for (const [pos, s] of ed) out = out.slice(0, pos) + s + out.slice(pos);
acorn.parse(out, { ecmaVersion: 'latest' }); // 문법 확인
fs.writeFileSync(OUT, out); fs.writeFileSync(OUT+'.keys.json', JSON.stringify([...KEYS]));
console.log('wrapped', ed.filter(e => e[1] !== ')').length);
