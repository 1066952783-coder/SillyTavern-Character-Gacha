const fs = require('fs');
const vm = require('vm');
const assert = require('assert');

const code = fs.readFileSync('C:/Users/10669/.gemini/antigravity/scratch/SillyTavern-Character-Gacha-optimized/index.js', 'utf8');

const storageMap = new Map();
const intervals = new Map();
let nextTimerId = 1;

function makeEl(tag, id) {
  const attrs = {}, styleMap = {}, cls = new Set(), children = [];
  const el = {
    tagName: String(tag || 'DIV').toUpperCase(),
    id: id || '', dataset: {}, children, childNodes: children, parentNode: null,
    innerHTML: '', textContent: '', value: '',
    style: {
      cssText: '', display: '',
      setProperty(k, v) { styleMap[k] = String(v); },
      getPropertyValue(k) { return styleMap[k] || ''; },
      getPropertyPriority() { return 'important'; },
      removeProperty(k) { delete styleMap[k]; }
    },
    classList: {
      add(c) { cls.add(c); }, remove(c) { cls.delete(c); }, contains(c) { return cls.has(c); },
      toggle(c, f) { if (f === undefined) { if (cls.has(c)) cls.delete(c); else cls.add(c); } else if (f) cls.add(c); else cls.delete(c); }
    },
    setAttribute(k, v) { attrs[k] = String(v); if (k === 'id') el.id = String(v); },
    getAttribute(k) { return attrs[k] !== undefined ? attrs[k] : null; },
    removeAttribute(k) { delete attrs[k]; },
    appendChild(c) { if (c) { c.parentNode = el; children.push(c); } return c; },
    removeChild(c) { const i = children.indexOf(c); if (i >= 0) { children.splice(i, 1); c.parentNode = null; } return c; },
    remove() { if (el.parentNode) el.parentNode.removeChild(el); },
    addEventListener() {}, removeEventListener() {},
    querySelector() { return null; }, querySelectorAll() { return []; },
    closest() { return null; }, contains(c) { return c === el || children.includes(c); },
    getBoundingClientRect() { return { left: 12, right: 378, top: 12, bottom: 680, width: 366, height: 668 }; },
    attachShadow() { return makeEl('shadow-root'); }
  };
  return el;
}

const head = makeEl('head'), body = makeEl('body'), docEl = makeEl('html');
docEl.clientWidth = 390; docEl.clientHeight = 700;
docEl.appendChild(head); docEl.appendChild(body);
const byId = {};
const origAppendHead = head.appendChild.bind(head);
head.appendChild = (c) => { if (c && c.id) byId[c.id] = c; return origAppendHead(c); };
const origAppendBody = body.appendChild.bind(body);
body.appendChild = (c) => { if (c && c.id) byId[c.id] = c; return origAppendBody(c); };

const testCards = [
  {
    name: '沈砚', avatar: 'shenyan.png',
    description: '高冷克制的豪门契约丈夫，雨夜总会开车来接你回家。',
    personality: '冷淡、克制', scenario: '现代雨夜',
    first_mes: '夫人，外面风大，上车吧。', tags: [],
    data: {
      character_book: {
        entries: [
          { comment: '沈砚·人物背景', keys: ['沈砚'], content: '沈砚出身财阀家族，与你签订了三年契约婚姻。', enabled: true },
          { comment: '状态栏模板', keys: ['状态栏'], content: '<div>好感度:0</div>', enabled: true }
        ]
      }
    }
  },
  {
    name: '自带标签卡', avatar: 'owntag.png',
    description: '已经有酒馆自带标签的卡。', personality: '', scenario: '', first_mes: '',
    tags: ['古风', 'BG'], data: {}
  },
  {
    name: '人工锁定卡', avatar: 'manual.png',
    description: '玩家自己改好锁定的卡。', personality: '', scenario: '', first_mes: '',
    tags: [], data: {}
  }
];

const mockDoc = {
  head, body, documentElement: docEl, hidden: false, activeElement: null, readyState: 'complete',
  createElement(tag) { return makeEl(tag); },
  getElementById(id) { return byId[id] || null; },
  querySelector() { return null; }, querySelectorAll() { return []; },
  addEventListener() {}, removeEventListener() {}
};

const sandbox = {
  console, Math, Date, JSON, RegExp, Object, Array, String, Number, Boolean, Error, TypeError, Set, Map, Promise,
  encodeURIComponent, decodeURIComponent, parseInt, parseFloat, isFinite, isNaN,
  innerWidth: 390, innerHeight: 700,
  visualViewport: { width: 390, height: 700, offsetLeft: 0, addEventListener() {} },
  document: mockDoc,
  localStorage: {
    getItem(k) { return storageMap.has(k) ? storageMap.get(k) : null; },
    setItem(k, v) { storageMap.set(k, String(v)); },
    removeItem(k) { storageMap.delete(k); },
    get length() { return storageMap.size; },
    key(i) { return Array.from(storageMap.keys())[i] || null; }
  },
  location: { href: 'http://localhost:8000/', reload() {} },
  navigator: { userAgent: 'Mozilla/5.0 Test' },
  getComputedStyle() { return {}; },
  addEventListener() {}, removeEventListener() {},
  setTimeout() { return nextTimerId++; }, clearTimeout() {},
  setInterval(fn, ms) { const id = nextTimerId++; intervals.set(id, { fn, ms }); return id; },
  clearInterval(id) { intervals.delete(id); },
  MutationObserver: class { observe() {} disconnect() {} },
  AbortController: class { constructor() { this.signal = {}; } abort() {} },
  toastr: { success() {}, warning() {}, error() {}, info() {} },
  SillyTavern: { getContext: () => ({ characters: testCards, selectCharacterById() {} }) },
  fetch: () => Promise.resolve({ ok: false, status: 404, text: () => Promise.resolve(''), json: () => Promise.resolve({}) })
};
sandbox.window = sandbox; sandbox.self = sandbox; sandbox.parent = sandbox; sandbox.globalThis = sandbox;

vm.createContext(sandbox);
vm.runInContext(code, sandbox, { filename: 'index.js' });

// 1. 版本与模块挂载
assert.strictEqual(sandbox.__gachaInstance.version, '8.5.0', '版本应为 8.5.0');
const v850 = sandbox.__gachaV850Internals;
const state = sandbox.__gachaV65Internals.state;
assert(v850 && v850.buildCardProfile850 && v850.parseJson850 && v850.applyItem850, '应完整暴露 v8.5.0 核心函数');
console.log('1. [PASS] v8.5.0 加载成功，活跃定时器:', intervals.size);

// 2. 读卡器：详情页优先 + 世界书只抓 char 角色名条目，不抓状态栏
const card0 = {
  id: 'shenyan.png', name: '沈砚',
  description: testCards[0].description, personality: testCards[0].personality,
  scenario: testCards[0].scenario, firstMes: testCards[0].first_mes, tags: [],
  bookEntries: testCards[0].data.character_book.entries
};
const prof = v850.buildCardProfile850(card0, false);
assert(prof.text.includes('详情人设：'), '应优先包含详情人设');
assert(prof.text.includes('沈砚·人物背景'), '应精准命中 char 角色名世界书条目');
assert(!prof.text.includes('好感度:0'), '应过滤状态栏杂项条目');
console.log('2. [PASS] 智能读卡器：详情页优先 + 精准命中角色名条目:', prof.bookTitles);

// 3. 动态唯一提示词（默认女性玩家）
const prm = v850.buildPrompt850(false);
assert(prm.includes('默认玩家为女性'), '提示词应包含默认女性玩家规则');
assert(prm.includes('JSON 数组'), '提示词应要求标准 JSON 输出');
console.log('3. [PASS] 唯一动态提示词生成正确（长度 ' + prm.length + ' 字）');

// 4. 健壮 JSON 解析（代码块 + 尾逗号 + 1-based 自动对齐）
const rawAi = '```json\n[\n  {"i": 1, "big": "BG", "conf": 90, "tags": ["现代都市", "高冷", "契约婚姻", "胡编乱造词"], "suspect": "", "brief": "高冷豪门契约丈夫雨夜接你回家", "facts": "男主/玩家女/现代都市/契约婚姻", "reason": "唤玩家夫人"},\n]\n```';
const parsed = v850.parseJson850(rawAi, 1);
assert.strictEqual(parsed.length, 1);
assert.strictEqual(parsed[0].i, 0, '1-based 序号应自动对齐为 0');
console.log('4. [PASS] parseJson850 容错解析 + 1-based 自动对齐');

// 5. 安全落盘（防造词 + 保护人工锁定 + 写入一句话简介）
state.summaries['manual.png'] = { tags: ['BL', '古风'], manual: true, manualAt: Date.now() };
const res0 = v850.applyItem850(card0, parsed[0]);
assert.strictEqual(res0.big, 'BG');
assert.strictEqual(res0.isSusp, false);
assert(state.summaries['shenyan.png'].tags.includes('现代都市'), '合法标签应落盘');
assert(!state.summaries['shenyan.png'].tags.includes('胡编乱造词'), '不在标签表里的造词应被护栏拦截');
assert.strictEqual(state.summaries['shenyan.png'].essence, '高冷豪门契约丈夫雨夜接你回家', '一句话简介应写入 essence');

const resManual = v850.applyItem850({ id: 'manual.png', name: '人工锁定卡' }, parsed[0]);
assert.strictEqual(resManual.skippedManual, true, '人工锁定卡绝不能被覆盖');
assert.deepStrictEqual(state.summaries['manual.png'].tags, ['BL', '古风']);
console.log('5. [PASS] applyItem850 防造词 + 写入一句话简介 + 人工锁定绝对保护');

// 6. 跳过酒馆自带标签开关与分桶计数
const mockCardList = [
  card0,
  { id: 'owntag.png', name: '自带标签卡', tags: ['古风', 'BG'] },
  { id: 'manual.png', name: '人工锁定卡', tags: [] }
];
state.classifySkipOwn211 = true;
const ctSkipOn = v850.counts850(mockCardList);
assert.strictEqual(ctSkipOn.skippedOwn, 1, '开启跳过时应跳过 1 张自带标签卡');
assert.strictEqual(ctSkipOn.remain, 0);
assert.strictEqual(ctSkipOn.done, 1);
assert.strictEqual(ctSkipOn.manual, 1);

state.classifySkipOwn211 = false;
const ctSkipOff = v850.counts850(mockCardList);
assert.strictEqual(ctSkipOff.skippedOwn, 0);
assert.strictEqual(ctSkipOff.remain, 1, '关闭跳过时自带标签卡应进入待分');
console.log('6. [PASS] 跳过酒馆自带标签开关与 4 状态分桶计数准确');

// 7. 分类页 UI 渲染断言（预估时长、跳过开关、可疑再分、吐槽改进、日志与同步）
const html = v850.renderClassify850(mockCardList);
assert(html.includes('预估时长'), '分类页应显示预估时长');
assert(html.includes('跳过酒馆自带标签'), '分类页应包含跳过酒馆自带标签开关');
assert(html.includes('可疑再分'), '分类页应包含可疑再分入口');
assert(html.includes('发现分错了？告诉 AI 改进'), '分类页应包含吐槽改进入口');
assert(html.includes('日志与同步'), '分类页应包含日志与同步入口');

// 切换到日志与同步面板断言同步按钮与导出按钮
state.classifyV850.openPanel = 'log';
const logHtml = v850.renderClassify850(mockCardList);
assert(logHtml.includes('同步全部已分类到酒馆'), '应包含同步到酒馆标签按钮');
assert(logHtml.includes('导出完整日志'), '应包含导出完整日志按钮');
console.log('7. [PASS] 新分类页 UI 全部核心控件渲染验证通过');

// 8. 代际切换回收定时器
const beforeT = intervals.size;
sandbox.__gachaGen = (sandbox.__gachaGen || 0) + 999;
for (const [id, item] of Array.from(intervals.entries())) {
  try { item.fn(); } catch (e) {}
}
assert(intervals.size < beforeT, '代际切换后旧代定时器应自动停止');
console.log('8. [PASS] 代际切换定时器自动回收:', beforeT, '->', intervals.size);

console.log('\n✅ v8.5.0 全部 8 项端到端回归测试通过！');
