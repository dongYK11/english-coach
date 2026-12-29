// Pure helpers for the notebook page, shared with tests/test_notebook.js. No DOM, no network.
// Values from the database are text: everything that becomes HTML goes through esc() first.
var NB = (() => {
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const bold = t => esc(t).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
// A tree outline: one point per line, two spaces of indent per level (or ├── style, four per level), any depth.
const parse = text => {
  const root = {children: []}, stack = [{d: -1, n: root}];
  String(text || '').split('\n').forEach(line => {
    if (!line.trim()) return;
    const ind = line.match(/^[ \t│├└─]*/)[0].replace(/\t/g, '  ').length;
    const t = line.trim().replace(/^[│├└─\s]+/, '').replace(/^[-*•]\s+/, '');
    if (!t) return;
    const n = {t, children: []}, d = Math.floor(ind / (/[│├└]/.test(line) ? 4 : 2));
    while (stack.length > 1 && stack[stack.length - 1].d >= d) stack.pop();
    stack[stack.length - 1].n.children.push(n); stack.push({d, n});
  });
  return root.children;
};
const treeHtml = ns => ns.length ? `<ul>${ns.map(n => `<li><span>${bold(n.t)}</span>${treeHtml(n.children)}</li>`).join('')}</ul>` : '';
const has = t => Array.isArray(t.speech) && t.speech.length > 0;
const rowsHtml = (rows, head) => `<div class="rows">${head ? '<div class="rh"><div>Tree</div><div>What to say</div></div>' : ''}${rows.map(r =>
  `<div class="row2" data-d="${Math.max(0, r.depth | 0)}" style="--d:${Math.max(0, r.depth | 0)}"><div class="tp">${esc(r.point)}</div><div class="ts">${bold(r.say)}</div></div>`).join('')}</div>`;
// Slides: the main claim, each main branch (depth 1) with everything under it, and the closing each open a slide.
const groupSlides = speech => {
  const groups = []; let g = null;
  (speech || []).forEach(r => {
    const d = r.depth | 0;
    if (d <= 1 || !g) { g = {d, rows: []}; groups.push(g); }
    g.rows.push(r);
  });
  return groups;
};
return {esc, bold, parse, treeHtml, has, rowsHtml, groupSlides};
})();
if (typeof module !== 'undefined') module.exports = NB;
