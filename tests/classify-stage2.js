/* 阶段二分类页极简三栏回归(jsdom虚拟酒馆,无真机/无真实网络)
   栏1一键+试分3张+速度/世界书折叠+异常可疑深池合并;读卡顺序本地预筛→人设证据优先→世界书同名优先跳状态栏/NPC
   栏2理由25字+promptVer→大白话→副API改提示词升版对比采用→按受影响标签+旧promptVer只重分X张跳manual
   栏3主大类5+题材人设关系17默认前10展开,22内置绿点/改过强调色点,aiDesc独立映射零迁移,点胶囊编辑
   跑法: node tests/classify-stage2.js */
const fs = require('fs'); const path = require('path');
let JSDOM; try { ({ JSDOM } = require('jsdom')); } catch (e) { ({ JSDOM } = require('../test-env/node_modules/jsdom')); }
const root = path.join(__dirname, '..');
const code = fs.readFileSync(path.join(root, 'index.js'), 'utf8');
let p = 0, f = 0;
const ok = (n, c, extra) => { console.log((c ? 'PASS ' : 'FAIL ') + n + (extra ? ' | ' + extra : '')); c ? p++ : f++; };
const sleep = ms => new Promise(r => setTimeout(r, ms));

function mkCard(name, avatar, desc, extra) {
  return Object.assign({
    name, avatar, description: desc || '', personality: '温柔', scenario: '现代都市',
    first_mes: '你来了。', tags: [],
    data: { name, description: desc || '', personality: '温柔', scenario: '现代都市', first_mes: '你来了。', alternate_greetings: [], tags: [], extensions: {} },
  }, extra || {});
}

function load(cards, seed, chatResponder) {
  const dom = new JSDOM('<!doctype html><html><head></head><body><div id="chat"></div></body></html>',
    { url: 'http://localhost/', runScripts: 'dangerously', pretendToBeVisual: true });
  const w = dom.window;
  w.matchMedia = q => ({ matches: false, media: q, addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {} });
  w.IntersectionObserver = class { observe() {} unobserve() {} disconnect() {} };
  w.ResizeObserver = w.IntersectionObserver;
  w.SillyTavern = { getContext: () => ({ characters: cards, chat: [], tags: [], tag_map: {} }) };
  w.toastr = { success() {}, warning() {}, error() {}, info() {}, clear() {}, options: {} };
  w.__chatCalls = [];
  w.fetch = (url, opt) => {
    const u = String(url);
    if (u.includes('/chat/completions')) {
      const body = JSON.parse(opt.body);
      w.__chatCalls.push(body);
      const content = chatResponder(body);
      return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({ choices: [{ message: { content } }], usage: { total_tokens: 10 } }), text: () => Promise.resolve(content) });
    }
    return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({}), text: () => Promise.resolve('tok') });
  };
  try { w.localStorage.setItem('char_gacha_v3', JSON.stringify(seed)); } catch (e) {}
  const sc = w.document.createElement('script'); sc.textContent = code; w.document.body.appendChild(sc);
  return w;
}
const classifyResp = body => {
  const user = body.messages[1].content;
  const n = (user.match(/^\d+\. 【/gm) || []).length || 1;
  return JSON.stringify(Array.from({ length: n }, (_, i) => ({
    i, big: 'BG', conf: 90, tags: ['校园'], suspect: '', brief: '简介',
    facts: '男主与女性玩家', reason: '校园学长与女主同校日常证据非常明确无可争议啊啊啊',
  })));
};

(async () => {
  /* ---- 静态红线 ---- */
  ok('红线char_gacha_v3键保留', code.includes("var KEY = 'char_gacha_v3'"));
  ok('红线gacha_backup89保留', code.includes('gacha_backup89'));
  ok('零新增important(总数不增)', (code.match(/!important/g) || []).length <= 2178, 'count=' + (code.match(/!important/g) || []).length);
  ok('无末尾覆盖新层(分类渲染仍是renderClassify850一处)', (code.match(/function renderClassify850/g) || []).length === 1);
  ok('版本号8.5.44', JSON.parse(fs.readFileSync(path.join(root, 'manifest.json'), 'utf8')).version === '8.5.44');

  const cards = [
    mkCard('阿澈', 'a.png', '阿澈是大学学长，与女主同校，校园日常。'.repeat(6)),
    mkCard('空白君', 'empty.png', '', { personality: '', scenario: '', first_mes: '', data: { name: '空白君', description: '', personality: '', scenario: '', first_mes: '', alternate_greetings: [], tags: [], extensions: {} } }),
    mkCard('旧错卡', 'old.png', '妹妹在大学读书，男主在公司上班。'.repeat(6)),
    mkCard('人工卡', 'man.png', '校园学长。'.repeat(10)),
    mkCard('豪门卡', 'rich.png', '豪门联姻。'.repeat(10)),
    mkCard('新版卡', 'new.png', '校园学长。'.repeat(10)),
  ];
  const seed = {
    uiTheme: 'fresh', guideSeen902: 1,
    api: { baseUrl: 'https://api.example/v1', apiKey: 'k', model: 'm', auto: false },
    summaries: {
      'old.png': { tags: ['BG', '校园'], manual: false, judge: { v850: 1, promptVer: 1, conf: 80, ev: '校园', facts: '妹妹大学' } },
      'man.png': { tags: ['BG', '校园'], manual: true, judge: { v850: 1, promptVer: 1 } },
      'rich.png': { tags: ['BG', '豪门'], manual: false, judge: { v850: 1, promptVer: 1, facts: '联姻' } },
      'new.png': { tags: ['BG', '校园'], manual: false, judge: { v850: 1, promptVer: 2, facts: '同校' } },
    },
    owned: {}, reviews: {},
  };
  let w = load(cards, seed, classifyResp);
  await sleep(500);
  const I = w.__gachaV850Internals;
  ok('internals齐', !!I && !!I.renderClassify850 && !!I.localPrescreen852 && !!I.evidencePick852);
  const st = () => I.st850();
  const state = I.state || w.__gachaSave89.state();

  /* ---- 栏3词表默认态 ---- */
  let html = I.renderClassify850();
  ok('三栏齐', html.includes('data-col852="1"') && html.includes('data-col852="2"') && html.includes('data-col852="3"'));
  ok('栏1一键+试分3张+深池合并入口', html.includes('一键开始分类') && html.includes('试分3张') && html.includes('异常可疑深池'));
  ok('栏1速度/世界书折叠默认收起', html.includes('速度 / 世界书') && !html.includes('分类速度三档'));
  ok('渲染零important', !html.includes('!important'));
  ok('主大类5全显', ['BG', 'BL', 'GL', '多人群像', '系统工具卡'].every(t => html.includes('>' + t + '<') || html.includes(t)));
  ok('小词表默认前10(病娇在/温柔不在)', html.includes('病娇') && !html.includes('>温柔<'));
  ok('内置绿点', html.includes('#2e9e5b'));
  ok('展开按钮在', html.includes('展开全部词表'));
  w.__gacha850('vocabMore');
  await sleep(150);
  html = I.renderClassify850();
  ok('展开后17全显+其余词表+加标签', html.includes('>温柔<') && html.includes('替身') && html.includes('其余词表') && html.includes('添加自定义标签'));
  ok('扁平词表保留(玩法等旧标签还在)', html.includes('甜宠') || html.includes('娱乐圈'));
  w.__gacha850('vocabMore'); await sleep(100);

  /* ---- aiDesc点胶囊编辑:独立映射零迁移+升版+强调色点 ---- */
  const schemeBefore = JSON.stringify(state.classifyScheme206 || {});
  const verBefore = st().promptVer;
  const box = w.document.createElement('div');
  box.innerHTML = '<textarea id="g852-aidesc-ta">学校是主舞台且男女主同校才贴</textarea>';
  w.document.body.appendChild(box);
  w.__gacha850('saveAiDesc', '校园');
  await sleep(150);
  ok('aiDesc存独立映射', st().aiDesc['校园'] === '学校是主舞台且男女主同校才贴');
  ok('改口径提示词升版', st().promptVer === verBefore + 1, verBefore + '->' + st().promptVer);
  ok('scheme206零迁移未动', JSON.stringify(state.classifyScheme206 || {}) === schemeBefore);
  ok('新口径进提示词', I.buildPrompt850(false).includes('校园(学校是主舞台且男女主同校才贴)'));
  html = I.renderClassify850();
  ok('改过胶囊强调色点', html.includes('var(--g-accent'));
  w.__gacha850('resetAiDesc', '校园'); await sleep(100);
  ok('恢复默认口径', !st().aiDesc['校园'] && I.aiDescOf852('校园', '') === I.builtinDesc852('校园'));

  /* ---- 读卡顺序 ---- */
  const longTxt = '日常闲聊。'.repeat(90) + '关键证据：他是女主的校园学长，两人同校。' + '后续。'.repeat(30);
  const picked = I.evidencePick852(longTxt, 750);
  ok('人设不死截400(>400且尾部证据句保留)', picked.length > 400 && picked.length <= 750 && picked.includes('校园学长'), 'len=' + picked.length);
  ok('本地预筛倾向', I.localPrescreen852({ name: 'x', description: '多男主修罗场，几位可攻略对象' }).hints.join('').includes('多人群像'));
  ok('本地预筛空白', I.localPrescreen852({ name: 'x', description: '', personality: '', scenario: '', firstMes: '', tags: [] }).empty === true);
  const bookCard = {
    name: '阿澈', description: '学长', personality: '', scenario: '', firstMes: '', tags: [],
    bookEntries: [
      { name: '阿澈状态栏', content: '状态栏内容不该读' },
      { name: 'NPC路人甲', content: '配角内容不该读' },
      { name: '世界设定', content: '现代都市背景设定' },
      { name: '阿澈', content: '阿澈本体人设同名条目' },
    ],
  };
  const bk = I.pickBook850(bookCard, 4, 1150);
  ok('世界书同名最高优先', bk.titles[0] === '阿澈', bk.titles.join('/'));
  ok('跳状态栏/NPC', !bk.text.includes('不该读') && bk.titles.every(t => !/状态栏|NPC/.test(t)));
  st().bookMode = 'off';
  ok('世界书可关', I.pickBook850(bookCard, 4, 1150).text === '');
  st().bookMode = 'key';
  const prof = I.buildCardProfile850(Object.assign({}, bookCard, { description: '多男主修罗场。' + '日常。'.repeat(80) + '他是校园学长。' }), false);
  ok('读卡顺序预筛→人设→世界书', prof.text.indexOf('本地预筛') === 0 && prof.text.indexOf('详情人设') > 0 && prof.text.indexOf('【世界书·阿澈】') > prof.text.indexOf('详情人设'));

  /* ---- 理由25字+promptVer落盘,manual跳过 ---- */
  const parsed = I.parseJson850(JSON.stringify([{ i: 0, big: 'BG', conf: 90, tags: ['校园'], reason: '一二三四五六七八九十一二三四五六七八九十一二三四五六七八九十' }]), 1);
  ok('理由截25字', parsed[0].reason.length === 25);
  const manBefore = JSON.stringify(state.summaries['man.png']);
  const resMan = I.applyItem850({ id: 'man.png', name: '人工卡' }, parsed[0]);
  ok('manual永不覆盖', resMan.skippedManual === true && JSON.stringify(state.summaries['man.png']) === manBefore);
  const res1 = I.applyItem850({ id: 'a.png', name: '阿澈' }, parsed[0]);
  ok('落盘带promptVer', state.summaries['a.png'].judge.promptVer === st().promptVer && res1.promptVer === st().promptVer);

  /* ---- 异常/可疑拆分计数 ---- */
  state.summaries['rich.png'].judge = { v850: 1, review: 1, suspect: '请求失败:HTTP 500', promptVer: 1 };
  const ct = I.counts850();
  ok('深池拆异常/可疑', ct.fail === 1 && ct.susp === ct.fail + ct.suspPure, JSON.stringify({ susp: ct.susp, fail: ct.fail, pure: ct.suspPure }));

  /* ---- 速度三档 ---- */
  w.__gacha850('speed', 'eco'); await sleep(100);
  ok('速度省电档生效', I.speedTier852() === 'eco' && w.localStorage.getItem('gacha_gate_limit901') === '1');
  w.__gacha850('speed', 'fast'); await sleep(100);
  ok('速度极速档生效', I.speedTier852() === 'fast' && w.localStorage.getItem('gacha_gate_limit901') === '4');
  w.__gacha850('speed', 'balanced'); await sleep(100);

  /* ---- 纠错闭环E2E:升版揪旧错只重分X张 ---- */
  const verNow = st().promptVer; /* aiDesc改+恢复已升两次 */
  state.summaries['new.png'].judge.promptVer = verNow + 1; /* 已是未来版,不揪 */
  state.summaries['a.png'].judge.promptVer = verNow + 1; /* 上面单测分好的也算新版,不揪 */
  st().rulePreview = { rawText: '妹妹读大学不算校园', rule: '配角上学不贴校园,主舞台在学校才贴', filterTags: ['校园'], filterKeywords: ['大学'], fromVer: verNow, toVer: verNow + 1, rows: [] };
  I.confirmRuleAndScanOld851();
  await sleep(100);
  ok('采用升版', st().promptVer === verNow + 1);
  const pf = st().pendingFix;
  ok('按受影响标签+旧promptVer揪旧错', !!pf && pf.candidates.length === 1 && pf.candidates[0].id === 'old.png',
    pf ? pf.candidates.map(c => c.id).join(',') : 'none');
  ok('manual/无关标签/新版卡不揪', !!pf && !pf.candidates.some(c => ['man.png', 'rich.png', 'new.png'].includes(c.id)));
  html = I.renderClassify850();
  ok('栏2只重分X张文案', html.includes('只重分这 1 张'));
  const callsBefore = w.__chatCalls.length;
  w.__gacha850('applyFix');
  await sleep(900);
  ok('只重分1张只发1批请求', w.__chatCalls.length === callsBefore + 1, 'calls=' + (w.__chatCalls.length - callsBefore));
  ok('旧错重分后盖新promptVer', state.summaries['old.png'].judge.promptVer === verNow + 1);
  ok('重分不碰manual', JSON.stringify(state.summaries['man.png']) === manBefore);

  /* ---- 一键分类:空白卡预筛免发请求 ---- */
  delete state.summaries['a.png'];
  const calls2 = w.__chatCalls.length;
  I.startRun850('normal');
  await sleep(1200);
  const sentText = w.__chatCalls.slice(calls2).map(b => b.messages[1].content).join('\n');
  ok('一键分类真发请求', w.__chatCalls.length > calls2);
  ok('空白卡不发请求进深池', !sentText.includes('空白君') && /空白卡/.test((state.summaries['empty.png'] || {}).judge?.suspect || ''));
  ok('一键分好带promptVer+理由25', state.summaries['a.png'].judge.promptVer === st().promptVer && state.summaries['a.png'].judge.ev.length <= 25);
  ok('成果流带提示词版本', (st().feed[0] || {}).promptVer === st().promptVer);

  /* ---- 三皮肤渲染不崩+变量跟随 ---- */
  for (const theme of ['fresh', 'night', 'sakura']) {
    state.uiTheme = theme;
    const hh = I.renderClassify850();
    ok('皮肤' + theme + '三栏渲染', hh.includes('data-col852="3"') && hh.includes('var(--g-') && !hh.includes('!important'));
  }

  console.log('classify-stage2: ' + p + ' PASS / ' + f + ' FAIL');
  process.exit(f ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
