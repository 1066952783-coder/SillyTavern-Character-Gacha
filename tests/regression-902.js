/* v902 六条真机 bug 常驻回归(CI 版,源自 test-env/test-v902.js):按用户操作顺序复现(打开选池/关指引/选杂志/点卡面/横滑/等高)
   跑法: npm run test:regression(jsdom 为 devDependency;本地未装根 node_modules 时回退 test-env 的 jsdom)
   与原版差异仅两处:①jsdom 回退路径 ②⑥断言由写死旧几何(auto/344/150)改为等高不变量——
   v904 后几何数值已变(整卡 height:100%/图区322/底栏 min-height:118),要守的是固定等高、横滑不跳高。 */
const fs = require('fs'); const path = require('path');
let JSDOM; try { ({ JSDOM } = require('jsdom')); } catch (e) { ({ JSDOM } = require('../test-env/node_modules/jsdom')); }
const code = fs.readFileSync(path.join(__dirname, '..', 'index.js'), 'utf8');
const manifest = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'manifest.json'), 'utf8'));
let p = 0, f = 0;
const ok = (n, c) => { console.log((c ? 'PASS ' : 'FAIL ') + n); c ? p++ : f++; };
const sleep = ms => new Promise(r => setTimeout(r, ms));

function cards12() {
  const names = ['短名', '这是一个特别特别长的角色名字会换两行啊', '阿澈', '沈默', '顾长安', '林晚舟', '苏青黛', '陆时衍', '江听雪', '裴照', '温以宁', '谢临渊'];
  return names.map((name, i) => ({
    name, avatar: 'card' + i + '.png', chat_size: 1000 * (i + 1), date_last_chat: Date.now(),
    description: name + '的人设描述，性格鲜明，故事完整。'.repeat(6),
    personality: '温柔克制', scenario: '现代都市', first_mes: '你来了。',
    tags: ['BG', '校园'],
    data: { name, description: name + '的人设描述。'.repeat(6), personality: '温柔', scenario: '现代', first_mes: '你来了。', alternate_greetings: [], tags: ['BG', '校园'], extensions: {} }
  }));
}
function load(storage) {
  const dom = new JSDOM('<!doctype html><html><head></head><body><div id="chat"></div></body></html>',
    { url: 'http://localhost/', runScripts: 'dangerously', pretendToBeVisual: true });
  const w = dom.window;
  w.matchMedia = w.matchMedia || (q => ({ matches: false, media: q, addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {} }));
  w.IntersectionObserver = class { observe() {} unobserve() {} disconnect() {} };
  w.ResizeObserver = class { observe() {} unobserve() {} disconnect() {} };
  w.SillyTavern = { getContext: () => ({ characters: cards12(), chat: [], tags: [], tag_map: {} }) };
  w.toastr = { success() {}, warning() {}, error() {}, info() {}, clear() {}, options: {} };
  if (storage) Object.keys(storage).forEach(k => { try { w.localStorage.setItem(k, storage[k]); } catch (e) {} });
  const sc = w.document.createElement('script'); sc.textContent = code; w.document.body.appendChild(sc);
  return w;
}
function snap(w) { const o = {}; for (let i = 0; i < w.localStorage.length; i++) { const k = w.localStorage.key(i); o[k] = w.localStorage.getItem(k); } return o; }
function ptr(w, el, type, x, y) {
  const e = new w.Event(type, { bubbles: true, cancelable: true });
  e.clientX = x; e.clientY = y; el.dispatchEvent(e);
}

(async () => {
  ok('版本与manifest一致', code.includes("VERSION='" + manifest.version + "'") && /^8\.5\./.test(manifest.version));
  ok('含8.5.33热更新清理', code.includes('__gachaDispose901'));
  ok('含分类速度三档', /省电|均衡/.test(code) && code.includes('gacha_gate_limit901'));

  /* ① 选池:旧存档同时满足+无标记 → 默认任一;亲手选同时→重开保持;选任一→重开保持;旧状态盖回不翻 */
  let st = { char_gacha_v3: JSON.stringify({ poolMode145: 'all', poolModeFix886: 1, summaries: {}, owned: {}, reviews: {} }) };
  let w = load(st);
  ok('①默认任一(旧同时满足不算亲手选)', w.__gachaPool859.poolMode145() === 'any');
  w.__gachaPoolMode145('all');
  ok('①亲手选同时满足当场生效', w.__gachaPool859.poolMode145() === 'all');
  st = snap(w);
  const tampered = JSON.parse(st.char_gacha_v3); tampered.poolMode145 = 'any'; st.char_gacha_v3 = JSON.stringify(tampered);
  w = load(st);
  ok('①选同时满足重开保持(旧存档盖回不翻)', w.__gachaPool859.poolMode145() === 'all');
  w.__gachaPoolMode145('any');
  st = snap(w);
  const t2 = JSON.parse(st.char_gacha_v3); t2.poolMode145 = 'all'; st.char_gacha_v3 = JSON.stringify(t2);
  w = load(st);
  ok('①选任一重开保持任一', w.__gachaPool859.poolMode145() === 'any');
  ok('①打开选池不改模式', (w.__gachaOpen(), w.__gachaPool859.poolMode145() === 'any'));

  /* ② 新手:关掉→重开不自动弹→手动入口还能开→再重载不重置 */
  w = load({ char_gacha_v3: JSON.stringify({ summaries: {}, owned: {}, reviews: {}, total: 0 }) });
  w.__gachaOpen(); await sleep(30);
  ok('②新用户首次打开有指引', !!w.document.getElementById('gacha-guide121'));
  w.__gachaGuide121(-2);
  ok('②关掉当场消失', !w.document.getElementById('gacha-guide121'));
  st = snap(w);
  const t3 = JSON.parse(st.char_gacha_v3 || '{}'); delete t3.guideSeen121; st.char_gacha_v3 = JSON.stringify(t3);
  w = load(st); w.__gachaOpen(); await sleep(30);
  ok('②关掉重开不自动弹(存档被盖也不弹)', !w.document.getElementById('gacha-guide121'));
  w.__gachaGuide121(0); await sleep(30);
  ok('②手动入口还能打开指引', !!w.document.getElementById('gacha-guide121'));
  w.__gachaGuide121(-2); st = snap(w); w = load(st); w.__gachaOpen(); await sleep(30);
  ok('②更新(重载)不重置已关闭', !w.document.getElementById('gacha-guide121'));

  /* ③ 详情样式:选C→退出重进保持C;选A→保持A */
  w.__gachaDetailStyle157('C');
  st = snap(w);
  const t4 = JSON.parse(st.char_gacha_v3 || '{}'); t4.detailStyle157 = 'A'; st.char_gacha_v3 = JSON.stringify(t4);
  w = load(st);
  ok('③选C杂志重开保持C', w.__gachaV902Internals.detailStyle902() === 'C');
  w.__gachaDetailStyle157('A'); st = snap(w); w = load(st);
  ok('③选A无框重开保持A', w.__gachaV902Internals.detailStyle902() === 'A');
  w.__gachaDetailStyle157('C');

  /* ④⑤⑥ 抽卡结果:等高/轻点进详情先骨架/横滑不误进/冻结中点卡 */
  const state = w.__gachaV902Internals.state;
  state.cardStyle = 'ao3work'; /* 三段式主题卡=以前不等高的那类 */
  state.reviews = state.reviews || {};
  state.reviews['card1.png'] = { rating: 1, mood: '不太合口味', text: 'x', date: '2026-12-27' };
  w.__gachaOpen(); await sleep(30);
  w.__gachaDraw(5); await sleep(80);
  let faces = Array.from(w.document.querySelectorAll('[data-result-card902]'));
  ok('④结果卡画出来了', faces.length >= 3);
  const pickH = (el, sel) => { const n = sel ? el.querySelector(sel) : el; const m = n && (n.getAttribute('style') || '').match(/(?:^|;)(?:min-)?height:([^;]+)/); return m && m[1]; };
  const cardHs = faces.map(el => pickH(el));
  const imgHs = faces.map(el => pickH(el, '.gacha-card-imgwrap872'));
  const botHs = faces.map(el => pickH(el, '.gacha-themed-bottom'));
  ok('⑥三段式等高:整卡/图区/底栏各自同高(固定几何,横滑不跳高)', faces.length >= 3 &&
    new Set(cardHs).size === 1 && cardHs[0] && new Set(imgHs).size === 1 && /^\d+px$/.test(imgHs[0] || '') &&
    new Set(botHs).size === 1 && botHs[0]);
  ok('⑥底栏固定高+名字预留两行', code.includes('min-height:58px') && code.includes('cardBottomH873()'));
  const target = faces[0];
  ptr(w, target, 'pointerdown', 200, 300); ptr(w, target, 'pointerup', 120, 300);
  await sleep(30);
  ok('④横滑(移动80px)不误进详情', !w.document.querySelector('[data-detail-skeleton902]') && !w.document.querySelector('[data-detail-root162]'));
  w.__gachaScrolling66 = true; /* 模拟滑动冻结期点卡(以前没反应) */
  ptr(w, target, 'pointerdown', 200, 300); ptr(w, target, 'pointerup', 203, 302);
  ok('⑤点详情先出骨架(立刻有反馈)', !!w.document.querySelector('[data-detail-skeleton902]'));
  ok('⑤骨架有返回键不困人', !!w.document.querySelector('[data-skeleton-back902]'));
  await sleep(120);
  ok('④轻点卡面进完整详情', !!w.document.querySelector('[data-detail-root162]'));
  ok('③详情里杂志版被记住', (w.document.querySelector('[data-detail-root162]') || {}).getAttribute &&
    w.document.querySelector('[data-detail-root162]').getAttribute('data-detail-style160') === 'C');
  ok('⑤书签样式表同版本不删建(静态)', code.includes("dataset.v902 === VERSION"));
  ok('⑤开面板不解析整份存档(静态,阶段C完全不解析)', code.includes('单实例state就是最新,不解析整份大存档读书签宽') && !code.includes('_sv119'));

  console.log(p + ' PASS ' + f + ' FAIL');
  process.exit(f ? 1 : 0);
})().catch(e => { console.error('TEST ERROR', e); process.exit(1); });
