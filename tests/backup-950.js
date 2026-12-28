/* v8.5.50 常驻回归:备份瘦身/旧胖备份导入/导入校验兜底/存档封顶/抽屉默认只放常用几项。
   源自 2026-12-28 真机 bug:55MB 胖备份导入误报失败(撤销快照 10.7MB 撑爆 localStorage)。
   全部合成数据,不含任何真实备份/密钥。跑法: npm run test:backup */
const fs = require('fs'); const path = require('path'); const crypto = require('crypto');
let JSDOM; try { ({ JSDOM } = require('jsdom')); } catch (e) { ({ JSDOM } = require('../test-env/node_modules/jsdom')); }
const root = path.join(__dirname, '..');
const code = fs.readFileSync(path.join(root, 'index.js'), 'utf8');
const manifest = JSON.parse(fs.readFileSync(path.join(root, 'manifest.json'), 'utf8'));
const pkg = JSON.parse(fs.readFileSync(path.join(root, 'package.json'), 'utf8'));
const versions = JSON.parse(fs.readFileSync(path.join(root, 'versions.json'), 'utf8'));
const releaseState = JSON.parse(fs.readFileSync(path.join(root, 'release-state.json'), 'utf8'));
let p = 0, f = 0;
const ok = (n, c) => { console.log((c ? 'PASS ' : 'FAIL ') + n); c ? p++ : f++; };
const sleep = ms => new Promise(r => setTimeout(r, ms));

function cards12() {
  return Array.from({ length: 12 }, (_, i) => ({
    name: '卡' + i, avatar: 'card' + i + '.png', chat_size: 1000, date_last_chat: Date.now(),
    description: '人设描述。'.repeat(10), personality: '温柔', scenario: '现代', first_mes: '你来了。',
    tags: ['BG', '校园'],
    data: { name: '卡' + i, description: '人设。'.repeat(10), personality: '温柔', scenario: '现代', first_mes: '你来了。', alternate_greetings: [], tags: ['BG', '校园'], extensions: {} }
  }));
}
/* 最小假 IndexedDB:只支持插件用到的 open/onupgradeneeded/transaction/objectStore put/get */
function fakeIdb() {
  const store = new Map();
  const later = fn => setTimeout(fn, 0);
  return {
    open() {
      const req = {};
      later(() => {
        req.result = {
          createObjectStore() {},
          transaction() {
            return { objectStore: () => ({
              put(v, k) { const r = {}; later(() => { store.set(k, JSON.parse(JSON.stringify(v))); r.onsuccess && r.onsuccess(); }); return r; },
              get(k) { const r = {}; later(() => { r.result = store.has(k) ? JSON.parse(JSON.stringify(store.get(k))) : undefined; r.onsuccess && r.onsuccess(); }); return r; }
            }) };
          }
        };
        if (req.onupgradeneeded) req.onupgradeneeded();
        if (req.onsuccess) req.onsuccess();
      });
      return req;
    },
    _store: store
  };
}
function load(storage, opts) {
  opts = opts || {};
  const dom = new JSDOM('<!doctype html><html><head></head><body><div id="chat"></div></body></html>',
    { url: 'http://localhost/', runScripts: 'dangerously', pretendToBeVisual: true });
  const w = dom.window;
  w.matchMedia = w.matchMedia || (q => ({ matches: false, media: q, addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {} }));
  w.IntersectionObserver = class { observe() {} unobserve() {} disconnect() {} };
  w.ResizeObserver = class { observe() {} unobserve() {} disconnect() {} };
  w.SillyTavern = { getContext: () => ({ characters: cards12(), chat: [], tags: [], tag_map: {} }) };
  w.toastr = { success() {}, warning() {}, error() {}, info() {}, clear() {}, options: {} };
  w.fetch = () => Promise.reject(new Error('offline-test'));
  w.eventOn = () => {}; w.eventEmit = () => {};
  if (opts.idb) w.indexedDB = fakeIdb();
  if (storage) Object.keys(storage).forEach(k => { try { w.localStorage.setItem(k, storage[k]); } catch (e) {} });
  if (opts.quota) { /* 模拟小仓库配额:主存档超过限额就抛 QuotaExceededError */
    const orig = w.localStorage.setItem.bind(w.localStorage);
    w.localStorage.setItem = (k, v) => {
      if (k === 'char_gacha_v3' && String(v).length > opts.quota) { const e = new Error('quota'); e.name = 'QuotaExceededError'; throw e; }
      return orig(k, v);
    };
  }
  const sc = w.document.createElement('script'); sc.textContent = code; w.document.body.appendChild(sc);
  return w;
}
const counts = s => [Object.keys(s.owned || {}).length, Object.keys(s.summaries || {}).length,
  Object.keys(s.reviews || {}).length, (s.fortuneLog || []).length].join('/');
function fatState(big) {
  const owned = {}, summaries = {}, reviews = {};
  for (let i = 0; i < 30; i++) owned['card' + i + '.png'] = 1;
  for (let i = 0; i < 40; i++) summaries['card' + i + '.png'] = { tags: ['BG', '校园'], manual: i % 5 === 0 };
  for (let i = 0; i < 5; i++) reviews['card' + i + '.png'] = { stars: 5, text: '好玩' };
  return {
    owned, summaries, reviews, fortuneLog: [{}, {}, {}], total: 99,
    api: { baseUrl: 'https://example.invalid', apiKey: 'synthetic-not-a-key', model: 'm', auto: false },
    customTagRules193: [{ rule: '合成规则' }], uiTheme: 'fresh',
    classifyUndo211: Array.from({ length: 7 }, (_, i) => ({ label: '撤销' + i, at: i, snap: { summaries213: { blob: 'x'.repeat(big) } } })),
    apiLog219: [{ detail: 'y'.repeat(big) }],
    workbench84: { page: 'a', scan: { blob: 'z'.repeat(big) } },
    classifyV850: { logs: [{ t: 'w'.repeat(big) }], feed: [{ t: 'v'.repeat(big) }], batchSize: 4 }
  };
}

(async () => {
  /* ④ 版本一致性 + 三份主文件逐字节相同 + 无指纹门 */
  ok('④版本一致 manifest/package/versions/release-state/index',
    manifest.version === '8.5.50' && pkg.version === '8.5.50' && versions.stable === '8.5.50'
    && releaseState.version === '8.5.50' && code.includes("VERSION='8.5.50'")
    && versions.history[0].version === '8.5.50');
  const md5 = n => crypto.createHash('md5').update(fs.readFileSync(path.join(root, n))).digest('hex');
  ok('④三份主文件逐字节相同', md5('index.js') === md5('gacha-main.js') && md5('index.js') === md5('gacha-v3.js'));
  ok('④无指纹门残留', !/sha256|指纹/.test(code) && !/sha256|指纹/.test(JSON.stringify(manifest) + JSON.stringify(versions)));

  /* ① 导出瘦身:不含撤销/缓存/日志,只一份 state,计数不变 */
  let w = load({ char_gacha_v3: JSON.stringify(fatState(200000)) });
  await sleep(30);
  const exp = w.__gachaV57Internals.exportSettings56();
  ok('①导出只有一份 state(无 settings 重复)', !!exp.state && !('settings' in exp));
  ok('①导出剔除撤销/缓存/日志',
    Array.isArray(exp.state.classifyUndo211) && exp.state.classifyUndo211.length === 0
    && exp.state.apiLog219.length === 0 && !('scan' in exp.state.workbench84)
    && exp.state.classifyV850.logs.length === 0 && exp.state.classifyV850.feed.length === 0);
  ok('①导出计数不变 30/40/5/3', counts(exp.state) === '30/40/5/3' && exp.counts.includes('收藏 30'));
  ok('①导出真数据不少(api/自定义规则/主题在)',
    exp.state.api.model === 'm' && exp.state.customTagRules193.length === 1 && exp.state.uiTheme === 'fresh');
  ok('①导出不瘦身活存档(内存里撤销还在)', w.__gachaSave89.state().classifyUndo211.length > 0);

  /* ② 导入旧胖备份(settings+state 重复+10MB级撤销)成功且计数对上 */
  w = load({ char_gacha_v3: JSON.stringify({ owned: { old: 1 }, summaries: {}, reviews: {}, fortuneLog: [] }) }, { idb: true });
  await sleep(30);
  const fat = fatState(1600000); /* 撤销约 11MB */
  const oldBackup = JSON.stringify({ type: 'gacha-full-backup', version: '8.5.40', at: '2026-12-27T00:00:00Z', counts: 'x', settings: fat, state: fat }, null, 2);
  ok('②胖备份确实胖(>10MB)', oldBackup.length > 10000000);
  await w.__gachaImport86.parse(oldBackup, '合成胖备份');
  await sleep(30);
  w.__gachaImportYes86();
  await sleep(300);
  const box = w.document.getElementById('gacha-import-progress');
  ok('②胖备份导入成功明示', !!box && box.textContent.includes('导入成功'));
  const stored = JSON.parse(w.localStorage.getItem('char_gacha_v3') || '{}');
  ok('②导入后存档计数对上 30/40/5/3', counts(stored) === '30/40/5/3');
  ok('②导入后存档已瘦身(撤销/日志为空)', stored.classifyUndo211.length === 0 && stored.apiLog219.length === 0);

  /* ②b 小仓库配额满:走 IndexedDB 写+读回校验,成功不误报 */
  const bigTrue = fatState(1000);
  for (let i = 0; i < 40; i++) bigTrue.summaries['card' + i + '.png'].note = '长'.repeat(8000); /* 真数据本身超配额模拟 */
  w = load({ char_gacha_v3: JSON.stringify({ owned: { old: 1 }, summaries: {}, reviews: {}, fortuneLog: [] }) },
    { idb: true, quota: 200000 });
  await sleep(30);
  await w.__gachaImport86.parse(JSON.stringify({ type: 'gacha-full-backup', version: '8.5.40', state: bigTrue }), '合成大真数据备份');
  await sleep(30);
  w.__gachaImportYes86();
  await sleep(400);
  const box2 = w.document.getElementById('gacha-import-progress');
  ok('②b配额满走大仓库校验成功(不误报失败)', !!box2 && box2.textContent.includes('导入成功'));
  ok('②b大仓库里计数对上', counts(w.indexedDB._store.get('state').state) === '30/40/5/3');

  /* ③ flushSave 封顶撤销:条数<=5,全量快照只留最新,体积封顶,最新一步保留 */
  w = load({ char_gacha_v3: JSON.stringify({ owned: {}, summaries: {}, reviews: {}, fortuneLog: [] }) });
  await sleep(30);
  const st = w.__gachaSave89.state();
  st.classifyUndo211 = Array.from({ length: 8 }, (_, i) => ({
    label: '步' + i, at: i,
    snap: { summaries213: { blob: 'x'.repeat(300000) }, records213: {}, onlyBig213: [] }
  }));
  w.__gachaSave89.markAllowShrink(); w.__gachaSave89.flush();
  const undo = st.classifyUndo211;
  ok('③撤销封顶条数<=5', undo.length <= 5 && undo.length >= 1);
  ok('③全量快照只留最新一条',
    undo.slice(0, -1).every(u => !u.snap.summaries213) && !!undo[undo.length - 1].snap.summaries213);
  ok('③最新一步保留可撤回', undo[undo.length - 1].label === '步7');
  ok('③撤销体积封顶(<=约1MB)', JSON.stringify(undo).length <= 1000000);

  /* ⑤ 抽屉默认:全新存档只显示常用几项,模式对 */
  const visible = w2 => { const d = w2.__gachaDrawer950, c = d.cfg(); return d.order(c).filter(k => d.show(c, k)); };
  w = load(null); await sleep(30);
  ok('⑤全新存档抽屉只显示常用几项',
    JSON.stringify(visible(w)) === JSON.stringify(['note', 'recentChat', 'love', 'draw', 'review', 'settings']));
  let modes = w.__gachaDrawer950.cfg().modes;
  ok('⑤默认模式 玩后感/抽卡大面板 复核小窗', modes.note === 'large' && modes.draw === 'large' && modes.review === 'mini');

  /* ⑤b 老用户迁移全显签名(没亲手改过)->切新默认 */
  const migShow = {}; ['note','love','floor','recentChat','recentDrawn','draw','journal','review','adjust','feedback','settings','big'].forEach(k => migShow[k] = true);
  w = load({ char_gacha_v3: JSON.stringify({ owned: {}, summaries: {}, reviews: {}, bookmark95: {
    drawerRestore154: 1, drawerDef142: 1, plan104: 1, drawerShow139: migShow,
    drawerOrder139: ['note','love','floor','recentChat','recentDrawn','draw','journal','review','adjust','settings','big'],
    modes: { note: 'mini', review: 'mini', draw: 'mini' } } }) });
  await sleep(30);
  ok('⑤b迁移全显老用户切新默认(不全部显示)',
    JSON.stringify(visible(w)) === JSON.stringify(['note', 'recentChat', 'love', 'draw', 'review', 'settings']));
  modes = w.__gachaDrawer950.cfg().modes;
  ok('⑤b迁移老用户模式切默认', modes.note === 'large' && modes.draw === 'large' && modes.review === 'mini');

  /* ⑤c 已亲手自定义:保持选择和模式,不重置 */
  w = load({ char_gacha_v3: JSON.stringify({ owned: {}, summaries: {}, reviews: {}, bookmark95: {
    drawerRestore154: 1, drawerDef142: 1, plan104: 1,
    drawerShow139: { note: true, floor: true, journal: true, draw: false, review: false, settings: true, love: false, recentChat: false },
    drawerOrder139: ['journal', 'floor', 'note', 'settings', 'draw', 'review', 'love', 'recentChat'],
    modes: { note: 'mini', review: 'large', draw: 'mini' } } }) });
  await sleep(30);
  const visC = visible(w);
  ok('⑤c自定义抽屉保持原样', visC.includes('journal') && visC.includes('floor') && !visC.includes('draw') && !visC.includes('love'));
  modes = w.__gachaDrawer950.cfg().modes;
  ok('⑤c自定义模式保持原样', modes.note === 'mini' && modes.review === 'large' && modes.draw === 'mini');

  console.log(`\nbackup-950: ${p} PASS / ${f} FAIL`);
  process.exit(f ? 1 : 0);
})().catch(e => { console.error('backup-950 crashed:', e); process.exit(1); });
