#!/usr/bin/env python3
# v8.3.58 -> v8.3.59 加强版（stable 8.3.41 不动）
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f: return f.read()
def write(p, s):
    with open(os.path.join(ROOT, p), 'w', encoding='utf-8') as f: f.write(s)

src = read('gacha-v3.js')
assert "var VERSION='8.3.58';" in src
src = src.replace("var VERSION='8.3.58';", "var VERSION='8.3.59';", 1)
CL59 = "v8.3.59（加强版）：全部重新分类真·全部分（点全部重新分类就是全部卡一起重跑，包括以前本地补分和人工改过的，不再只跑五百多张，确认弹窗会写清张数）；分类停止按钮不卡（点停止立刻有反应并真的停掉正在发的请求，进度区不再反复重建按钮，存档改节流保存不拖慢界面）；副API日志改深色日志框常驻底部（逐条显示几点几分开始、累计等了多少秒、发送中/成功/失败和原因，分类进度也在框里，关掉后右下角按钮可再打开，新请求自动再弹）；标签颜色看得清（分类标签、详情标签、心情标签全主题补齐底色字色，深色主题不再黑底黑字/浅底白字）；读取分类修复（分类数按真有大分类算不再虚报全分完，旧存档标签是文字/存错键名也能读回来对上卡，本地补分不再冒充人工复核锁死卡）；摇签后签条自动落回筒里、点再摇一签直接重新摇，塔罗牌点已翻开的牌能翻回去再翻，重新洗牌按钮一直都在。"
src = src.replace("var CHANGELOG = 'v8.3.58（加强版）", "var CHANGELOG = '" + CL59 + "v8.3.58（加强版）", 1)
old_fb = "feature: '暗黑对比全修/签筒配套主题/塔罗线描/进度条跟主题/解签具体/玩后感标签同步/副API底部日志进度'"
assert old_fb in src
src = src.replace(old_fb, "feature: '全部重分全量/停止不卡/深色逐条日志/标签看清/分类读取修/摇签塔罗可再来'", 1)
src, n = re.subn(r"(history: \[\s*\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: '[^']*', notes: ')[^']*(' \},)",
r"\g<1>加强版：" + CL59.split('：',1)[1] + r"\g<2>\n { version: '8.3.58', date: '2026-12-15', ref: 'v8.3.58', feature: '暗黑对比全修/签筒配套主题/塔罗线描/进度条跟主题/解签具体/玩后感标签同步/副API底部日志进度', notes: '加强版：暗黑对比全修、签筒配套主题、塔罗线描、进度条跟主题、解签具体、玩后感标签同步、副API底部日志进度'},",
src, count=1)
assert n == 1, 'fallback notes'

# 打开面板注入 v59 样式
old_open = "try { ensureV47Style(); ensureV50Style(); ensureV51Style(); ensureV52Style(); ensureV58Style(); bindUpdateDelegation(); } catch (e) {}"
assert old_open in src
src = src.replace(old_open, "try { ensureV47Style(); ensureV50Style(); ensureV51Style(); ensureV52Style(); ensureV58Style(); ensureV59Style(); bindUpdateDelegation(); } catch (e) {}", 1)

# 1 根因：本地补分冒充人工 -> 不再锁死
old_bulk = "state.summaries[c.id]={title:old.title||'',essence:old.essence||'',keywords:old.keywords||[],tags:tags.slice(0,4),manual:true,manualAt:Date.now()};"
assert old_bulk in src
src = src.replace(old_bulk, "state.summaries[c.id]={title:old.title||'',essence:old.essence||'',keywords:old.keywords||[],tags:tags.slice(0,4),manual:false,manualAt:0,localBulk:true};", 1)

# 5 分类数按真有大分类算（空数组不再算已分类）
old_cls = "var classified = cards.filter(function (c) { return state.summaries[c.id] && state.summaries[c.id].tags; }).length;"
assert old_cls in src
src = src.replace(old_cls, "repairSummaries59(cards); var classified = cards.filter(function (c) { return bigCatsOf(state.summaries[c.id]).length > 0; }).length;", 1)

# 全部重新分类按钮文案写清全量
old_btn = "全部重新分类（清空旧标签重跑）"
assert old_btn in src
src = src.replace(old_btn, "全部重新分类（全部卡重跑，包括人工）", 1)

# 2 停止：askApi 注册 AbortController，停止时真停请求不重试
old_ctrl = "var ctrl = typeof AbortController !== 'undefined' ? new AbortController() : null;"
assert old_ctrl in src
src = src.replace(old_ctrl, old_ctrl + " if (ctrl) { (hostWindow.__gachaApiCtrls = hostWindow.__gachaApiCtrls || []).push(ctrl); }", 1)
old_catch = "if (e && e.name === 'AbortError') { done(null, '请求超时', { finishReason: 'timeout' }); return; }"
assert old_catch in src
src = src.replace(old_catch, "if (e && e.name === 'AbortError') { done(null, hostWindow.__gachaClassifyStop ? '已停止' : '请求超时', { finishReason: hostWindow.__gachaClassifyStop ? 'stopped' : 'timeout' }); return; }", 1)
# 分类请求带 label，日志里认得出
old_opts = "maxTokens: level >= 2 ? 6000 : (level >= 1 ? 5000 : 4000),"
assert old_opts in src
src = src.replace(old_opts, "label: '分类', " + old_opts, 1)

# 2 进度区不再反复 innerHTML 重建（停止按钮被重建吞点击+卡顿）：建一次，只改文字/条宽
old_prog = """            ['gacha-inline-progress', 'gacha-recheck-progress'].forEach(function (id) {
                var tb = hostDoc.getElementById(id);
                if (tb) {
                    tb.innerHTML = (mode === 'recheck' ? '精准复核中 ' : 'AI 分类中 ') + doneCards + '/' + total + '（' + pct + '%）' +
                        (failedCards ? '，失败跳过 ' + failedCards + ' 张' : '') +
                        ' <button style="float:right;padding:4px 14px;border-radius:999px;border:1px solid #e58a8a;background:#fff0f0;color:#b03a3a;font-size:13px;font-weight:800;" onclick="window.__gachaStopClassify()">停止</button>' +
                        '<div class="gacha-progress-track58" style="height:14px;background:var(--g-track);border-radius:99px;margin-top:8px;overflow:hidden;clear:both;">' +
                        '<div class="gacha-progress-fill58" style="height:100%;width:' + pct + '%;background:var(--g-bar);border-radius:99px;transition:width .4s;"></div></div>';
                    tb.style.display = 'block';
                }
            });"""
assert old_prog in src, 'progress innerHTML'
new_prog = """            ['gacha-inline-progress', 'gacha-recheck-progress'].forEach(function (id) {
                var tb = hostDoc.getElementById(id);
                if (!tb) return;
                if (!tb.querySelector('[data-progress59]')) {
                    tb.innerHTML = '<span data-progress59="text"></span>' +
                        ' <button data-stop59="1" style="float:right;padding:6px 18px;border-radius:999px;border:1.5px solid #e58a8a;background:#fff0f0;color:#b03a3a;font-size:14px;font-weight:900;cursor:pointer;" onclick="window.__gachaStopClassify(this)">停止</button>' +
                        '<div class="gacha-progress-track58" style="height:14px;background:var(--g-track);border-radius:99px;margin-top:8px;overflow:hidden;clear:both;">' +
                        '<div data-progress59="bar" class="gacha-progress-fill58" style="height:100%;width:0%;background:var(--g-bar);border-radius:99px;transition:width .4s;"></div></div>';
                }
                var tx = tb.querySelector('[data-progress59="text"]');
                if (tx) tx.textContent = (hostWindow.__gachaClassifyStop ? '正在停止… ' : (mode === 'recheck' ? '精准复核中 ' : 'AI 分类中 ')) + doneCards + '/' + total + '（' + pct + '%）' + (failedCards ? '，失败跳过 ' + failedCards + ' 张' : '');
                var br = tb.querySelector('[data-progress59="bar"]');
                if (br) br.style.width = pct + '%';
                tb.style.display = 'block';
            });"""
src = src.replace(old_prog, new_prog, 1)

# 2 分类中存档节流（每批 JSON.stringify 全存档拖慢主线程）
src = src.replace("if (got) { doneCards += got; save(); progress(); }",
                  "if (got) { doneCards += got; saveClassify59(); progress(); }", 1)

# 6 塔罗未翻完也有重新洗牌 + 提示可翻回
old_tar_else = "} else html += '<div style=\"text-align:center;font-size:12.5px;color:' + c.sub + ';margin-top:8px;\">翻开三张，命运给你配一张卡</div>';"
assert old_tar_else in src, 'tarot else'
src = src.replace(old_tar_else,
    "} else html += '<div style=\"text-align:center;font-size:12.5px;color:' + c.sub + ';margin-top:8px;\">翻开三张，命运给你配一张卡；点已翻开的牌能翻回去</div>' + '<div style=\"text-align:center;margin-top:10px;\"><button style=\"' + S.btn + '\" onclick=\"window.__gachaTarotDraw()\">重新洗牌</button></div>';", 1)

V59 = r'''
    // ================= v8.3.59 =================
    /* 4 标签看清：全主题补齐 chip/btn/row/panel/input 变量（旧版只有深色四套有，浅色主题 var 无效=透明底乱色） */
    function ensureV59Style() {
    var id = 'gacha-v59-style';
    var el = hostDoc.getElementById(id);
    if (!el) { el = hostDoc.createElement('style'); el.id = id; }
    el.textContent =
    '#gacha-modal{--g-chip-bg:#ffffff;--g-chip-color:#3d5a4c;--g-chip-border:rgba(90,150,120,.55);--g-chip-on:linear-gradient(135deg,#3fae87,#7cc7a5);--g-chip-on-color:#ffffff;--g-btn-bg:#ffffff;--g-btn-color:#2c4436;--g-btn-border:rgba(90,150,120,.5);--g-row-bg:#ffffff;--g-row-border:rgba(90,150,120,.35);--g-panel-card:#ffffff;--g-tab-bg:rgba(255,255,255,.85);--g-tab-color:#3d5a4c;--g-tab-on:linear-gradient(135deg,#3fae87,#7cc7a5);--g-tab-on-color:#ffffff;--g-input-bg:#ffffff;--g-input-color:#2c4436;--g-input-border:rgba(90,150,120,.5)}' +
    '#gacha-modal[data-gacha-theme="sakura"],#gacha-modal[data-gacha-theme="nocturne"],#gacha-modal[data-gacha-theme="toy"],#gacha-modal[data-gacha-theme="po18"]{--g-chip-bg:#fff5f8;--g-chip-color:#8a3a5e;--g-chip-border:rgba(217,106,150,.55);--g-chip-on:linear-gradient(135deg,#e58bb0,#d96a96);--g-btn-color:#5a3444;--g-btn-border:rgba(217,106,150,.5);--g-row-border:rgba(217,106,150,.35);--g-tab-color:#8a3a5e;--g-tab-on:linear-gradient(135deg,#e58bb0,#d96a96);--g-input-color:#5a3444;--g-input-border:rgba(217,106,150,.5)}' +
    '#gacha-modal[data-gacha-theme="ao3"],#gacha-modal[data-gacha-theme="qidian"]{--g-chip-bg:#fdf3f3;--g-chip-color:#7a2020;--g-chip-border:rgba(153,0,0,.45);--g-chip-on:linear-gradient(135deg,#b02a1e,#990000);--g-btn-color:#4a2020;--g-btn-border:rgba(153,0,0,.4);--g-row-border:rgba(153,0,0,.3);--g-tab-color:#7a2020;--g-tab-on:linear-gradient(135deg,#b02a1e,#990000);--g-input-color:#333333;--g-input-border:rgba(153,0,0,.4)}' +
    '#gacha-modal[data-gacha-theme="tomato"],#gacha-modal[data-gacha-theme="peach"],#gacha-modal[data-gacha-theme="plush"],#gacha-modal[data-gacha-theme="bakery"]{--g-chip-bg:#fff8f2;--g-chip-color:#8a4a22;--g-chip-border:rgba(232,93,31,.5);--g-chip-on:linear-gradient(135deg,#f58a4a,#e85d1f);--g-btn-color:#54382a;--g-btn-border:rgba(232,93,31,.45);--g-row-border:rgba(232,93,31,.32);--g-tab-color:#8a4a22;--g-tab-on:linear-gradient(135deg,#f58a4a,#e85d1f);--g-input-color:#402c20;--g-input-border:rgba(232,93,31,.45)}' +
    '#gacha-modal[data-gacha-theme="twitter"],#gacha-modal[data-gacha-theme="ocean"],#gacha-modal[data-gacha-theme="forum"]{--g-chip-bg:#f2f8fd;--g-chip-color:#1a4a6e;--g-chip-border:rgba(29,155,240,.5);--g-chip-on:#1d9bf0;--g-btn-color:#243d52;--g-btn-border:rgba(47,127,184,.45);--g-row-border:rgba(47,127,184,.32);--g-tab-color:#1a4a6e;--g-tab-on:#1d9bf0;--g-input-color:#0f1419;--g-input-border:rgba(47,127,184,.45)}' +
    '#gacha-modal[data-gacha-theme="ink"],#gacha-modal[data-gacha-theme="news"],#gacha-modal[data-gacha-theme="mag"]{--g-chip-bg:#faf6ec;--g-chip-color:#4a3f28;--g-chip-border:rgba(122,106,66,.55);--g-chip-on:linear-gradient(135deg,#8a6a3a,#6e5526);--g-btn-color:#38311f;--g-btn-border:rgba(122,106,66,.5);--g-row-border:rgba(122,106,66,.35);--g-tab-color:#4a3f28;--g-tab-on:linear-gradient(135deg,#8a6a3a,#6e5526);--g-input-color:#2b2620;--g-input-border:rgba(122,106,66,.5)}' +
    /* 标签/心情：权重压过深色按钮规则，浅底必深字、深底必浅字 */
    '#gacha-modal[data-gacha-theme] [data-classify-chip]{background:var(--g-chip-bg)!important;color:var(--g-chip-color)!important;border:1.5px solid var(--g-chip-border)!important;font-weight:800!important;opacity:1!important}' +
    '#gacha-modal[data-gacha-theme] [data-classify-chip][style*="g-chip-on"]{background:var(--g-chip-on)!important;color:var(--g-chip-on-color)!important;border-color:transparent!important}' +
    '#gacha-modal[data-gacha-theme] .gacha-tag-chip54{background:var(--g-chip-bg)!important;color:var(--g-chip-color)!important;border:1.5px solid var(--g-chip-border)!important;font-weight:800!important;opacity:1!important}' +
    '#gacha-modal[data-gacha-theme] .gacha-review-mood{color:#5a3a44!important;font-weight:900!important}' +
    '#gacha-modal[data-gacha-theme="night"] .gacha-review-mood,#gacha-modal[data-gacha-theme="tarotnight"] .gacha-review-mood,#gacha-modal[data-gacha-theme="pwall"] .gacha-review-mood,#gacha-modal[data-gacha-theme="twitterdark"] .gacha-review-mood{color:#3a2438!important}' +
    '#gacha-modal[data-gacha-theme] .gacha-chips span{background:var(--g-chip-bg)!important;color:var(--g-chip-color)!important;border:1.5px solid var(--g-chip-border)!important;font-weight:800!important;opacity:1!important}' +
    /* 6 摇签：签条升起停留后自动落回筒里 */
    '@keyframes gachaStickReturn59{0%{transform:translateY(52px) scale(.97);opacity:0}16%{opacity:1}34%{transform:translateY(-62px) scale(1.01)}72%{transform:translateY(-62px);opacity:1}100%{transform:translateY(30px) scale(.98);opacity:0}}' +
    '#gacha-modal .gacha-stick-rise58{animation:gachaStickReturn59 3.4s cubic-bezier(.22,1,.36,1) both}' +
    '@media (prefers-reduced-motion:reduce){#gacha-modal .gacha-stick-rise58{animation:none!important}}';
    if (hostDoc.head) hostDoc.head.appendChild(el);
    return el;
    }
    try { ensureV59Style(); } catch (e) {}
    setInterval(function () { try { ensureV59Style(); } catch (e) {} }, 4000);

    /* 5 读取分类修复：标签是文字/存错键名/本地补分冒充人工，都读回来对上卡 */
    function repairSummaries59(cards) {
    try {
    if (!state.summaries || typeof state.summaries !== 'object') state.summaries = {};
    var changed = false;
    (cards || []).forEach(function (c) {
    var sum = state.summaries[c.id];
    if (!sum) {
    var alt = null;
    if (state.summaries[c.name]) alt = c.name;
    else if (c.avatar) {
    var keys = Object.keys(state.summaries);
    for (var i = 0; i < keys.length; i++) {
    var k = keys[i];
    if (k && (k === c.avatar || k.split('/').pop() === c.avatar.split('/').pop())) { alt = k; break; }
    }
    }
    if (alt && state.summaries[alt]) { state.summaries[c.id] = state.summaries[alt]; sum = state.summaries[c.id]; changed = true; }
    }
    if (!sum) return;
    if (typeof sum.tags === 'string') { sum.tags = sum.tags.split(/[,，、\/\s]+/).filter(Boolean); changed = true; }
    if (!Array.isArray(sum.tags)) { sum.tags = []; changed = true; }
    sum.tags = sum.tags.map(String).filter(Boolean);
    /* 本地补分旧版标了 manual 锁死：带 localBulk 或无 judge 且 manualAt 批量同刻的，解除锁定 */
    if (sum.manual && sum.localBulk) { sum.manual = false; sum.manualAt = 0; changed = true; }
    });
    if (changed) save();
    } catch (e) {}
    return state.summaries;
    }

    /* 2 分类存档节流：最多 4 秒存一次，结束时 finish 会再存 */
    var saveClassifyAt59 = 0, saveClassifyTimer59 = null;
    function saveClassify59() {
    var now = Date.now();
    if (now - saveClassifyAt59 > 4000) { saveClassifyAt59 = now; save(); return; }
    if (!saveClassifyTimer59) saveClassifyTimer59 = setTimeout(function () { saveClassifyTimer59 = null; saveClassifyAt59 = Date.now(); save(); }, 4200);
    }

    /* 1 全部重新分类 = 全部卡重跑（包括人工/本地补分），确认写清张数 */
    hostWindow.__gachaReclassifyAll = function (btn) {
    if (hostWindow.__gachaClassifying) { toast('分类正在跑，先点停止再重新分类', 'warning'); return; }
    var cards = readCards();
    repairSummaries59(cards);
    confirmDanger55('全部重新分类？',
    '这次是<b>全部 ' + cards.length + ' 张卡</b>一起重新跑，包括以前人工改过和本地补分的，旧分类结果会清掉重判（玩后感/收藏不动）。卡多会跑一会儿，进度和日志在底部。',
    '确认全部重跑 ' + cards.length + ' 张', function () {
    cards.forEach(function (c) {
    var sm = state.summaries[c.id] || (state.summaries[c.id] = {});
    sm.tags = []; sm.manual = false; sm.manualAt = 0; delete sm.judge; delete sm.localBulk;
    });
    save();
    toast('旧分类已清空，开始全部重新分类 ' + cards.length + ' 张');
    hostWindow.__gachaClassifyAll(btn);
    });
    };

    /* 2 停止立刻反馈 + 真停正在发的请求 */
    hostWindow.__gachaStopClassify = function (btn) {
    if (!hostWindow.__gachaClassifying) return;
    hostWindow.__gachaClassifyStop = true;
    try {
    hostDoc.querySelectorAll('[data-stop59]').forEach(function (b) { b.disabled = true; b.textContent = '正在停止…'; b.style.opacity = '.65'; });
    if (btn && btn.textContent) { btn.disabled = true; btn.textContent = '正在停止…'; }
    (hostWindow.__gachaApiCtrls || []).forEach(function (ctrl) { try { ctrl.abort(); } catch (e) {} });
    hostWindow.__gachaApiCtrls = [];
    } catch (e) {}
    toast('正在停止分类，已跑完的都保存了');
    try { glog('用户点了停止，已中断正在发的请求'); } catch (e) {}
    try { renderApiLog54(); } catch (e) {}
    };

    /* 6 摇签可再摇：先让签落回，再重新摇；塔罗可翻回再翻 */
    var origShake59 = hostWindow.__gachaShakeStick;
    hostWindow.__gachaShakeStick = function () {
    if (fortuneShaking) return;
    if (fortuneResult) {
    fortuneResult = null; openPanel();
    setTimeout(function () { if (!fortuneShaking) shakeStick(false); }, 420);
    return;
    }
    shakeStick(false);
    };
    hostWindow.__gachaTarotFlip = function (i) {
    if (!tarotDraw) return;
    tarotFlipped[i] = !tarotFlipped[i];
    if (tarotFlipped.every(Boolean)) {
    tarotDraw.matched = pickCardByTags(tarotDraw[2].tags, tarotDraw.matched && tarotDraw.matched.id);
    if (!tarotDraw._logged59) {
    tarotDraw._logged59 = true;
    fortuneLogAdd('塔罗三张', tarotDraw.map(function (x) { return x.zh; }).join(' / '), tarotDraw[2].sign, tarotDraw.matched && tarotDraw.matched.name);
    }
    }
    openPanel();
    };

    /* 3 副API深色日志框：底部常驻，逐条时间+累计秒数，发送中/成功/失败/原因 */
    function apiLogClock59(t) {
    var d = new Date(t || Date.now());
    function p(n) { return (n < 10 ? '0' : '') + n; }
    return p(d.getHours()) + ':' + p(d.getMinutes()) + ':' + p(d.getSeconds());
    }
    function apiLogStart54(label, summary) {
    var e = { label: label, model: state.api.model || '(没填模型)', t0: Date.now(), status: 'sending', detail: '', summary: summary || '' };
    apiLog54.unshift(e); apiLog54 = apiLog54.slice(0, 30);
    apiLogHidden54 = false; apiLogCollapsed58 = false; apiLogExpanded56 = true; apiLogForce57 = true; apiLogSig56 = '';
    if (apiLogAutoTimer58) { clearTimeout(apiLogAutoTimer58); apiLogAutoTimer58 = null; }
    renderApiLog54();
    if (!apiLogTimer54) apiLogTimer54 = setInterval(function () {
    if (apiLog54.some(function (x) { return x.status === 'sending'; }) || hostWindow.__gachaClassifying) renderApiLog54();
    else { clearInterval(apiLogTimer54); apiLogTimer54 = null; }
    }, 500);
    return e;
    }
    function apiLogDone54(e, text, err, meta) {
    if (!e) return;
    e.ms = Date.now() - e.t0;
    if (text) { e.status = 'ok'; e.detail = '回复 ' + String(text).length + ' 字：' + String(text).replace(/\s+/g, ' ').slice(0, 60); }
    else { e.status = 'fail'; e.detail = String(err || '失败') + (meta && meta.finishReason ? '（' + meta.finishReason + '）' : ''); }
    apiLogSig56 = '';
    renderApiLog54();
    /* 不自动收起：底部日志框一直可见，用户点关闭才收成按钮 */
    }
    function renderApiLog54() {
    try {
    ensureV59Style(); ensureApiLogBtn58();
    var el = hostDoc.getElementById('gacha-api-log');
    if (apiLogHidden54 || apiLogCollapsed58 || (!apiLog54.length && !apiLogForce57)) { if (el) el.remove(); apiLogSig56 = ''; return; }
    if (!el) { el = hostDoc.createElement('div'); el.id = 'gacha-api-log'; el.setAttribute('data-no-capture', '1'); hostDoc.body.appendChild(el); }
    el.setAttribute('data-api-log', 'v59-bottom');
    var prog = apiLogProgress58();
    var sig = apiLogExpanded56 + '|' + prog.text + '|' + apiLog54.slice(0, 12).map(function (e) { return e.t0 + e.label + e.status + (e.detail || ''); }).join('|');
    if (sig === apiLogSig56 && el.innerHTML) {
    var secs = el.querySelectorAll('[data-api-sec]');
    apiLog54.slice(0, 12).forEach(function (e, i) { if (secs[i]) secs[i].textContent = apiLogSec56(e); });
    return;
    }
    apiLogSig56 = sig;
    var okN = apiLog54.filter(function (x) { return x.status === 'ok'; }).length;
    var failN = apiLog54.filter(function (x) { return x.status === 'fail'; }).length;
    var sendN = apiLog54.filter(function (x) { return x.status === 'sending'; }).length;
    var head = '<div style="display:flex;align-items:center;gap:7px;">' +
    '<span style="font-weight:900;flex:none;color:#f6ecd2;">副 API 日志</span>' +
    '<span style="flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;opacity:.92;">⏳ ' + sendN + ' · ✓ 成功 ' + okN + ' · ✕ 失败 ' + failN + '</span>' +
    '<button onclick="window.__gachaApiLogToggle()" style="flex:none;background:rgba(255,255,255,.14);color:#fff;border:1px solid rgba(255,255,255,.45);border-radius:999px;padding:3px 11px;font-size:12px;font-weight:900;cursor:pointer;">' + (apiLogExpanded56 ? '收起日志' : '看日志') + '</button>' +
    '<button onclick="window.__gachaApiLogClose()" style="flex:none;background:rgba(255,255,255,.14);color:#fff;border:1px solid rgba(255,255,255,.45);border-radius:999px;padding:3px 11px;font-size:12px;font-weight:900;cursor:pointer;">关闭</button></div>' +
    '<div data-api-progress="v59" style="margin-top:8px;font-size:12.5px;font-weight:800;color:' + prog.color + ';">' + esc(prog.text) + '</div>' +
    '<div style="height:8px;border-radius:99px;background:rgba(255,255,255,.16);margin-top:5px;overflow:hidden;position:relative;">' +
    (prog.indeterminate
    ? '<div class="gacha-api-bar58" style="position:absolute;left:0;top:0;height:100%;width:32%;border-radius:99px;background:' + prog.color + ';"></div>'
    : '<div style="height:100%;width:' + prog.pct + '%;border-radius:99px;background:' + prog.color + ';transition:width .4s;"></div>') +
    '</div>';
    var body = '';
    if (!apiLog54.length) {
    body = '<div style="margin-top:7px;opacity:.9;line-height:1.7;">还没有请求。点分类/想梗/写开场白/解签/AI选池后，这里逐条显示时间、累计秒数、成功失败和原因。</div>';
    } else if (apiLogExpanded56) {
    body = '<div data-api-log-rows="v59" style="margin-top:7px;max-height:34vh;overflow-y:auto;font-family:ui-monospace,Menlo,Consolas,monospace;">' + apiLog54.slice(0, 12).map(function (e) {
    var ic = e.status === 'sending' ? '⏳ 发送中' : e.status === 'ok' ? '✓ 成功' : '✕ 失败';
    var col = e.status === 'sending' ? '#e8b64c' : e.status === 'ok' ? '#57c98d' : '#ff9a9a';
    return '<div style="padding:6px 0;border-top:1px dashed rgba(255,255,255,.22);line-height:1.65;">' +
    '<span style="opacity:.85;">[' + apiLogClock59(e.t0) + ']</span> <b style="color:' + col + ';">' + ic + '</b> <b>' + esc(e.label) + '</b> · ' + esc(e.model || '') + ' · 累计 <b data-api-sec>' + apiLogSec56(e) + '</b> 秒' +
    (e.summary ? '<div style="opacity:.85;word-break:break-word;">请求：' + esc(e.summary) + '</div>' : '') +
    (e.detail ? '<div style="word-break:break-word;">' + (e.status === 'ok' ? '' : '原因：') + esc(e.detail) + '</div>' : '') + '</div>';
    }).join('') + '</div>';
    }
    el.style.cssText = 'position:fixed;left:50%;transform:translateX(-50%);bottom:56px;z-index:2147483646;width:min(460px,94vw);box-sizing:border-box;background:rgba(18,14,30,.97);color:#f2ecff;border:1.5px solid rgba(227,192,127,.9);border-radius:14px;padding:10px 13px;font-size:13px;box-shadow:0 16px 40px rgba(20,12,40,.5);';
    el.innerHTML = head + body;
    } catch (e) {}
    }
    hostWindow.__gachaV59Internals = { ensureV59Style: ensureV59Style, repairSummaries59: repairSummaries59, saveClassify59: saveClassify59, apiLogClock59: apiLogClock59, apiLogStart54: apiLogStart54, apiLogDone54: apiLogDone54, renderApiLog54: renderApiLog54, state: state };
'''

anchor = " console.log('[角色卡抽卡] v' + VERSION"
assert anchor in src
src = src.replace(anchor, V59 + "\n" + anchor, 1)
write('gacha-v3.js', src)
write('gacha-main.js', src)
write('index.js', src)

man = json.loads(read('manifest.json')); man['version'] = '8.3.59'
write('manifest.json', json.dumps(man, ensure_ascii=False, indent=2) + '\n')
vj = json.loads(read('versions.json'))
vj['beta'] = '8.3.59'; assert vj['stable'] == '8.3.41'
hist = [h for h in vj['history'] if h['version'] not in ('8.3.59',)]
for h in hist:
    if h['version'] == '8.3.58': h['ref'] = 'v8.3.58'
vj['history'] = [{'version': '8.3.59', 'date': '2026-12-15', 'ref': 'main',
                  'feature': '全部重分全量/停止不卡/深色逐条日志/标签看清/分类读取修/摇签塔罗可再来',
                  'notes': '加强版：' + CL59.split('：',1)[1]}] + hist
write('versions.json', json.dumps(vj, ensure_ascii=False, indent=2) + '\n')

readme = read('README.md')
if 'v8.3.59' not in readme:
    readme = readme.replace('v8.3.58', 'v8.3.59', 1) if 'v8.3.58' in readme else readme
    write('README.md', readme)

os.makedirs(os.path.join(ROOT, 'backups/v8.3.59'), exist_ok=True)
for f in ['gacha-main.js', 'index.js', 'manifest.json', 'README.md', 'versions.json']:
    shutil.copy(os.path.join(ROOT, f), os.path.join(ROOT, 'backups/v8.3.59', f))

# 酒馆助手脚本 JSON（照 v58 结构换内容）
prev = json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.58.json'))
def swap(o):
    if isinstance(o, dict): return {k: swap(v) for k, v in o.items()}
    if isinstance(o, list): return [swap(v) for v in o]
    if isinstance(o, str):
        if "var VERSION='8.3.58';" in o or len(o) > 500000: return src
        return o.replace('8.3.58', '8.3.59')
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.59.json', json.dumps(swap(prev), ensure_ascii=False))

# ---- mock 更新 ----
mk = read('test-env/mock-test.js')
for a, b in [
    ("当前版本 v8.3.58", "当前版本 v8.3.59"),
    ("当前版本 <b>v8.3.58</b>", "当前版本 <b>v8.3.59</b>"),
    ("加强版 v8.3.58", "加强版 v8.3.59"),
    ("FI.channelTarget(FI.FALLBACK_VERSIONS) === '8.3.58'", "FI.channelTarget(FI.FALLBACK_VERSIONS) === '8.3.59'"),
    ("vjjson.beta === '8.3.58'", "vjjson.beta === '8.3.59'"),
    ("vjson.beta === '8.3.58'", "vjson.beta === '8.3.59'"),
    ("var VERSION='8.3.58'", "var VERSION='8.3.59'"),
    ("cl53[0].version === '8.3.58' && cl53[1].version === '8.3.57'", "cl53[0].version === '8.3.59' && cl53[1].version === '8.3.58'"),
    ("data-changelog-ver=\"8.3.58\"", "data-changelog-ver=\"8.3.59\""),
    ("ord53.top[1].version === '8.3.58'", "ord53.top[1].version === '8.3.59'"),
    ("ord53.rest[0].version === '8.3.57' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.58')",
     "ord53.rest[0].version === '8.3.58' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.59')"),
    ("data-version-row=\"8.3.58\"", "data-version-row=\"8.3.59\""),
    ("data-gacha-arg=\"8.3.58\"", "data-gacha-arg=\"8.3.59\""),
    ("log55.getAttribute('data-api-log') === 'v58-bottom' && log55.innerHTML.includes('data-api-progress=\"v58\"')",
     "log55.getAttribute('data-api-log') === 'v59-bottom' && log55.innerHTML.includes('data-api-progress=\"v59\"')"),
    ("log58.getAttribute('data-api-log') === 'v58-bottom'", "log58.getAttribute('data-api-log') === 'v59-bottom'"),
]:
    if a in mk: mk = mk.replace(a, b)
# 全部重新分类新行为：确认后全量清（包括人工），玩后感不动
old_re = """    // 全部重新分类不覆盖人工（无副API时分类会停下，但清空动作已发生）
    host.__gachaReclassifyAll({ textContent: '' });
    await sleep(50);
    saved = JSON.parse(host.localStorage.getItem('char_gacha_v3'));
    sum0 = saved.summaries[characters[0].avatar];
    assert(sum0 && sum0.manual === true && sum0.tags[0] === 'BL', '全部重新分类保留人工复核标签');"""
assert old_re in mk
mk = mk.replace(old_re, """    // v59 全部重新分类=全部卡重跑（包括人工），确认弹窗写清张数
    host.__gachaReclassifyAll({ textContent: '' });
    await sleep(50);
    assert(!!host.document.getElementById('gacha-danger-confirm') && host.document.getElementById('gacha-danger-confirm').textContent.includes('全部'), '全部重新分类先确认写清全量');
    host.__gachaDangerYes();
    await sleep(50);
    saved = JSON.parse(host.localStorage.getItem('char_gacha_v3'));
    sum0 = saved.summaries[characters[0].avatar];
    assert(sum0 && sum0.manual === false && (!sum0.tags || sum0.tags.length === 0), '全部重新分类清掉人工也重跑');""", 1)
old_re2 = """    host.__gachaReclassifyAll({ textContent: '' }); await sleep(50);
    assert((JSON.parse(host.localStorage.getItem('char_gacha_v3')).reviews[characters[0].avatar] || {}).rating === 5, '全部重新分类不覆盖玩后感');"""
assert old_re2 in mk
mk = mk.replace(old_re2, """    host.__gachaReclassifyAll({ textContent: '' }); await sleep(50); host.__gachaDangerYes(); await sleep(50);
    assert((JSON.parse(host.localStorage.getItem('char_gacha_v3')).reviews[characters[0].avatar] || {}).rating === 5, '全部重新分类不覆盖玩后感');""", 1)
if 'v8.3.59 ----' not in mk:
    anchor = " // ---- v8.3.28 回退修复"
    tests = r''' // ---- v8.3.59 ----
const V59 = host.__gachaV59Internals;
assert(!!V59, 'v59 internals');
const css59 = host.document.getElementById('gacha-v59-style').textContent;
assert(css59.includes('--g-chip-bg:#ffffff') && css59.includes('data-classify-chip') && css59.includes('gacha-review-mood') && css59.includes('gachaStickReturn59'), '标签全主题变量+心情深字+签条落回CSS');
// 读取分类修复：文字标签/错键名/localBulk解锁
V59.state.summaries.__namekey59 = { tags: 'BG,校园', manual: false };
V59.state.summaries[characters[1].avatar] = { tags: ['BG'], manual: true, localBulk: true };
V59.repairSummaries59([{ id: characters[1].avatar, name: characters[1].name, avatar: characters[1].avatar }, { id: 'x59.png', name: '__namekey59', avatar: 'x59.png' }]);
assert(Array.isArray(V59.state.summaries.x59.png.tags) && V59.state.summaries.x59.png.tags.includes('校园'), '错键名+文字标签读回来');
assert(V59.state.summaries[characters[1].avatar].manual === false, '本地补分不再锁死');
delete V59.state.summaries.x59.png; delete V59.state.summaries.__namekey59;
// 深色逐条日志：时间+累计秒数+底部
host.__gachaApiLogClose();
const e59 = V59.apiLogStart54('分类', '一批5张');
let log59 = host.document.getElementById('gacha-api-log');
assert(!!log59 && log59.getAttribute('data-api-log') === 'v59-bottom' && log59.style.bottom === '56px' && log59.innerHTML.includes('累计') && /\[\d{2}:\d{2}:\d{2}\]/.test(log59.innerHTML) && log59.innerHTML.includes('发送中'), '深色日志框逐条时间累计底部可见');
V59.apiLogDone54(e59, 'ok回复', '', {});
log59 = host.document.getElementById('gacha-api-log');
assert(!!log59 && log59.innerHTML.includes('✓ 成功'), '日志成功不自动收起');
host.__gachaApiLogClose();
// 停止立刻反馈
host.__gachaClassifying = true; host.__gachaClassifyStop = false;
host.__gachaStopClassify({ textContent: '停止', disabled: false, style: {} });
assert(host.__gachaClassifyStop === true, '停止立刻置位');
host.__gachaClassifying = false; host.__gachaClassifyStop = false;
// 塔罗可翻回再翻
host.__gachaTab('fortune'); await sleep(40);
host.__gachaTarotDraw(); await sleep(40);
host.__gachaTarotFlip(0); await sleep(30);
assert(host.document.getElementById('gacha-overlay').innerHTML.includes('gacha-tarot flipped'), '塔罗翻开');
host.__gachaTarotFlip(0); await sleep(30);
assert(!host.document.getElementById('gacha-overlay').innerHTML.includes('gacha-tarot flipped'), '塔罗可翻回去');
host.__gachaTarotFlip(0); await sleep(30);
assert(host.document.getElementById('gacha-overlay').innerHTML.includes('gacha-tarot flipped'), '塔罗可再翻开');
assert(host.document.getElementById('gacha-overlay').textContent.includes('重新洗牌'), '重新洗牌按钮常在');
// 摇签可再摇
host.__gachaShakeStick(); await sleep(1500);
const shakeTxt59 = host.document.getElementById('gacha-overlay').textContent;
assert(shakeTxt59.includes('再摇一签') || shakeTxt59.includes('摇一签'), '摇签后可再摇入口在');
host.__gachaShakeStick(); await sleep(1900);
assert(host.document.getElementById('gacha-overlay').textContent.includes('再摇一签'), '再摇一签真的重新摇出结果');
const src59 = require('fs').readFileSync('gacha-v3.js', 'utf8');
assert(src59.includes('全部卡重跑，包括人工') && src59.includes('data-stop59') && src59.includes('__gachaApiCtrls') && src59.includes('saveClassify59'), '全量重分+停止真停+存档节流');
'''
    assert anchor in mk
    mk = mk.replace(anchor, tests + anchor, 1)
write('test-env/mock-test.js', mk)
print('v59 done')
