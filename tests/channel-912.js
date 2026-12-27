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
  if (vd && !host.document.querySelector('[data-channel910="beta"]')) { vd.querySelector('.g66-drawer-head').click(); await sleep(500); }
  else if (vd) { vd.querySelector('.g66-drawer-head').click(); await sleep(500); }
}

(async () => {
  /* 静态不变量 */
  ok('segBtn 带统一委托 data-gacha-act/arg', CODE.includes('data-channel910="\' + v + \'" data-gacha-act="channel" data-gacha-arg="\' + v + \'"'));
  ok('v910 重定义后同步 iframe window', CODE.includes('v912本层重定义了通道/更新函数,必须同步回酒馆助手iframe的window'));

  /* ① 从没选过通道、已在测试版(8.5.45>稳定8.5.39)：按已尝新走测试版，不被挡死 */
  {
    const { host, frame } = loadIframe({});
    await sleep(200);
    ok('①iframe window 与 hostWindow 分离(模拟酒馆助手)', frame !== host && frame.parent === host);
    ok('①当前版8.5.45运行中', host.__gachaInstance && host.__gachaInstance.version === '8.5.45', host.__gachaInstance && host.__gachaInstance.version);
    ok('①iframe 的 __gachaChannel 已同步为最新函数(不是旧拷贝)', frame.__gachaChannel === host.__gachaChannel);
    ok('①没选过通道+已在测试版→通道推断为测试版(脱困)', host.__gachaV910Internals.chan910() === 'beta', host.__gachaV910Internals.chan910());
    await openVersionCenter(host);
    let beta = host.document.querySelector('[data-channel910="beta"]');
    let stable = host.document.querySelector('[data-channel910="stable"]');
    ok('①版本中心两个通道框都在', !!beta && !!stable);
    ok('①测试版框带委托属性', beta && beta.getAttribute('data-gacha-act') === 'channel' && beta.getAttribute('data-gacha-arg') === 'beta');
    ok('①测试版框初始选中(aria+✓)', beta && beta.getAttribute('aria-pressed') === 'true' && beta.textContent.includes('✓'));

    /* ② 模拟真机失效环境：iframe 留旧拷贝 + 内联 onclick 被摘，只剩委托能救 */
    frame.__gachaChannel = function (ch) { host.localStorage.setItem('gacha_update_channel', ch); }; /*旧函数只写旧key*/
    stable.removeAttribute('onclick'); beta.removeAttribute('onclick');
    stable.click(); await sleep(300);
    ok('②点稳定版框:选择落盘 pref=stable(委托直达最新函数)', host.localStorage.getItem('gacha_channel_pref910') === 'stable', host.localStorage.getItem('gacha_channel_pref910'));
    stable = host.document.querySelector('[data-channel910="stable"]');
    beta = host.document.querySelector('[data-channel910="beta"]');
    ok('②点稳定版框:立刻选中变红(aria+✓+主按钮样式)', stable.getAttribute('aria-pressed') === 'true' && stable.textContent.includes('✓') && /--g-primary|ff7e8a/.test(stable.getAttribute('style') || ''), stable.getAttribute('style'));
    ok('②按钮内容不被切换中文字冲掉', stable.textContent.includes('稳定版') && stable.textContent.includes('只提醒稳定版') && !stable.textContent.includes('切换中'));
    ok('②有 toast 提示已切稳定版', host.__toasts.some(m => String(m).includes('已切到稳定版通道')), host.__toasts.slice(-2).join('/'));

    await sleep(800); /*委托同元素700ms防连点窗外再点*/
    beta = host.document.querySelector('[data-channel910="beta"]');
    beta.removeAttribute('onclick');
    beta.click(); await sleep(300);
    ok('②再点测试版框:pref=beta 落盘', host.localStorage.getItem('gacha_channel_pref910') === 'beta');
    beta = host.document.querySelector('[data-channel910="beta"]');
    ok('②测试版框立刻选中+内容完整', beta.getAttribute('aria-pressed') === 'true' && beta.textContent.includes('✓') && beta.textContent.includes('测试版') && beta.textContent.includes('先尝新'));
    ok('②有 toast 提示已切测试版', host.__toasts.some(m => String(m).includes('已切到测试版通道')));
    host.close();
  }

  /* ③ 明确选过稳定版：照旧稳定版，脱困推断不许覆盖用户选择 */
  {
    const { host } = loadIframe({ gacha_channel_pref910: 'stable' });
    await sleep(200);
    ok('③明确选过稳定版→通道仍稳定版(不被推断改掉)', host.__gachaV910Internals.chan910() === 'stable');
    ok('③稳定版目标不串测试版', host.__gachaV910Internals.target910({ stable: '8.5.39', beta: '8.5.45' }) === '8.5.39');
    host.close();
  }

  console.log(`channel-912: ${p} PASS / ${f} FAIL`);
  process.exit(f ? 1 : 0);
})().catch(e => { console.error('channel-912 ERROR', e); process.exit(1); });
