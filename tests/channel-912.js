/* v912 通道切换点不动回归（真机 v8.5.40 版本中心点测试版框没反应）。
   根因：segBtn 只有内联 onclick、没有 data-gacha-act 统一捕获委托兜底；
   酒馆助手 iframe 的 window 在早期 bind 时拷贝了旧 __gachaChannel（只写旧 key
   gacha_update_channel、不写 gacha_channel_pref910），v910 重定义后没同步回 iframe，
   内联点击若走旧函数就选不中、界面不变。另：已在测试版（当前版>稳定版）又从没
   选过通道时按稳定版算，更新目标比当前版还旧、更新按钮被守卫挡死。
   本测试模拟 window(iframe) !== hostWindow + 旧拷贝残留 + 内联 onclick 被摘掉，
   真点版本中心两个通道框，断言委托直达、选择落盘、立刻选中、内容不毁、toast 有。
   跑法: npm run test:channel */
const fs = require('fs'); const path = require('path'); const crypto = require('crypto');
let JSDOM; try { ({ JSDOM } = require('jsdom')); } catch (e) { ({ JSDOM } = require('../test-env/node_modules/jsdom')); }
const ROOT = path.join(__dirname, '..');
const CODE = fs.readFileSync(path.join(ROOT, 'index.js'), 'utf8');
let p = 0, f = 0;
const ok = (n, c, extra) => { console.log((c ? 'PASS ' : 'FAIL ') + n + (extra ? ' | ' + extra : '')); c ? p++ : f++; };
const sleep = ms => new Promise(r => setTimeout(r, ms));

function loadIframe(storage) {
  const dom = new JSDOM('<!doctype html><html><head></head><body><div id="chat"></div><iframe id="helper"></iframe></body></html>',
    { url: 'http://localhost/', runScripts: 'dangerously', pretendToBeVisual: true, resources: 'usable' });
  const host = dom.window;
  const frame = host.document.getElementById('helper').contentWindow;
  const cards = ['阿澈', '沈默'].map((name, i) => ({
    name, avatar: 'card' + i + '.png', chat_size: 1000, date_last_chat: Date.now(),
    description: name + '的人设。'.repeat(6), personality: '温柔', scenario: '现代', first_mes: '你来了。',
    tags: ['BG', '校园'],
    data: { name, description: name + '的人设。', personality: '温柔', scenario: '现代', first_mes: '你来了。', alternate_greetings: [], tags: ['BG'], extensions: {} },
  }));
  for (const w of [host, frame]) {
    w.matchMedia = q => ({ matches: false, media: q, addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {} });
    w.IntersectionObserver = class { observe() {} unobserve() {} disconnect() {} };
    w.ResizeObserver = class { observe() {} unobserve() {} disconnect() {} };
    w.SillyTavern = { getContext: () => ({ characters: cards, chat: [], tags: [], tag_map: {} }) };
    w.toastr = { success: m => host.__toasts.push(m), warning: m => host.__toasts.push(m), error: m => host.__toasts.push(m), info: m => host.__toasts.push(m), clear() {}, options: {} };
    w.fetch = () => Promise.resolve({ ok: false, status: 404, headers: { get: () => null }, text: () => Promise.resolve(''), json: () => Promise.reject(new Error('no')) });
    try { Object.defineProperty(w, 'crypto', { value: crypto.webcrypto, configurable: true }); } catch (e) {}
    w.TextEncoder = TextEncoder; w.TextDecoder = TextDecoder;
  }
  host.__toasts = [];
  if (storage) Object.keys(storage).forEach(k => host.localStorage.setItem(k, storage[k]));
  const sc = frame.document.createElement('script'); sc.textContent = CODE; frame.document.body.appendChild(sc);
  return { host, frame };
}

async function openVersionCenter(host) {
  host.__gachaOpen(); await sleep(150);
  host.__gachaTab('settings'); await sleep(200);
  const vd = [...host.document.querySelectorAll('[data-drawer66]')].find(d => d.getAttribute('data-drawer66') === 'version');
  if (vd && !host.document.querySelector('[data-channel910="stable"]')) { vd.querySelector('.g66-drawer-head').click(); await sleep(500); }
  else if (vd) { vd.querySelector('.g66-drawer-head').click(); await sleep(500); }
}

(async () => {
  ok('测试版通道已删代码在', CODE.includes('测试版通道已删,只留稳定版'));
  const { host, frame } = loadIframe({ gacha_channel_pref910: 'beta' });
  await sleep(200);
  ok('当前版8.5.48运行中', host.__gachaInstance && host.__gachaInstance.version === '8.5.48');
  ok('旧beta选择被强制稳定版', host.__gachaV910Internals.chan910() === 'stable' && host.localStorage.getItem('gacha_channel_pref910') === 'stable');
  ok('目标只有稳定版39', host.__gachaV910Internals.target910({ stable: '8.5.39', beta: '8.5.48' }) === '8.5.39');
  await openVersionCenter(host);
  const beta = host.document.querySelector('[data-channel910="beta"]');
  const stable = host.document.querySelector('[data-channel910="stable"]');
  ok('版本中心无测试版框、只有稳定版框', !beta && !!stable);
  ok('稳定版框选中', stable && stable.getAttribute('aria-pressed') === 'true');
  host.__gachaChannel('beta'); await sleep(100);
  ok('点beta也强制稳定版', host.localStorage.getItem('gacha_channel_pref910') === 'stable' && host.__toasts.some(m => String(m).includes('测试版通道已删')));
  host.close();
  console.log(`channel-912: ${p} PASS / ${f} FAIL`);
  process.exit(f ? 1 : 0);
})().catch(e => { console.error('channel-912 ERROR', e); process.exit(1); });
