/* v911 阶段1发布流虚拟酒馆回归：本体一份 index.js + gacha-main/gacha-v3 跳板。
   模拟 GitHub 仓库文件服务（fetch 桩按 URL 路由到本地文件/备份），在 jsdom 里真跑旧版代码更新：
   ①8.5.40 测试版通道不刷新更新→拉跳板→跳板验指纹拉本体→8.5.46，大仓库存的是本体不是跳板
   ②8.5.40 稳定通道不装测试版；切测试版后能更新
   ③稳定通道指定版安装（stableUpdate910→applyVersionEntry）只装稳定版不串 beta
   ④锁定旧版救援：本体比锁定版新→救援按钮→不刷新更新到最新
   ⑤跳板直拉（脚本版/救援脚本路径）+ 本体拉不到时重试/关闭可见、当前版不动
   ⑥半成品：发布标记在/清单先公告但跳板旧/跳板新但本体旧，旧版都装不上半成品
   ⑦新版发布标记守卫：publishing 版本拒绝安装
   跑法: npm run test:release（jsdom devDependency，本地未装时回退 test-env） */
const fs = require('fs'); const path = require('path'); const crypto = require('crypto');
let JSDOM; try { ({ JSDOM } = require('jsdom')); } catch (e) { ({ JSDOM } = require('../test-env/node_modules/jsdom')); }
const ROOT = path.join(__dirname, '..');
const read = (p) => fs.readFileSync(path.join(ROOT, p), 'utf8');
const NEW_INDEX = read('index.js'), SHIM = read('gacha-main.js');
const MANIFEST = read('manifest.json'), VERSIONS = read('versions.json');
const OLD40 = read('backups/v8.5.40/index.js'), OLD39 = read('backups/v8.5.39/index.js');
const versionsObj = JSON.parse(VERSIONS);
const STABLE_REF = versionsObj.history.find(h => h.version === versionsObj.stable).ref;
let p = 0, f = 0;
const ok = (n, c, extra) => { console.log((c ? 'PASS ' : 'FAIL ') + n + (extra ? ' | ' + extra : '')); c ? p++ : f++; };
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function waitFor(fn, timeout = 8000) {
  const t0 = Date.now();
  while (Date.now() - t0 < timeout) { try { if (fn()) return true; } catch (e) {} await sleep(50); }
  return false;
}

/* 模拟仓库：main = 新版文件；钉住 ref / v8.5.39 / backups = 8.5.39 备份；可覆盖任意文件模拟半成品 */
function makeRepo(overrides = {}) {
  const files = {
    'index.js': NEW_INDEX, 'gacha-main.js': SHIM, 'gacha-v3.js': SHIM,
    'manifest.json': MANIFEST, 'versions.json': VERSIONS,
    'backups/v8.5.39/index.js': OLD39, 'backups/v8.5.39/gacha-main.js': OLD39,
    'backups/v8.5.40/index.js': OLD40, 'backups/v8.5.40/gacha-main.js': OLD40,
  };
  Object.assign(files, overrides);
  const log = [];
  function resolve(url) {
    const u = String(url);
    let m = u.match(/contents\/(.+?)\?ref=([^&]+)/);
    if (m) return { file: decodeURIComponent(m[1]), ref: decodeURIComponent(m[2]) };
    m = u.match(/raw\.githubusercontent\.com\/[^/]+\/[^/]+\/([^/]+)\/(.+?)(?:\?|$)/);
    if (m) return { file: m[2], ref: m[1] };
    m = u.match(/jsdelivr\.net\/gh\/[^/]+\/[^/@]+@([^/]+)\/(.+?)(?:\?|$)/);
    if (m) return { file: m[2], ref: m[1] };
    return null;
  }
  const fetchStub = (url) => {
    const u = String(url); log.push(u);
    if (u.includes('/csrf-token') || u.includes('/api/extensions/update')) {
      return Promise.resolve({ ok: false, status: 404, headers: { get: () => null }, text: () => Promise.resolve(''), json: () => Promise.reject(new Error('no')) });
    }
    const r = resolve(u);
    let body = null;
    if (r) {
      if (r.ref === 'main') body = files[r.file];
      else if (r.ref === STABLE_REF || r.ref === 'v8.5.39') body = (r.file === 'index.js' || r.file === 'gacha-main.js') ? OLD39 : files[r.file];
      else if (overrides['@' + r.ref + '/' + r.file] != null) body = overrides['@' + r.ref + '/' + r.file];
    }
    if (body == null) return Promise.resolve({ ok: false, status: 404, headers: { get: () => null }, body: null, text: () => Promise.resolve('Not Found'), json: () => Promise.reject(new Error('404')) });
    return Promise.resolve({
      ok: true, status: 200, body: null,
      headers: { get: (h) => h.toLowerCase() === 'content-length' ? String(Buffer.byteLength(body)) : null },
      text: () => Promise.resolve(body),
      json: () => Promise.resolve(JSON.parse(body)),
    });
  };
  return { fetchStub, log, files };
}

/* 最小 IndexedDB 假实现（跨窗口共享同一 Map，模拟同一浏览器档案刷新） */
function makeIDB(shared = new Map()) {
  return {
    open() {
      const req = {};
      setTimeout(() => {
        req.result = {
          createObjectStore() {},
          transaction() {
            return { objectStore: () => ({
              get(k) { const r = {}; setTimeout(() => { r.result = shared.get(k); r.onsuccess && r.onsuccess(); }, 0); return r; },
              put(v, k) { const r = {}; setTimeout(() => { shared.set(k, v); r.onsuccess && r.onsuccess(); }, 0); return r; },
              delete(k) { const r = {}; setTimeout(() => { shared.delete(k); r.onsuccess && r.onsuccess(); }, 0); return r; },
            }) };
          },
        };
        req.onsuccess && req.onsuccess();
      }, 0);
      return req;
    },
    _shared: shared,
  };
}

function cards() {
  return ['阿澈', '沈默', '顾长安'].map((name, i) => ({
    name, avatar: 'card' + i + '.png', chat_size: 1000, date_last_chat: Date.now(),
    description: name + '的人设。'.repeat(6), personality: '温柔', scenario: '现代', first_mes: '你来了。',
    tags: ['BG', '校园'],
    data: { name, description: name + '的人设。', personality: '温柔', scenario: '现代', first_mes: '你来了。', alternate_greetings: [], tags: ['BG'], extensions: {} },
  }));
}

function loadTavern(code, repo, opts = {}) {
  const dom = new JSDOM('<!doctype html><html><head></head><body><div id="chat"></div></body></html>',
    { url: 'http://localhost/', runScripts: 'dangerously', pretendToBeVisual: true });
  const w = dom.window;
  w.matchMedia = q => ({ matches: false, media: q, addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {} });
  w.IntersectionObserver = class { observe() {} unobserve() {} disconnect() {} };
  w.ResizeObserver = class { observe() {} unobserve() {} disconnect() {} };
  w.SillyTavern = { getContext: () => ({ characters: cards(), chat: [], tags: [], tag_map: {} }) };
  w.__toasts = [];
  w.toastr = { success: m => w.__toasts.push(m), warning: m => w.__toasts.push(m), error: m => w.__toasts.push(m), info: m => w.__toasts.push(m), clear() {}, options: {} };
  w.fetch = repo.fetchStub;
  try { Object.defineProperty(w, 'crypto', { value: crypto.webcrypto, configurable: true }); } catch (e) {} /*模拟https/localhost安全上下文的crypto.subtle*/
  w.TextEncoder = TextEncoder; w.TextDecoder = TextDecoder;
  w.indexedDB = opts.idb || makeIDB();
  if (opts.storage) Object.keys(opts.storage).forEach(k => { try { w.localStorage.setItem(k, opts.storage[k]); } catch (e) {} });
  const sc = w.document.createElement('script'); sc.textContent = code; w.document.body.appendChild(sc);
  return w;
}
const ver = w => w.__gachaInstance && w.__gachaInstance.version;
/* 真实流程：开面板先查清单（versionsData 填充）再点更新；守卫按缓存清单判目标 */
async function refreshList(w, repo) {
  const before = repo.log.filter(u => u.includes('versions.json')).length;
  w.__gachaRefreshVersions();
  await waitFor(() => repo.log.filter(u => u.includes('versions.json')).length > before);
  await sleep(450);
}
const codeFetches = repo => repo.log.filter(u => /(index|gacha-main|gacha-v3)\.js/.test(u));

(async () => {
  /* 静态不变量 */
  ok('跳板带标记且>=100万字符(旧版大小校验)', SHIM.includes('__gachaShim911') && SHIM.length >= 1000000, SHIM.length + ' chars');
  ok('本体与跳板不同文件', NEW_INDEX !== SHIM && NEW_INDEX.length > 2500000); /*阶段C Base64外置后本体约278万字符*/
  ok('稳定版仍8.5.39/测试版8.5.48', versionsObj.stable === '8.5.39' && versionsObj.beta === '8.5.48');

  /* ① 旧版 8.5.40 测试版通道不刷新更新 */
  {
    const repo = makeRepo(); const idb = makeIDB();
    const w = loadTavern(OLD40, repo, { idb, storage: { gacha_channel_pref910: 'beta' } });
    ok('①旧版8.5.40已运行', ver(w) === '8.5.40', ver(w));
    await refreshList(w, repo);
    w.__gachaUpdate121('hot');
    const done = await waitFor(() => ver(w) === '8.5.48');
    ok('①旧版不刷新更新到8.5.48(经跳板)', done, 'instance=' + ver(w) + ' fetches=' + codeFetches(repo).length);
    ok('①旧版拉的是gacha-main跳板', repo.log.some(u => u.includes('gacha-main.js')));
    ok('①跳板拉的是index本体', repo.log.some(u => /\/index\.js/.test(u)));
    await sleep(300);
    const hot = idb._shared.get('hotcode93');
    ok('①大仓库存的是本体不是跳板(刷新不经跳板)', !!hot && hot.version === '8.5.48' && hot.code.length > 2500000 && !hot.code.startsWith('// 今日翻牌 · 向后兼容跳板'), hot && (hot.version + '/' + hot.code.length));
    w.__gachaOpen(); await sleep(80);
    ok('①更新后能开面板', !!w.document.getElementById('gacha-overlay') || !!w.document.getElementById('gacha-modal'));
    w.close();
  }

  /* ② 稳定通道不串测试版 + 切通道 */
  {
    const repo = makeRepo();
    const w = loadTavern(OLD40, repo, { storage: { gacha_channel_pref910: 'stable' } });
    w.__gachaUpdate121('hot'); await sleep(600);
    ok('②稳定通道不装测试版8.5.46', ver(w) === '8.5.40', ver(w));
    ok('②稳定通道没拉代码文件', codeFetches(repo).length === 0, codeFetches(repo).join(','));
    w.__gachaChannel('beta');
    ok('②切测试版通道记住选择', w.localStorage.getItem('gacha_channel_pref910') === 'beta');
    await refreshList(w, repo);
    w.__gachaUpdate121('hot');
    ok('②切测试版后更新到8.5.48', await waitFor(() => ver(w) === '8.5.48'), ver(w));
    w.close();
  }

  /* ③ 稳定通道指定版安装只装稳定版（构造 stable=8.5.45/beta=8.5.46 的未来清单） */
  {
    const vFuture = JSON.parse(VERSIONS);
    vFuture.stable = '8.5.44'; vFuture.beta = '8.5.46';
    vFuture.history.find(h=>h.version==='8.5.44').ref = 'stabletestref';
    const repo = makeRepo({ 'versions.json': JSON.stringify(vFuture), '@stabletestref/index.js': read('backups/v8.5.44/index.js'), '@stabletestref/gacha-main.js': read('backups/v8.5.44/gacha-main.js') });
    const w = loadTavern(OLD40, repo, { storage: { gacha_channel_pref910: 'stable' } });
    /* 先刷新清单让 tiers 认到 stable=8.5.45，再点更新走 stableUpdate910 */
    w.__gachaRefreshVersions();
    await waitFor(() => repo.log.some(u => u.includes('versions.json')));
    await sleep(400);
    w.__gachaUpdate121('hot');
    ok('③稳定通道只装稳定版8.5.44不串beta8.5.46', await waitFor(() => ver(w) === '8.5.44'), ver(w));
    w.close();
  }

  /* ④ 锁定旧版救援 */
  {
    const repo = makeRepo();
    const w = loadTavern(NEW_INDEX, repo, {
      storage: {
        gacha_version_lock: '8.5.39',
        gacha_main_cache: JSON.stringify({ version: '8.5.39', code: OLD39, locked: true }),
      },
    });
    await sleep(200);
    ok('④无指纹锁定缓存照常运行8.5.39(指纹已删)+救援在', ver(w) === '8.5.39', ver(w));
    const btn = w.document.getElementById('gacha-unlock-btn');
    ok('④救援按钮出现(不刷新/刷新两个选项)', !!btn && !!w.document.getElementById('gacha-unlock-reload100') && !!w.document.getElementById('gacha-unlock-close'));
    if (btn) btn.click();
    ok('④救援不刷新更新到8.5.48', await waitFor(() => ver(w) === '8.5.48'), ver(w));
    w.close();
  }

  /* ⑤ 跳板直拉 + 失败退出 */
  {
    const repo = makeRepo();
    const w = loadTavern(SHIM, repo, {});
    ok('⑤跳板直拉本体运行8.5.48(脚本版/救援路径)', await waitFor(() => ver(w) === '8.5.48'), ver(w));
    ok('⑤跳板加载条已消失', !w.document.getElementById('gacha-shim911'));
    w.close();
  }
  {
    const repo = makeRepo({ 'index.js': null });
    delete repo.files['index.js'];
    const w = loadTavern(SHIM, repo, {});
    const pill = await waitFor(() => {
      const el = w.document.getElementById('gacha-shim911');
      return el && el.textContent.includes('没拉下来');
    });
    ok('⑤本体拉不到出失败条(重试+关闭可见)', pill && w.document.getElementById('gacha-shim911').textContent.includes('重试拉新版'));
    ok('⑤失败时没乱装版本', !ver(w), String(ver(w)));
    const btns = w.document.querySelectorAll('#gacha-shim911 button');
    btns[1].click(); await sleep(50);
    ok('⑤关闭按钮能关掉失败条不困人', !w.document.getElementById('gacha-shim911'));
    w.close();
  }

  /* ⑥ 半成品状态 */
  {
    /* 6a 发布标记在、beta 未公告：旧版不更新 */
    const vPub = JSON.parse(VERSIONS);
    vPub.beta = '8.5.40'; vPub.history = vPub.history.filter(h => h.version !== '8.5.45');
    vPub.publishing = { version: '8.5.45', since: 'test' };
    const repo = makeRepo({ 'versions.json': JSON.stringify(vPub) });
    const w = loadTavern(OLD40, repo, { storage: { gacha_channel_pref910: 'beta' } });
    await refreshList(w, repo);
    w.__gachaUpdate121('hot'); await sleep(700);
    ok('⑥a发布中未公告旧版不拉半成品', ver(w) === '8.5.40' && codeFetches(repo).length === 0, ver(w));
    w.close();
  }
  {
    /* 6b 清单已公告但跳板还是旧版（提交顺序错了的极端）：旧版校验拒绝，留在原版 */
    const repo = makeRepo({ 'gacha-main.js': OLD40, 'gacha-v3.js': OLD40 });
    const w = loadTavern(OLD40, repo, { storage: { gacha_channel_pref910: 'beta' } });
    await refreshList(w, repo);
    w.__gachaUpdate121('hot');
    await sleep(2500);
    ok('⑥b跳板旧版时拒绝安装留在8.5.40', ver(w) === '8.5.40' && codeFetches(repo).length > 0, ver(w) + ' codeFetches=' + codeFetches(repo).length);
    w.close();
  }
  {
    /* 6c 跳板新但本体旧：跳板拒绝运行旧本体冒充新版 */
    const repo = makeRepo({ 'index.js': OLD40 });
    const w = loadTavern(SHIM, repo, {});
    const pill = await waitFor(() => {
      const el = w.document.getElementById('gacha-shim911');
      return el && el.textContent.includes('没拉下来');
    });
    ok('⑥c本体未传完跳板拒绝+可重试/关闭', pill && !ver(w), String(ver(w)));
    w.close();
  }

  /* ⑦ 新版发布标记守卫（未来 8.5.46 发布中） */
  {
    const vPub = JSON.parse(VERSIONS);
    vPub.stable = '8.5.49'; vPub.beta = '8.5.49'; vPub.publishing = { version: '8.5.49', since: 'test' }; /*测试版已删,只剩稳定版发布守卫*/
    const repo = makeRepo({ 'versions.json': JSON.stringify(vPub) });
    const w = loadTavern(NEW_INDEX, repo, { storage: { gacha_channel_pref910: 'stable' } });
    w.__gachaRefreshVersions(); await sleep(500);
    repo.log.length = 0;
    w.__gachaUpdate121('hot'); await sleep(700);
    ok('⑦新版拒绝安装publishing版本', ver(w) === '8.5.48' && codeFetches(repo).length === 0, ver(w) + ' toasts=' + w.__toasts.slice(-1));
    w.close();
  }

  console.log(`release-911: ${p} PASS / ${f} FAIL`);
  process.exit(f ? 1 : 0);
})().catch(e => { console.error('release-911 ERROR', e); process.exit(1); });
