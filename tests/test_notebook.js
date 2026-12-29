// Tests for notebook/lib.js. Run: node tests/test_notebook.js
const assert = require('assert');
const {esc, bold, parse, treeHtml, has, rowsHtml, groupSlides} = require('../notebook/lib.js');
let pass = 0, fail = 0;
const t = (name, fn) => { try { fn(); pass++; console.log('ok   ' + name); } catch (e) { fail++; console.log('FAIL ' + name + ': ' + e.message); } };
const shape = ns => ns.map(n => n.children.length ? [n.t, shape(n.children)] : n.t);

t('indented outline, any depth', () => assert.deepStrictEqual(
  shape(parse('Claim\n  A\n    a1\n      a1x\n        a1x-deep\n  B')),
  [['Claim', [['A', [['a1', [['a1x', ['a1x-deep']]]]]], 'B']]]));
t('box-drawing tree', () => assert.deepStrictEqual(
  shape(parse('MAIN\n│\n├── 1. LOW\n│   ├── Fit\n│   │   ├── a. x\n└── 3. ONE\n    └── y')),
  [['MAIN', [['1. LOW', [['Fit', ['a. x']]]], ['3. ONE', ['y']]]]]));
t('bullets and blank lines ignored', () => assert.deepStrictEqual(
  shape(parse('- Claim\n\n  - A\n  * B')), [['Claim', ['A', 'B']]]));
t('a shallower line closes deeper levels', () => assert.deepStrictEqual(
  shape(parse('R\n  A\n    a\n      x\n  B')), [['R', [['A', [['a', ['x']]]], 'B']]]));
t('escapes markup', () => assert.strictEqual(esc('<b a="1">&\''), '&lt;b a=&quot;1&quot;&gt;&amp;&#39;'));
t('bold after escaping', () => assert.strictEqual(bold('a **<i>** b'), 'a <strong>&lt;i&gt;</strong> b'));
t('tree html escapes text', () => assert.ok(!treeHtml(parse('<script>x</script>')).includes('<script>')));
t('has speech', () => { assert.ok(has({speech: [{}]})); assert.ok(!has({speech: []})); assert.ok(!has({})); });
t('rows keep depth and escape', () => {
  const h = rowsHtml([{depth: 2, point: '<p>', say: '**hi**'}], true);
  assert.ok(h.includes('data-d="2"') && h.includes('--d:2') && h.includes('&lt;p&gt;') && h.includes('<strong>hi</strong>') && h.includes('What to say'));
});
t('slides: claim, each main branch, closing', () => {
  const g = groupSlides([{depth: 0}, {depth: 1}, {depth: 2}, {depth: 3}, {depth: 1}, {depth: 2}, {depth: 0}]);
  assert.deepStrictEqual(g.map(x => x.rows.length), [1, 3, 2, 1]);
});
console.log(`${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
