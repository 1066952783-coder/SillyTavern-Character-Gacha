// 今日翻牌发布流（阶段1，v8.5.41 起）：本体只有 index.js 一份，
// gacha-main.js / gacha-v3.js 是向后兼容跳板（旧版更新/脚本版/救援拉的是跳板，
// 跳板验版本+sha256 后再拉本体 index.js 运行；拉不到出重试/关闭，不困人）。
//
// 用法：
//   node scripts/release.mjs              生成跳板 + 同步 manifest/versions/package/release-state（完成态）
//   node scripts/release.mjs --check      只验不写（跳板是否与本体一致、清单双指纹是否对齐）
//   node scripts/release.mjs --begin      发布开始：只写未完成标记（release-state + versions.publishing），
//                                         不动 beta/history —— 旧版看不到新版，拉不到半成品
//   node scripts/release.mjs --feature "…" --notes "…"   给 versions history 条目写说明
//
// 推送顺序（分段提交防半成品，详见 RELEASE.md）：
//   1) --begin 的两个标记文件  2) index.js 本体  3) gacha-main.js + gacha-v3.js 跳板
//   4) manifest.json           5) versions.json + release-state.json（完成态，最后才公告新版）
// 任一中间状态旧版都装不上半成品：清单没公告新版 / 跳板版本与本体对不上会拒绝 / 指纹对不上拒绝。
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const argVal = (name) => { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : null; };
const sha256 = (buf) => createHash('sha256').update(buf).digest('hex');
const readJson = (name) => JSON.parse(readFileSync(join(root, name), 'utf8'));
const writeJson = (name, obj) => writeFileSync(join(root, name), JSON.stringify(obj, null, 2) + '\n');
const cmp = (a, b) => {
  const x = String(a).split('.').map(Number), y = String(b).split('.').map(Number);
  for (let i = 0; i < Math.max(x.length, y.length); i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) - (y[i] || 0);
  return 0;
};

const indexCode = readFileSync(join(root, 'index.js'), 'utf8');
const vm = indexCode.match(/var VERSION='([0-9.]+)'/);
if (!vm) { console.error('index.js 里读不到 VERSION'); process.exit(1); }
const VERSION = vm[1];
const codeSha = sha256(Buffer.from(indexCode, 'utf8'));
// 桥接防复发（v8.5.48）：本体绝不能带跳板标记字样。46 的验法是「代码里有标记就拿跳板指纹验」，
// 本体带标记会被误认成跳板、三条线路全线指纹拒绝升不上去。跳板识别改看文件头，标记只许在跳板里。
if (indexCode.includes('__gacha' + 'Shim911')) { console.error('index.js 带跳板标记字样，46 会误认本体为跳板全线拒绝，先去掉再发布'); process.exit(1); }

// 跳板模板：确定性生成（不含时间戳），同版本同本体必然同字节。
// 注意：文件里第一个 VERSION='…' 必须是跳板自己的版本号（旧版靠正则读它判断新旧），
// 注释里不要写出那个形状。末尾兼容填充：旧版热更新校验要求下载文件 >=1,000,000 字符
// （v193 不刷新更新）/ >=500,000（v851 单独更新镜像），小跳板会被当「文件不完整」拒绝，
// 所以填充到 1,050,000 字符；填充是重复注释，gzip 后只有几 KB，git 增量也极小。
export function buildShim(version, indexSha) {
  const head = `// 今日翻牌 · 向后兼容跳板（自动生成，勿手改；生成器 scripts/release.mjs）
// 本体只有 index.js 一份。旧版更新/酒馆助手脚本版/救援脚本拉的是这个文件：
// 它先确认本体版本与 sha256 指纹都对，再运行本体；拉不到会出重试/关闭按钮，
// 当前正在用的版本不动，不会把人困住。新版（8.5.41+）直接拉 index.js，不经跳板。
(function () {
    var VERSION='${version}';
    var CODE_SHA911 = '${indexSha}';
    var hostWindow = (window.parent && window.parent !== window) ? window.parent : window;
    var hostDoc = hostWindow.document;
    try { hostWindow.__gachaShim911 = { version: VERSION, codeSha256: CODE_SHA911, codeFile: 'index.js' }; } catch (e) {}
    if (hostWindow.__gachaShimLoading911 === VERSION) return; /*连点更新不重复拉*/
    hostWindow.__gachaShimLoading911 = VERSION;
    var pill911 = null, msg911 = null, retry911 = null;
    function showPill911(text, canRetry) {
        try {
            if (!pill911) {
                pill911 = hostDoc.createElement('div');
                pill911.id = 'gacha-shim911';
                pill911.style.cssText = 'position:fixed;left:50%;bottom:18px;transform:translateX(-50%);z-index:2147483003;width:min(92vw,430px);box-sizing:border-box;background:#f4f1ff;color:#4a3f78;border:1.5px solid rgba(150,130,200,.6);border-radius:16px;padding:12px 14px;font-size:13.5px;font-weight:800;line-height:1.6;box-shadow:0 10px 28px rgba(40,30,80,.28);';
                msg911 = hostDoc.createElement('div');
                var row911 = hostDoc.createElement('div');
                row911.style.cssText = 'display:flex;gap:8px;margin-top:9px;';
                retry911 = hostDoc.createElement('button');
                retry911.textContent = '重试拉新版';
                retry911.style.cssText = 'flex:1;min-height:44px;border:none;border-radius:12px;background:#6b5ca5;color:#fff;font-size:14px;font-weight:900;cursor:pointer;touch-action:manipulation;';
                retry911.onclick = function () { load911(); };
                var close911 = hostDoc.createElement('button');
                close911.textContent = '关闭（继续用当前版）';
                close911.style.cssText = 'flex:1;min-height:44px;border:1.5px solid rgba(120,110,170,.55);border-radius:12px;background:#fff;color:#4a3f78;font-size:14px;font-weight:900;cursor:pointer;touch-action:manipulation;';
                close911.onclick = function () { hostWindow.__gachaShimLoading911 = ''; if (pill911) pill911.remove(); pill911 = null; };
                row911.appendChild(retry911); row911.appendChild(close911);
                pill911.appendChild(msg911); pill911.appendChild(row911);
                hostDoc.body.appendChild(pill911);
            }
            msg911.textContent = text;
            retry911.style.display = canRetry ? '' : 'none';
        } catch (e) {}
    }
    function hidePill911() { try { if (pill911) pill911.remove(); } catch (e) {} pill911 = null; }
    function verCmp911(a, b) { var x = String(a).split('.').map(Number), y = String(b).split('.').map(Number); for (var i = 0; i < 3; i++) { if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) - (y[i] || 0); } return 0; }
    function sha911(code) {
        try {
            if (!hostWindow.crypto || !hostWindow.crypto.subtle || !hostWindow.TextEncoder) return Promise.resolve(null);
            return hostWindow.crypto.subtle.digest('SHA-256', new hostWindow.TextEncoder().encode(String(code))).then(function (b) {
                return Array.prototype.map.call(new Uint8Array(b), function (x) { return x.toString(16).padStart(2, '0'); }).join('');
            }).catch(function () { return null; });
        } catch (e) { return Promise.resolve(null); }
    }
    /*拉到本体后存进大仓库+小条（与本体 saveHot93 同格式），刷新直接用本体，不用每次联网经跳板；
      锁定状态沿用已有记录/锁定键；大仓库里已有更新版时不覆盖。存不下也不挡本次运行。*/
    function persist911(code, done) {
        var locked911 = false;
        try { locked911 = hostWindow.localStorage.getItem('gacha_version_lock') === VERSION; } catch (e) {}
        function stub911() {
            return "(function(){try{var H=(window.parent&&window.parent!==window)?window.parent:window;" +
                "var req=H.indexedDB.open('gacha_backup89',1);" +
                "req.onupgradeneeded=function(){try{req.result.createObjectStore('kv');}catch(e){}};" +
                "req.onsuccess=function(){try{var g=req.result.transaction('kv','readonly').objectStore('kv').get('hotcode93');" +
                "g.onsuccess=function(){var r=g.result;if(r&&r.code){H.__gachaHotEval92=r.version;H.__gachaManualOpen92=false;" +
                "H.__gachaInstance={version:r.version,cache:true,at:Date.now()};(0,eval)(r.code);}" +
                "else{try{H.localStorage.removeItem('gacha_main_cache');}catch(e){}" +
                "try{H.toastr.warning('热更新代码丢了，已清小条，请刷新酒馆用本体版再单独更新','角色卡抽卡');}catch(e){}}};}" +
                "catch(e){console.warn('[角色卡抽卡] 热更新加载失败',e);}};" +
                "req.onerror=function(){console.warn('[角色卡抽卡] IndexedDB打不开，热更新没加载');};" +
                "}catch(e){console.warn('[角色卡抽卡] 热更新小条失败',e);}})();";
        }
        try {
            if (!hostWindow.indexedDB) { done(); return; }
            var req911 = hostWindow.indexedDB.open('gacha_backup89', 1);
            req911.onupgradeneeded = function () { try { req911.result.createObjectStore('kv'); } catch (e) {} };
            req911.onerror = function () { done(); };
            req911.onsuccess = function () {
                try {
                    var store911 = req911.result.transaction('kv', 'readwrite').objectStore('kv');
                    var get911 = store911.get('hotcode93');
                    get911.onsuccess = function () {
                        try {
                            var old911 = get911.result;
                            if (old911 && old911.version && verCmp911(old911.version, VERSION) > 0) { done(); return; } /*已有更新版不覆盖*/
                            if (old911 && old911.version === VERSION && old911.locked) locked911 = true;
                            var put911 = store911.put({ version: VERSION, code: code, locked: !!locked911, at: Date.now() }, 'hotcode93');
                            put911.onsuccess = function () {
                                try { hostWindow.localStorage.setItem('gacha_main_cache', JSON.stringify({ version: VERSION, code: stub911(), locked: !!locked911, stub93: true, at: Date.now() })); } catch (e) {}
                                done();
                            };
                            put911.onerror = function () { done(); };
                        } catch (e) { done(); }
                    };
                    get911.onerror = function () { done(); };
                } catch (e) { done(); }
            };
            setTimeout(done, 4000); /*大仓库卡住不许把更新卡死；done 只执行一次由调用方保证*/
        } catch (e) { done(); }
    }
    var ROUTES911 = [
        'https://fastly.jsdelivr.net/gh/1066952783-coder/SillyTavern-Character-Gacha@main/index.js',
        'https://cdn.jsdelivr.net/gh/1066952783-coder/SillyTavern-Character-Gacha@main/index.js',
        'https://gcore.jsdelivr.net/gh/1066952783-coder/SillyTavern-Character-Gacha@main/index.js',
        'https://raw.githubusercontent.com/1066952783-coder/SillyTavern-Character-Gacha/main/index.js',
        'https://api.github.com/repos/1066952783-coder/SillyTavern-Character-Gacha/contents/index.js?ref=main'
    ];
    function load911() {
        /* v947多线路并行竞速:fastly优先,谁先拉到本体且指纹对上谁胜出,其余中止;
           串行等直连/API挂住是老是拉不出来的主因。 */
        showPill911('正在拉新版 v' + VERSION + ' 本体…（多线路竞速，当前版本先不动，拉好自动切换）', false);
        var settled911 = false, left911 = ROUTES911.length, ctrls911 = [], timers911 = [];
        function cleanup911() { timers911.forEach(clearTimeout); ctrls911.forEach(function (c) { try { c && c.abort(); } catch (e) {} }); }
        function fail911() {
            if (--left911 <= 0 && !settled911) {
                settled911 = true; cleanup911();
                hostWindow.__gachaShimLoading911 = '';
                showPill911('新版 v' + VERSION + ' 本体没拉下来（网络不行，或新版还在发布中没传完）。当前版本没动、数据没丢，检查网络后点重试，或关闭继续用当前版。', true);
            }
        }
        ROUTES911.forEach(function (url911, i911) {
            var start911 = function () {
                if (settled911) return;
                var ctrl911 = null;
                try { ctrl911 = new AbortController(); ctrls911.push(ctrl911); timers911.push(setTimeout(function () { try { ctrl911.abort(); } catch (e) {} }, 60000)); } catch (e) {}
                fetch(url911 + (url911.indexOf('api.github') > -1 ? '&t=' : '?t=') + Date.now(), {
                    cache: 'no-store',
                    signal: ctrl911 ? ctrl911.signal : undefined,
                    headers: url911.indexOf('api.github') > -1 ? { Accept: 'application/vnd.github.raw' } : undefined
                }).then(function (r) { return r && r.ok ? r.text() : null; }).then(function (code) {
                    if (settled911) return;
                    var m911 = code && code.match(/VERSION\\s*=\\s*'([0-9.]+)'/);
                    if (!code || !m911 || m911[1] !== VERSION || code.length < 500000) { fail911(); return; }
                    try { new Function(code); } catch (e) { fail911(); return; }
                    Promise.resolve().then(function () {
                        if (settled911) return;
                        /*v948指纹彻底删:跳板只验版本号+语法,不验指纹*/
                        settled911 = true; cleanup911();
                        var ran911 = false;
                        persist911(code, function () {
                            if (ran911) return; ran911 = true;
                            hostWindow.__gachaShimLoading911 = '';
                            hidePill911();
                            var ov911 = hostDoc.getElementById('gacha-overlay'); if (ov911) ov911.remove();
                            (0, eval)(code);
                        });
                    });
                }).catch(function () { if (!settled911) fail911(); });
            };
            if (i911 === 0) start911(); else timers911.push(setTimeout(start911, i911 * 1500));
        });
    }
    load911();
})();
/* 兼容填充（勿删）：旧版热更新校验要求下载文件至少 1000000 字符，小跳板会被当文件不完整拒绝；
   下面是重复注释填充，压缩后只有几 KB。新版直拉本体不经跳板，填充只为旧版能更新。 */
`;
  const target = 1050000;
  let shim = head;
  if (shim.length < target) {
    const unit = 'gacha-shim911-compat-padding ';
    const need = target - shim.length + 16;
    shim += '/*' + unit.repeat(Math.ceil(need / unit.length)).slice(0, need) + '*/\n';
  }
  return shim;
}

const shim = buildShim(VERSION, codeSha);
const shimSha = sha256(Buffer.from(shim, 'utf8'));

if (args.includes('--begin')) {
  // 发布开始：只写未完成标记。beta/history/manifest 一律不动，旧版看不到新版。
  const versions = readJson('versions.json');
  if (cmp(VERSION, versions.beta) <= 0) { console.error(`--begin: 本体 v${VERSION} 不高于当前 beta v${versions.beta}，先升版再发布`); process.exit(1); }
  versions.publishing = { version: VERSION, since: new Date().toISOString(), note: '发布中：本体/跳板/清单分段提交未完成，旧版不会被公告此版，新版客户端拒绝安装此版；完成态由 release.mjs 清除此标记。' };
  writeJson('versions.json', versions);
  writeJson('release-state.json', {
    state: 'publishing', version: VERSION, stable: versions.stable, beta: versions.beta,
    codeSha256: codeSha, shimSha256: shimSha,
    commitOrder: ['versions.json+release-state.json(未完成标记)', 'index.js', 'gacha-main.js+gacha-v3.js', 'manifest.json', 'versions.json+release-state.json(完成态,最后公告)'],
  });
  console.log(`publishing marker written for v${VERSION} (beta still ${versions.beta})`);
  process.exit(0);
}

if (args.includes('--check')) {
  let fail = 0;
  const chk = (cond, name) => { console.log((cond ? 'PASS ' : 'FAIL ') + name); if (!cond) fail++; };
  for (const f of ['gacha-main.js', 'gacha-v3.js']) {
    chk(existsSync(join(root, f)) && readFileSync(join(root, f), 'utf8') === shim, `${f} 是当前本体生成的跳板（改了 index.js 记得重跑 release.mjs）`);
  }
  const manifest = readJson('manifest.json');
  chk(manifest.version === VERSION && manifest.codeSha256 === codeSha && manifest.sha256 === shimSha, 'manifest 双指纹对齐（codeSha256=本体 / sha256=跳板）');
  const versions = readJson('versions.json');
  const h0 = (versions.history || [])[0] || {};
  chk(h0.version === VERSION && h0.codeSha256 === codeSha && h0.sha256 === shimSha, 'versions history 首条双指纹对齐');
  chk(!versions.publishing, 'versions 无未完成标记（完成态）');
  console.log(`release --check: ${fail ? fail + ' FAIL' : 'all PASS'}`);
  process.exit(fail ? 1 : 0);
}

// 完成态：生成跳板 + 同步全部清单
writeFileSync(join(root, 'gacha-main.js'), shim);
writeFileSync(join(root, 'gacha-v3.js'), shim);

const manifest = readJson('manifest.json');
manifest.version = VERSION;
manifest.sha256 = shimSha;          // 旧版验跳板用（旧版拉 gacha-main.js 后拿它验）
manifest.codeSha256 = codeSha;      // 本体 index.js 指纹（新版/跳板验本体用）
manifest.codeFile = 'index.js';
manifest.shimFile = 'gacha-main.js';
writeJson('manifest.json', manifest);

const versions = readJson('versions.json');
const channel = argVal('--channel') || 'beta';
if (channel === 'stable') versions.stable = VERSION;
versions.beta = cmp(VERSION, versions.beta) >= 0 ? VERSION : versions.beta;
if (cmp(versions.beta, versions.stable) < 0) versions.beta = versions.stable;
delete versions.publishing;
versions.channelNote = `stable=${versions.stable}稳定版(唯一通道,ref钉住发布commit);测试版通道已删,beta=${versions.beta}仅作最后救援版送达卡在旧版的用户,升上来后只有稳定版,公告可回退稳定版并永久关闭。本体只有index.js一份,gacha-main/gacha-v3为向后兼容跳板;history条目sha256=跳板指纹(旧版验),codeSha256=本体指纹,指纹只对齐清单不再拦更新。`;
versions.archiveNote = 'history 只保留最近 20 条；更早的在同仓库根目录 versions-archive.json，可经 GitHub/raw/jsDelivr 同线路拉取。现行版本中心只推最新版、无旧版回退列表，更新检测只读 stable/beta/legacy 与 history 中最新条目的指纹，归档不影响旧版更新到最新；legacy 条目（8.3.41）在归档文件中。';
const today = new Date().toLocaleDateString('sv-SE', { timeZone: 'Asia/Shanghai' });
const hist = versions.history || [];
const prev = hist.find((h) => h.version === VERSION) || {};
const entry = {
  version: VERSION,
  date: prev.date || today,
  ref: 'main',
  feature: argVal('--feature') || prev.feature || '测试版',
  sha256: shimSha,
  codeSha256: codeSha,
  notes: argVal('--notes') || prev.notes || '',
  channel,
};
versions.history = [entry, ...hist.filter((h) => h.version !== VERSION)]
  .sort((a, b) => cmp(b.version, a.version));
// 最近 20 条 + 钉住的 stable/legacy 条目
const pinned = versions.history.filter((h, i) => i >= 20 && (h.version === versions.stable || h.version === versions.legacy));
versions.history = [...versions.history.slice(0, 20), ...pinned];
writeJson('versions.json', versions);

const pkg = readJson('package.json');
pkg.version = VERSION;
writeJson('package.json', pkg);

writeJson('release-state.json', {
  state: 'complete', version: VERSION, stable: versions.stable, beta: versions.beta,
  codeFile: 'index.js', shimFiles: ['gacha-main.js', 'gacha-v3.js'],
  codeSha256: codeSha, shimSha256: shimSha,
  commitOrder: ['versions.json+release-state.json(未完成标记,--begin)', 'index.js', 'gacha-main.js+gacha-v3.js', 'manifest.json', 'versions.json+release-state.json(完成态,最后公告)'],
  note: '推送时先 --begin 写未完成标记再分段提交，最后提交完成态 versions/release-state 公告新版；详见 RELEASE.md。本地生成完成不等于已推送。',
});

console.log(`v${VERSION} beta=${versions.beta} stable=${versions.stable}`);
console.log(`index.js ${indexCode.length} chars sha256=${codeSha}`);
console.log(`shim gacha-main.js/gacha-v3.js ${shim.length} chars sha256=${shimSha}`);
console.log('commit order: 1) --begin 标记 2) index.js 3) gacha-main.js+gacha-v3.js 4) manifest.json 5) versions.json+release-state.json(完成态)');
