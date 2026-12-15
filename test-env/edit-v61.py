#!/usr/bin/env python3
# v8.3.60 -> v8.3.61 加强版（stable 8.3.41 不动）：小窗乱跳修/分类小窗重做/API日志贴按钮下真修
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f: return f.read()
def write(p, s):
    with open(os.path.join(ROOT, p), 'w', encoding='utf-8') as f: f.write(s)

src = read('gacha-v3.js')
assert "var VERSION='8.3.60';" in src
src = src.replace("var VERSION='8.3.60';", "var VERSION='8.3.61';", 1)
CL61 = "v8.3.61（加强版）：小窗乱跳根因修（旧小窗每0.9秒把大窗缩小的样式又加回来、和新小窗打架，加上每1.5秒全量重绘重置位置——现在小窗只建一次、位置只在拖动/调大小时变，进度只更新数字不重绘，不再乱跳不闪）；分类小窗重做有用好看（紧凑小卡不再一大块空白：已分/总数进度条、当前卡头像+名字+人设片段+已有小标签、BG/BL/GL/多人群像/系统工具卡五大类、跳过这张、撤销上一张、开始AI分类，点完自动下一张且不再弹一堆提示、不再偷偷重渲染大窗）；副API日志贴按钮下真修（根因是点完按钮面板立刻重渲染把日志框冲掉、按钮文字又变了找不到锚点——现在按按钮的点击处理认锚点，面板每次重渲染后日志自动贴回原按钮正下方，分类/解签/想梗/开场白/提炼/AI选池/测试连接都一样，成功失败逐条时间累计秒数，不自动消失，点关闭才关）。"
src = src.replace("var CHANGELOG = 'v8.3.60（加强版）", "var CHANGELOG = '" + CL61 + "v8.3.60（加强版）", 1)
old_fb = "feature: '运势黄历卡/删签筒命运翻牌/真小窗可拖可调/快捷进快速回复/日志贴按钮下/标签对比'"
assert old_fb in src
src = src.replace(old_fb, "feature: '小窗不乱跳/分类小窗重做/日志真贴按钮下'", 1)
src, n = re.subn(r"(history: \[\s*\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: '[^']*', notes: ')[^']*(' \},)",
    lambda m: m.group(1) + "加强版：" + CL61.split('：',1)[1] + m.group(2) + "\n { version: '8.3.60', date: '2026-12-15', ref: 'v8.3.60', feature: '运势黄历卡/删签筒命运翻牌/真小窗可拖可调/快捷进快速回复/日志贴按钮下/标签对比', notes: '加强版：运势黄历卡、删签筒命运翻牌、真小窗可拖可调、快捷进快速回复、日志贴按钮下、标签对比'},",
    src, count=1)
assert n == 1, 'fallback notes'
src = src.replace("var CHANGELOG_FEATURES = {", "var CHANGELOG_FEATURES = {\n        '8.3.61': '小窗不乱跳/分类小窗重做/日志真贴按钮下',", 1)

BLOCK = r'''
    // ================= v8.3.61 小窗乱跳/分类小窗重做/日志贴按钮真修 =================
    /* 根因1：v59 applyMini59 每0.9秒给 overlay 加 gacha-mini59（大窗缩小74vw），
       v60 renderMini60 又删掉它并隐藏 modal，两套小窗打架=乱跳。v61 只留一套。 */
    function applyMini59() { try { var ov = hostDoc.getElementById('gacha-overlay'); if (ov) ov.classList.remove('gacha-mini59'); } catch (e) {} }
    function ensureV61Style() {
    var id = 'gacha-v61-style'; var el = hostDoc.getElementById(id);
    if (!el) { el = hostDoc.createElement('style'); el.id = id; }
    el.textContent =
    '#gacha-overlay.gacha-mini59{background:transparent!important;pointer-events:none!important}' +
    '#gacha-overlay.gacha-mini59 #gacha-modal{display:none!important}' +
    '#gacha-mini60{height:auto!important;max-height:min(72vh,560px)!important}' +
    '#gacha-mini60 .gacha-mini60-body{overflow-y:auto;-webkit-overflow-scrolling:touch}' +
    '#gacha-mini60 button{touch-action:manipulation}' +
    '#gacha-api-log{clear:both}';
    if (hostDoc.head && el.parentNode !== hostDoc.head) hostDoc.head.appendChild(el);
    return el;
    }
    try { ensureV61Style(); } catch (e) {}

    /* ---------- 3 API日志贴按钮下真修 ----------
       根因2：点按钮后 openPanel 立刻重渲染 modal，日志框被冲掉；
       且按钮文字会变（分类正在跑…），按文字找锚点找不到。
       修：点击时记按钮的 onclick 处理名+文字；每次 openPanel 后自动贴回；
       找不到同名按钮时按处理名找；再找不到才落到 modal 顶部内嵌（不飘底部）。 */
    var apiAnchor61 = { onclick: '', text: '', label: '' };
    try {
    hostDoc.addEventListener('click', function (e) {
        try {
            var b = e.target && e.target.closest ? e.target.closest('button') : null;
            if (!b || !b.closest('#gacha-overlay') || b.closest('#gacha-api-log')) return;
            var t = String(b.textContent || '').replace(/\s+/g, ' ').trim();
            var oc = String(b.getAttribute('onclick') || '');
            if (/副 ?API|AI|分类|想梗|开场白|解签|提炼|测试连接|重新分类|精准复核/.test(t) || /Classify|Api|API|Meme|Opening|Fortune|Extract|Pool/.test(oc)) {
                apiAnchor61 = { onclick: oc, text: t, label: t };
                try { b.setAttribute('data-api-anchor61', '1'); } catch (err) {}
            }
        } catch (err) {}
    }, true);
    } catch (e) {}
    function findApiAnchor61() {
    var modal = hostDoc.getElementById('gacha-modal');
    if (!modal) return null;
    var marked = modal.querySelector('[data-api-anchor61="1"]');
    if (marked) return marked;
    var btns = modal.querySelectorAll('button');
    var i, b;
    if (apiAnchor61.onclick) for (i = 0; i < btns.length; i++) { b = btns[i]; if (String(b.getAttribute('onclick') || '') === apiAnchor61.onclick) return b; }
    if (apiAnchor61.text) for (i = 0; i < btns.length; i++) { b = btns[i]; if (String(b.textContent || '').replace(/\s+/g, ' ').trim() === apiAnchor61.text) return b; }
    /* 分类跑起来按钮文字变了：认停止/正在跑按钮，日志贴它下面一样在分类区 */
    for (i = 0; i < btns.length; i++) { b = btns[i]; if (/分类正在跑|正在停止|停止分类|AI 分类中/.test(String(b.textContent || ''))) return b; }
    for (i = 0; i < btns.length; i++) { b = btns[i]; if (/副 ?API|批量AI分类|全部重新分类|精准复核/.test(String(b.textContent || ''))) return b; }
    return null;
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
    /* 不自动消失：贴在按钮下一直可见，点关闭才关 */
    }
    function renderApiLog54() {
    try {
    ensureV61Style();
    var btnOld = hostDoc.getElementById('gacha-api-log-btn'); if (btnOld) btnOld.remove();
    var el = hostDoc.getElementById('gacha-api-log');
    if (apiLogHidden54 || (!apiLog54.length && !apiLogForce57)) { if (el) el.remove(); apiLogSig56 = ''; return; }
    if (!el) { el = hostDoc.createElement('div'); el.id = 'gacha-api-log'; el.setAttribute('data-no-capture', '1'); }
    el.setAttribute('data-api-log', 'v61-anchor');
    var anchor = findApiAnchor61();
    var modal = hostDoc.getElementById('gacha-modal');
    if (anchor && anchor.parentNode) {
        if (el.parentNode !== anchor.parentNode || el.previousSibling !== anchor) anchor.parentNode.insertBefore(el, anchor.nextSibling);
        el.style.cssText = 'position:static;display:block;width:100%;box-sizing:border-box;margin:8px 0;background:rgba(18,14,30,.97);color:#f2ecff;border:1.5px solid rgba(227,192,127,.9);border-radius:14px;padding:10px 12px;font-size:12.5px;text-align:left;';
    } else if (modal && !state.miniWindow) {
        /* 找不到按钮也不飘底部：内嵌 modal 顶部，照样看得见 */
        if (el.parentNode !== modal) modal.insertBefore(el, modal.firstChild);
        el.style.cssText = 'position:static;display:block;width:100%;box-sizing:border-box;margin:0 0 10px;background:rgba(18,14,30,.97);color:#f2ecff;border:1.5px solid rgba(227,192,127,.9);border-radius:14px;padding:10px 12px;font-size:12.5px;text-align:left;';
    } else {
        if (el.parentNode !== hostDoc.body) hostDoc.body.appendChild(el);
        el.style.cssText = 'position:fixed;left:10px;right:10px;bottom:10px;z-index:2147483646;box-sizing:border-box;background:rgba(18,14,30,.97);color:#f2ecff;border:1.5px solid rgba(227,192,127,.9);border-radius:14px;padding:10px 12px;font-size:12.5px;';
    }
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
    '<div data-api-progress="v61" style="margin-top:8px;font-size:12.5px;font-weight:800;color:' + prog.color + ';">' + esc(prog.text) + '</div>' +
    '<div style="height:8px;border-radius:99px;background:rgba(255,255,255,.16);margin-top:5px;overflow:hidden;position:relative;">' +
    (prog.indeterminate
    ? '<div class="gacha-api-bar58" style="position:absolute;left:0;top:0;height:100%;width:32%;border-radius:99px;background:' + prog.color + ';"></div>'
    : '<div style="height:100%;width:' + prog.pct + '%;border-radius:99px;background:' + prog.color + ';transition:width .4s;"></div>') +
    '</div>';
    var body = '';
    if (!apiLog54.length) body = '<div style="margin-top:7px;opacity:.9;line-height:1.7;">还没有请求。点分类/想梗/写开场白/解签/AI选池后，这里逐条显示时间、累计秒数、成功失败和原因。</div>';
    else if (apiLogExpanded56) body = '<div data-api-log-rows="v61" style="margin-top:7px;max-height:30vh;overflow-y:auto;font-family:ui-monospace,Menlo,Consolas,monospace;">' + apiLogRows60() + '</div>';
    el.innerHTML = head + body;
    } catch (e) {}
    }
    /* 面板每次重渲染后把日志贴回去（根因修复的核心） */
    var origOpenPanel61 = openPanel;
    openPanel = function () {
        var r = origOpenPanel61.apply(null, arguments);
        try {
            applyMini59();
            if ((apiLog54.length || apiLogForce57) && !apiLogHidden54) renderApiLog54();
            if (state.miniWindow) renderMini60();
        } catch (e) {}
        return r;
    };

    /* ---------- 1+2 小窗不乱跳 + 分类小窗重做 ----------
       只建一次、位置只在拖动时变、进度只改数字；高度贴合内容不再一大块空白 */
    var miniSig61 = '', miniDragging61 = false, miniSkip61 = {}, miniLast61 = null, miniMsg61 = '';
    function miniPos61() {
    var p = state.miniPos60 || {};
    var vw = hostWindow.innerWidth || 390, vh = hostWindow.innerHeight || 700;
    var w = Math.max(240, Math.min(p.w || Math.min(330, Math.round(vw * 0.86)), vw - 12));
    var x = (p.x != null ? p.x : vw - w - 8), y = (p.y != null ? p.y : Math.max(8, vh - 430));
    x = Math.max(4, Math.min(x, vw - w - 4)); y = Math.max(4, Math.min(y, vh - 120));
    return { x: x, y: y, w: w, h: p.h || 0 };
    }
    function miniCards61() {
    var cards = readCards();
    var pend = [], doneN = 0;
    cards.forEach(function (c) {
        var t = state.summaries[c.id] && state.summaries[c.id].tags;
        if (t && t.some(function (x) { return BIG_CATS.indexOf(x) >= 0; })) doneN++;
        else if (!miniSkip61[c.id]) pend.push(c);
    });
    if (!pend.length && Object.keys(miniSkip61).length) { miniSkip61 = {}; return miniCards61(); }
    return { total: cards.length, done: doneN, pend: pend };
    }
    function miniSnippet61(card) {
    var s = String((state.summaries[card.id] && (state.summaries[card.id].essence || state.summaries[card.id].title)) || card.description || card.personality || card.scenario || '');
    s = s.replace(/\{\{[^}]*\}\}/g, '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
    return s ? s.slice(0, 110) + (s.length > 110 ? '…' : '') : '这张卡没写人设描述，看名字和标签分。';
    }
    function miniBody61() {
    var info = miniCards61();
    var pctAll = info.total ? Math.round(info.done / info.total * 100) : 0;
    var head = '<div style="display:flex;justify-content:space-between;align-items:baseline;font-size:12.5px;color:#8a7a5f;"><span>已分类 <b style="color:#5a4632;">' + info.done + '/' + info.total + '</b></span><span>还剩 ' + info.pend.length + ' 张</span></div>' +
    '<div style="height:7px;border-radius:99px;background:#f0e4c8;margin:6px 0 10px;overflow:hidden;"><div data-mini-bar61 style="height:100%;width:' + pctAll + '%;background:linear-gradient(135deg,#3fae87,#7cc7a5);border-radius:99px;"></div></div>' +
    (miniMsg61 ? '<div style="font-size:12.5px;font-weight:800;color:#2e7d5b;margin-bottom:8px;">' + esc(miniMsg61) + '</div>' : '');
    if (hostWindow.__gachaClassifying) {
        var done = hostWindow.__gachaClassifyDone || 0, total = hostWindow.__gachaClassifyTotal || 0;
        var pct = total ? Math.round(done / total * 100) : 0;
        var rows = apiLog54.slice(0, 3).map(function (e) {
            var ic = e.status === 'sending' ? '⏳ 发送中' : e.status === 'ok' ? '✓ 成功' : '✕ 失败';
            return '<div style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">[' + apiLogClock59(e.t0) + '] ' + ic + ' ' + esc(e.label) + ' · 累计 <b data-api-sec>' + apiLogSec56(e) + '</b> 秒</div>';
        }).join('');
        return head + '<div style="font-weight:900;font-size:15px;">AI 分类中 <span data-mini-prog61>' + done + '/' + total + '（' + pct + '%）</span></div>' +
        '<div style="height:10px;border-radius:99px;background:#eee3cb;margin:8px 0;overflow:hidden;"><div data-mini-clsbar61 style="height:100%;width:' + pct + '%;background:linear-gradient(135deg,#3fae87,#7cc7a5);border-radius:99px;transition:width .4s;"></div></div>' +
        (rows ? '<div style="background:rgba(18,14,30,.95);color:#d8f3e3;border-radius:10px;padding:8px 10px;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:11.5px;line-height:1.75;">' + rows + '</div>' : '<div style="font-size:12.5px;color:#8a7a5f;">请求发出去后这里逐条显示日志。</div>') +
        '<div style="display:flex;gap:8px;margin-top:10px;"><button style="flex:1;padding:10px;border-radius:999px;border:1.5px solid #e58a8a;background:#fff0f0;color:#b03a3a;font-weight:900;cursor:pointer;" onclick="window.__gachaStopClassify(this)">停止分类</button>' +
        '<button style="flex:1;padding:10px;border-radius:999px;border:1.5px solid #d9c9a3;background:#fff;color:#5a4632;font-weight:900;cursor:pointer;" onclick="window.__gachaToggleMini()">展开大窗</button></div>' +
        '<div style="font-size:12px;color:#8a7a5f;margin-top:8px;">分类后台跑，上面酒馆正文照常看照常玩。</div>';
    }
    if (!info.pend.length) {
        return head + '<div style="line-height:1.8;font-weight:800;">分类都分完了 🎉</div><div style="font-size:12.5px;color:#8a7a5f;">点「展开」回大窗抽卡，或点 × 关小窗。</div>';
    }
    var card = info.pend[0];
    var small = ((state.summaries[card.id] && state.summaries[card.id].tags) || []).filter(function (t) { return BIG_CATS.indexOf(t) < 0; }).slice(0, 4);
    var catBtn = function (t) {
        return '<button style="padding:12px 4px;border-radius:13px;border:1.5px solid #d9c9a3;background:linear-gradient(160deg,#fffdf6,#fdf0d8);color:#5a4632;font-weight:900;font-size:15px;cursor:pointer;" onclick="window.__gachaMiniTag61(\'' + esc(card.id) + '\',\'' + t + '\')">' + t + '</button>';
    };
    return head +
    '<div style="display:flex;gap:11px;align-items:flex-start;">' +
    (card.img ? '<img loading="lazy" decoding="async" src="' + esc(card.img) + '" style="width:58px;height:78px;object-fit:cover;object-position:top;border-radius:10px;flex:none;border:1.5px solid #e8d9b8;">' : '<div style="width:58px;height:78px;border-radius:10px;flex:none;background:#f7ead0;display:flex;align-items:center;justify-content:center;font-size:24px;">🃏</div>') +
    '<div style="flex:1;min-width:0;"><div style="font-weight:900;font-size:16px;line-height:1.35;word-break:break-all;">' + esc(card.name) + '</div>' +
    (small.length ? '<div style="margin-top:5px;">' + small.map(function (t) { return '<span style="display:inline-block;background:#eef7f1;color:#3d7a5c;border:1px solid #cfe3d8;border-radius:999px;padding:1px 9px;margin:0 4px 3px 0;font-size:12px;font-weight:800;">' + esc(t) + '</span>'; }).join('') + '</div>' : '') +
    '<div style="font-size:12.5px;line-height:1.65;color:#6d5f4a;margin-top:4px;">' + esc(miniSnippet61(card)) + '</div></div></div>' +
    '<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;margin-top:12px;">' + ['BG','BL','GL'].map(catBtn).join('') + '</div>' +
    '<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px;">' + ['多人群像','系统工具卡'].map(catBtn).join('') + '</div>' +
    '<div style="display:flex;gap:8px;margin-top:10px;">' +
    '<button style="flex:1;padding:9px 4px;border-radius:999px;border:1.5px solid #d9c9a3;background:#fff;color:#5a4632;font-weight:900;cursor:pointer;" onclick="window.__gachaMiniSkip61(\'' + esc(card.id) + '\')">跳过这张</button>' +
    '<button style="flex:1;padding:9px 4px;border-radius:999px;border:1.5px solid #d9c9a3;background:#fff;color:#5a4632;font-weight:900;cursor:pointer;opacity:' + (miniLast61 ? '1' : '.45') + ';" onclick="window.__gachaMiniUndo61()">撤销上一张</button>' +
    '<button style="flex:1.2;padding:9px 4px;border-radius:999px;border:0;background:linear-gradient(135deg,#3fae87,#7cc7a5);color:#fff;font-weight:900;cursor:pointer;" onclick="window.__gachaMiniAi61(this)">AI 全部分</button></div>';
    }
    hostWindow.__gachaMiniTag61 = function (id, tag) {
    try {
        var old = state.summaries[id] ? JSON.parse(JSON.stringify(state.summaries[id])) : null;
        var cur = state.summaries[id] || (state.summaries[id] = {});
        var tags = (cur.tags || []).filter(function (x) { return BIG_CATS.indexOf(x) < 0; });
        tags.unshift(tag);
        cur.tags = tags; cur.manual = true; cur.manualAt = Date.now();
        miniLast61 = { id: id, prev: old };
        var cards = readCards(); var c = null;
        for (var i = 0; i < cards.length; i++) if (cards[i].id === id) { c = cards[i]; break; }
        miniMsg61 = '✓ ' + (c ? c.name : '') + ' → ' + tag;
        save();
        try { syncReviewTags58(id); } catch (e) {}
    } catch (e) {}
    miniSig61 = ''; renderMini60();
    };
    hostWindow.__gachaMiniTag60 = hostWindow.__gachaMiniTag61;
    hostWindow.__gachaMiniSkip61 = function (id) { miniSkip61[id] = 1; miniMsg61 = '已跳过，之后还会再出现'; miniSig61 = ''; renderMini60(); };
    hostWindow.__gachaMiniUndo61 = function () {
    if (!miniLast61) return;
    if (miniLast61.prev) state.summaries[miniLast61.id] = miniLast61.prev; else delete state.summaries[miniLast61.id];
    miniLast61 = null; miniMsg61 = '已撤销上一张'; save(); miniSig61 = ''; renderMini60();
    };
    hostWindow.__gachaMiniAi61 = function (btn) { miniMsg61 = ''; try { hostWindow.__gachaClassifyAll(btn); } catch (e) {} miniSig61 = ''; setTimeout(function () { renderMini60(); }, 80); };
    function renderMini60() {
    try {
    ensureV61Style(); applyMini59();
    var on = state.miniEnabled !== false && !!state.miniWindow;
    var ov = hostDoc.getElementById('gacha-overlay');
    if (ov) { ov.classList.toggle('gacha-mini60-on', on); ov.classList.remove('gacha-mini59'); ov.setAttribute('data-mini60', on ? 'mini' : 'big'); ov.setAttribute('data-mini59', on ? 'mini' : 'big'); }
    var el = hostDoc.getElementById('gacha-mini60');
    if (!on) { if (el) el.remove(); miniSig61 = ''; return; }
    if (miniDragging61 && el) return; /* 拖动中绝不重绘=不乱跳 */
    var info = miniCards61();
    var sig = (hostWindow.__gachaClassifying ? 'cls' + (hostWindow.__gachaClassifyDone || 0) + '/' + (hostWindow.__gachaClassifyTotal || 0) + '|' + (apiLog54[0] ? apiLog54[0].t0 + apiLog54[0].status : '') : 'man' + (info.pend[0] ? info.pend[0].id : '-') + '|' + info.done + '/' + info.total + '|' + miniMsg61 + '|' + (miniLast61 ? miniLast61.id : ''));
    if (el && sig === miniSig61) {
        /* 只更新秒数数字，不动位置不重绘 */
        var secs = el.querySelectorAll('[data-api-sec]');
        apiLog54.slice(0, 3).forEach(function (e, i) { if (secs[i]) secs[i].textContent = apiLogSec56(e); });
        return;
    }
    miniSig61 = sig;
    if (!el) {
        el = hostDoc.createElement('div'); el.id = 'gacha-mini60'; el.setAttribute('data-no-capture', '1');
        el.innerHTML = '<div class="gacha-mini60-head" data-mini-drag61="1"><span style="font-weight:900;flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">⧉ 分类小窗</span>' +
        '<button style="flex:none;padding:5px 13px;border-radius:999px;border:1.5px solid #d9c9a3;background:#fff;color:#5a4632;font-weight:900;cursor:pointer;" onclick="window.__gachaToggleMini()">展开</button>' +
        '<button aria-label="关闭小窗" style="flex:none;width:30px;height:30px;border-radius:50%;border:1.5px solid #e0b4a8;background:#fff;color:#b03a3a;font-weight:900;cursor:pointer;" onclick="window.__gachaMiniClose60()">×</button></div>' +
        '<div class="gacha-mini60-body" data-mini-body61="1"></div>' +
        '<div class="gacha-mini60-resize" data-mini-resize61="1" title="拖这里调大小"></div>';
        hostDoc.body.appendChild(el);
        bindMiniDrag61(el);
        var p0 = miniPos61();
        el.style.left = p0.x + 'px'; el.style.top = p0.y + 'px'; el.style.width = p0.w + 'px';
        if (p0.h) el.style.maxHeight = p0.h + 'px';
        el.dataset.pos61 = JSON.stringify(state.miniPos60 || {});
    } else {
        /* 位置只在存档被外部改动时同步，平时绝不重置 */
        var posKey = JSON.stringify(state.miniPos60 || {});
        if (el.dataset.pos61 !== posKey) {
            var p = miniPos61();
            el.style.left = p.x + 'px'; el.style.top = p.y + 'px'; el.style.width = p.w + 'px';
            if (p.h) el.style.maxHeight = p.h + 'px';
            el.dataset.pos61 = posKey;
        }
    }
    var bodyEl = el.querySelector('[data-mini-body61]');
    if (bodyEl) bodyEl.innerHTML = miniBody61();
    } catch (e) {}
    }
    function bindMiniDrag61(el) {
    if (el.dataset.bound61) return;
    el.dataset.bound61 = '1';
    var drag = null, raf = 0;
    function apply() {
        raf = 0;
        if (!drag) return;
        el.style.left = drag.x + 'px'; el.style.top = drag.y + 'px'; el.style.width = drag.w + 'px';
        if (drag.h) el.style.maxHeight = drag.h + 'px';
    }
    function queue() { if (!raf) raf = (hostWindow.requestAnimationFrame || function (f) { return setTimeout(f, 16); })(apply); }
    el.addEventListener('pointerdown', function (e) {
        try {
            var isResize = e.target && e.target.closest && e.target.closest('[data-mini-resize61]');
            var isHead = e.target && e.target.closest && e.target.closest('[data-mini-drag61]');
            if (!isResize && !isHead) return;
            if (e.target.closest('button')) return;
            var rect = el.getBoundingClientRect();
            drag = { mode: isResize ? 'resize' : 'move', sx: e.clientX, sy: e.clientY, x: rect.left, y: rect.top, w: rect.width, h: rect.height };
            miniDragging61 = true;
            if (el.setPointerCapture) try { el.setPointerCapture(e.pointerId); } catch (err) {}
            e.preventDefault();
        } catch (err) {}
    });
    el.addEventListener('pointermove', function (e) {
        if (!drag) return;
        try {
            var dx = e.clientX - drag.sx, dy = e.clientY - drag.sy;
            var vw = hostWindow.innerWidth || 390, vh = hostWindow.innerHeight || 700;
            if (drag.mode === 'move') {
                drag.x = Math.max(4, Math.min(drag.x0 != null ? drag.x0 + dx : drag.x + dx, vw - drag.w - 4));
                drag.y = Math.max(4, Math.min(drag.y0 != null ? drag.y0 + dy : drag.y + dy, vh - 90));
            } else {
                drag.w = Math.max(240, Math.min((drag.w0 || drag.w) + dx, vw - drag.x - 4));
                drag.h = Math.max(200, Math.min((drag.h0 || drag.h) + dy, vh - drag.y - 8));
            }
            if (drag.x0 == null) { drag.x0 = drag.x - (drag.mode === 'move' ? dx : 0); drag.y0 = drag.y - (drag.mode === 'move' ? dy : 0); drag.w0 = drag.w - (drag.mode === 'resize' ? dx : 0); drag.h0 = drag.h - (drag.mode === 'resize' ? dy : 0); }
            queue();
        } catch (err) {}
    });
    function end() {
        if (!drag) return;
        state.miniPos60 = { x: Math.round(drag.x), y: Math.round(drag.y), w: Math.round(drag.w), h: drag.mode === 'resize' ? Math.round(drag.h) : ((state.miniPos60 || {}).h || 0) };
        drag = null; miniDragging61 = false;
        try { saveState(); } catch (e) {}
        var el2 = hostDoc.getElementById('gacha-mini60');
        if (el2) el2.dataset.pos61 = JSON.stringify(state.miniPos60 || {});
    }
    el.addEventListener('pointerup', end);
    el.addEventListener('pointercancel', end);
    }
    hostWindow.__gachaMiniClose60 = function () { state.miniWindow = false; saveState(); miniSig61 = ''; renderMini60(); openPanel(); };
    hostWindow.__gachaToggleMini = function () {
    if (state.miniEnabled === false) { toast('小窗功能已在设置里关掉，去设置页打开'); return; }
    state.miniWindow = !state.miniWindow; saveState(); miniSig61 = '';
    if (state.miniWindow) { if (!hostDoc.getElementById('gacha-overlay')) openPanel(); renderMini60(); }
    else { renderMini60(); openPanel(); }
    };
    hostWindow.__gachaToggleMiniEnabled = function () {
    state.miniEnabled = state.miniEnabled === false ? true : false;
    if (!state.miniEnabled) state.miniWindow = false;
    saveState(); miniSig61 = ''; renderMini60(); openPanel();
    };
    hostWindow.__gachaV61Internals = { renderMini60: renderMini60, renderApiLog54: renderApiLog54, findApiAnchor61: findApiAnchor61, miniBody61: miniBody61, miniCards61: miniCards61, state: state };
    if (hostWindow.__gachaV60Internals) { hostWindow.__gachaV60Internals.renderMini60 = renderMini60; hostWindow.__gachaV60Internals.renderApiLog54 = renderApiLog54; }

'''
anchor = "\n console.log('[角色卡抽卡] v' + VERSION"
assert anchor in src
src = src.replace(anchor, BLOCK + anchor, 1)
write('gacha-v3.js', src)
write('gacha-main.js', src)
write('index.js', src)
man = json.loads(read('manifest.json')); man['version'] = '8.3.61'
write('manifest.json', json.dumps(man, ensure_ascii=False, indent=2) + '\n')
vj = json.loads(read('versions.json'))
vj['beta'] = '8.3.61'; vj['stable'] = '8.3.41'
hist = [h for h in vj.get('history', []) if h.get('version') != '8.3.61']
for h in hist:
    if h.get('version') == '8.3.60': h['ref'] = 'v8.3.60'
vj['history'] = [{'version': '8.3.61', 'date': '2026-12-15', 'ref': 'main',
  'feature': '小窗不乱跳/分类小窗重做/日志真贴按钮下',
  'notes': '加强版：' + CL61.split('：',1)[1]}] + hist
write('versions.json', json.dumps(vj, ensure_ascii=False, indent=2) + '\n')
readme = read('README.md')
readme = re.sub(r'8\.3\.60', '8.3.61', readme)
write('README.md', readme)
os.makedirs(os.path.join(ROOT, 'backups/v8.3.61'), exist_ok=True)
for f in ['gacha-main.js', 'index.js', 'manifest.json', 'README.md', 'versions.json']:
    shutil.copy(os.path.join(ROOT, f), os.path.join(ROOT, 'backups/v8.3.61', f))
# 酒馆助手脚本 JSON
try:
    sj = json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.60.json'))
    def walk(o):
        if isinstance(o, dict): return {k: walk(v) for k, v in o.items()}
        if isinstance(o, list): return [walk(v) for v in o]
        if isinstance(o, str) and '8.3.60' in o and len(o) < 200: return o.replace('8.3.60', '8.3.61')
        return o
    sj = walk(sj)
    s = json.dumps(sj, ensure_ascii=False)
    # 内容字段换新源码（找含 VERSION 的长字符串）
    def swap(o):
        if isinstance(o, dict): return {k: swap(v) for k, v in o.items()}
        if isinstance(o, list): return [swap(v) for v in o]
        if isinstance(o, str) and "var VERSION='8.3.60'" in o: return src
        return o
    sj = swap(sj)
    write('酒馆助手脚本-角色卡抽卡v8.3.61.json', json.dumps(sj, ensure_ascii=False, indent=2))
except Exception as e:
    print('script json skip', e)

# ---- mock 测试更新 ----
mk = read('test-env/mock-test.js')
for a, b in [("当前版本 v8.3.60", "当前版本 v8.3.61"), ("当前版本 <b>v8.3.60</b>", "当前版本 <b>v8.3.61</b>"),
             ("加强版 v8.3.60", "加强版 v8.3.61"), ("=== '8.3.60'", "=== '8.3.61'"),
             ("vj.beta === '8.3.60'", "vj.beta === '8.3.61'"), ("vjson.beta === '8.3.60'", "vjson.beta === '8.3.61'"),
             ("var VERSION='8.3.60'", "var VERSION='8.3.61'"),
             ("cl53[0].version === '8.3.60' && cl53[1].version === '8.3.59'", "cl53[0].version === '8.3.61' && cl53[1].version === '8.3.60'"),
             ('data-changelog-ver="8.3.60"', 'data-changelog-ver="8.3.61"'),
             ("ord53.top[1].version === '8.3.60'", "ord53.top[1].version === '8.3.61'"),
             ("ord53.rest[0].version === '8.3.59' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.60')",
              "ord53.rest[0].version === '8.3.60' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.61')"),
             ('data-version-row="8.3.60"', 'data-version-row="8.3.61"'),
             ('data-gacha-arg="8.3.60"', 'data-gacha-arg="8.3.61"'),
             ("bk60.version === '8.3.60'", "bk60.version === '8.3.61'"),
             ("data-api-log') === 'v60-anchor'", "data-api-log') === 'v61-anchor'"),
             ('data-api-progress="v60"', 'data-api-progress="v61"')]:
    mk = mk.replace(a, b)
tests = r'''
 // ---- v8.3.61 ----
const V61 = host.__gachaV61Internals;
assert(!!V61, 'v61 internals');
// 日志贴按钮下真修：点按钮->面板重渲染->日志自动贴回原按钮下
host.__gachaTab('fortune'); await sleep(50);
host.__gachaApiLogClose();
const aiBtn61 = Array.from(host.document.querySelectorAll('#gacha-modal button')).find(b => /副 ?API/.test(b.textContent));
assert(!!aiBtn61, 'v61占卜页副API按钮');
aiBtn61.click(); await sleep(80);
host.__gachaTab('fortune'); await sleep(60); // 模拟重渲染冲掉日志
host.__gachaApiLogOpen57(); await sleep(40);
let log61 = host.document.getElementById('gacha-api-log');
assert(!!log61 && log61.getAttribute('data-api-log') === 'v61-anchor' && log61.previousElementSibling && /副 ?API/.test(log61.previousElementSibling.textContent || ''), 'v61重渲染后日志贴回按钮下');
host.__gachaTab('gacha'); await sleep(60); host.__gachaTab('fortune'); await sleep(60);
log61 = host.document.getElementById('gacha-api-log');
assert(!!log61 && log61.previousElementSibling && /副 ?API/.test(log61.previousElementSibling.textContent || ''), 'v61切页回来日志还在按钮下不消失');
host.__gachaApiLogClose(); await sleep(20);
// 小窗不乱跳：旧 mini59 类不再被加回、位置不被定时重绘重置、内容有用
host.__gachaTab('settings'); await sleep(40);
if (!V61.state.miniWindow) host.__gachaToggleMini();
await sleep(60);
let mini61 = host.document.getElementById('gacha-mini60');
assert(!!mini61 && mini61.textContent.includes('分类小窗') && mini61.textContent.includes('已分类'), 'v61分类小窗进度在');
assert(!host.document.getElementById('gacha-overlay').classList.contains('gacha-mini59'), 'v61旧小窗类不再打架');
V61.state.miniPos60 = { x: 24, y: 40, w: 300, h: 0 };
V61.renderMini60(); await sleep(30);
mini61 = host.document.getElementById('gacha-mini60');
const left61 = mini61.style.left, html61 = mini61.innerHTML;
await sleep(1700); // 跨过旧1.5秒定时重绘
mini61 = host.document.getElementById('gacha-mini60');
assert(mini61.style.left === left61 && mini61.innerHTML === html61, 'v61小窗定时不重绘不乱跳');
assert(mini61.textContent.includes('系统工具卡') && mini61.textContent.includes('跳过这张') && mini61.textContent.includes('AI 全部分'), 'v61小窗五大类+跳过+AI有用');
// 小窗手动分类：点大类推进且不弹大窗
const pend61 = V61.miniCards61().pend;
if (pend61.length) {
  const cid61 = pend61[0].id;
  host.__gachaMiniTag61(cid61, 'BG'); await sleep(40);
  assert((V61.state.summaries[cid61].tags || []).includes('BG') && V61.state.miniWindow === true, 'v61小窗点大类分类推进不回大窗');
  host.__gachaMiniUndo61(); await sleep(40);
  assert(!(V61.state.summaries[cid61] && (V61.state.summaries[cid61].tags || []).includes('BG') && V61.state.summaries[cid61].manual), 'v61小窗撤销上一张');
}
// 小窗分类中进度+日志行
host.__gachaClassifying = true; host.__gachaClassifyDone = 300; host.__gachaClassifyTotal = 1325;
V61.renderMini60(); await sleep(30);
mini61 = host.document.getElementById('gacha-mini60');
assert(mini61.textContent.includes('300/1325') && mini61.textContent.includes('停止分类'), 'v61小窗分类进度停止');
host.__gachaClassifying = false;
host.__gachaMiniClose60(); await sleep(40);
assert(!host.document.getElementById('gacha-mini60'), 'v61小窗关闭真关');
const src61 = require('fs').readFileSync('gacha-v3.js', 'utf8');
assert(src61.includes('v61-anchor') && src61.includes('__gachaMiniTag61') && src61.includes('data-mini-body61'), 'v61源码在');
'''
anchor2 = " // ---- v8.3.28 回退修复"
assert anchor2 in mk
mk = mk.replace(anchor2, tests + anchor2, 1)
write('test-env/mock-test.js', mk)
print('v61 done')
