#!/usr/bin/env python3
# v8.3.61 草稿 -> 按优化预览定稿：小窗可编辑标签/快速分编辑分/保存防卡死/主题配套/日志贴按钮
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f: return f.read()
def write(p, s):
    with open(os.path.join(ROOT, p), 'w', encoding='utf-8') as f: f.write(s)

src = read('gacha-v3.js')
assert "var VERSION='8.3.61';" in src
assert 'v61b' not in src, 'already applied'

FEATURE61 = '小窗可编辑分类/快速分编辑分/保存防卡死/主题配套/日志贴按钮下'
CL61 = ("v8.3.61（加强版）：分类小窗按预览重做成真能编辑的小窗（跟当前美化主题整套配套，AO3深红/薄荷/推特深色换主题小窗跟着换，不再永远奶油色，也不再一大块空白、不再乱跳——位置只在拖动/调大小时变，进度只更新数字）；"
"小窗里能自己编辑分类：大类单选、小标签点×删、标签库在小窗内展开（题材/关系/性格/我常用分栏，可搜多选）、自己打新标签加上、稀有度SSR/SR/R也能改，卡名/人设字数/世界书字数看得到；"
"两种分法：快速分点大类自动下一张，编辑分随便改、点「保存并下一张」才走，改动有草稿自动留着、关小窗不丢；"
"保存防卡死：点保存只存这一张不重扫全部卡、保存中锁按钮防连点、存完读回校验、存失败留在小窗可重试改动不丢，保存后标人工复核AI批量不再覆盖；"
"让副API看看这张：建议可一键采用、也可填进小窗改完再存（填进去不算数，你点保存才算）；"
"副API日志必须贴在每个副API按钮正下方（分类/解签/想梗/开场白/提炼/AI选池/测试连接/小窗AI建议全一样，深色逐条框显示时间、发送中已等秒数、成功失败和原因；面板重渲染/切页回来自动贴回原按钮下，不再飘顶部底部挡操作，找不到按钮时先藏起来不污染别的页面）。")
src = re.sub(r"var CHANGELOG = 'v8\.3\.61（加强版）：.*?v8\.3\.60（加强版）",
             "var CHANGELOG = '" + CL61 + "v8.3.60（加强版）", src, count=1, flags=re.S)
src = src.replace("feature: '小窗不乱跳/分类小窗重做/日志真贴按钮下'",
                  "feature: '" + FEATURE61 + "'", 1)
src = src.replace("'8.3.61': '小窗不乱跳/分类小窗重做/日志真贴按钮下'",
                  "'8.3.61': '" + FEATURE61 + "'", 1)
src, n = re.subn(r"(\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: ')[^']*(', notes: ')[^']*(' \})",
                 lambda m: m.group(1) + FEATURE61 + m.group(2) + "加强版：" + CL61.split('：',1)[1] + m.group(3), src, count=1)
assert n == 1

# --- 日志：小窗内按钮也认锚点；无锚点/锚点在隐藏大窗时藏起来不污染页面 ---
src = src.replace("if (!b || !b.closest('#gacha-overlay') || b.closest('#gacha-api-log')) return;",
                  "if (!b || !(b.closest('#gacha-overlay') || b.closest('#gacha-mini60')) || b.closest('#gacha-api-log')) return;", 1)
old_find = """    function findApiAnchor61() {
    var modal = hostDoc.getElementById('gacha-modal');
    if (!modal) return null;
    var marked = modal.querySelector('[data-api-anchor61="1"]');
    if (marked) return marked;
    var btns = modal.querySelectorAll('button');"""
new_find = """    function findApiAnchor61() {
    var modal = hostDoc.getElementById('gacha-modal');
    var miniEl = hostDoc.getElementById('gacha-mini60');
    var scope = state.miniWindow ? miniEl : modal;
    if (!scope) return null;
    var marked = scope.querySelector('[data-api-anchor61="1"]');
    if (marked) return marked;
    var btns = scope.querySelectorAll('button');"""
assert old_find in src; src = src.replace(old_find, new_find, 1)
old_fallback = """    } else if (modal && !state.miniWindow) {
        /* 找不到按钮也不飘底部：内嵌 modal 顶部，照样看得见 */
        if (el.parentNode !== modal) modal.insertBefore(el, modal.firstChild);
        el.style.cssText = 'position:static;display:block;width:100%;box-sizing:border-box;margin:0 0 10px;background:rgba(18,14,30,.97);color:#f2ecff;border:1.5px solid rgba(227,192,127,.9);border-radius:14px;padding:10px 12px;font-size:12.5px;text-align:left;';
    } else {
        if (el.parentNode !== hostDoc.body) hostDoc.body.appendChild(el);
        el.style.cssText = 'position:fixed;left:10px;right:10px;bottom:10px;z-index:2147483646;box-sizing:border-box;background:rgba(18,14,30,.97);color:#f2ecff;border:1.5px solid rgba(227,192,127,.9);border-radius:14px;padding:10px 12px;font-size:12.5px;';
    }"""
new_fallback = """    } else {
        /* 当前页没有那个按钮（切页/小窗里）：先藏起来不污染别的页面，
           回到原页 openPanel 会自动贴回按钮正下方，日志数据不丢 */
        if (el.parentNode) el.remove();
        apiLogSig56 = '';
        return;
    }"""
assert old_fallback in src; src = src.replace(old_fallback, new_fallback, 1)

BLOCK = r'''
    // ================= v8.3.61b 小窗可编辑分类（优化预览定稿） =================
    function ensureV61bStyle() {
    var id = 'gacha-v61b-style'; var el = hostDoc.getElementById(id);
    if (!el) { el = hostDoc.createElement('style'); el.id = id; }
    el.textContent =
    '#gacha-mini60{background:var(--g-panel-card,#fffdf6)!important;color:var(--g-ink,#33302a)!important;border:1.5px solid var(--g-accent,rgba(180,150,90,.65))!important;font-family:var(--g-font,inherit)!important}' +
    '#gacha-mini60 .gacha-mini60-head{background:var(--g-tab-bg,#fdf6e3)!important;color:var(--g-ink,#33302a)!important;border-bottom:1px solid var(--g-row-border,#e8d9b8)}' +
    '#gacha-mini60 .m61-btn{padding:9px 6px;border-radius:var(--g-btn-radius,999px);border:1.5px solid var(--g-btn-border,#d9c9a3);background:var(--g-btn-bg,#fff);color:var(--g-btn-color,#5a4632);font-weight:900;cursor:pointer;font-family:inherit}' +
    '#gacha-mini60 .m61-btn:disabled{opacity:.5;cursor:default}' +
    '#gacha-mini60 .m61-primary{border:0;background:var(--g-primary,linear-gradient(135deg,#3fae87,#7cc7a5));color:var(--g-primary-color,#fff)}' +
    '#gacha-mini60 .m61-cat{padding:12px 4px;border-radius:var(--g-row-radius,13px);border:1.5px solid var(--g-btn-border,#d9c9a3);background:var(--g-btn-bg,#fff);color:var(--g-btn-color,#5a4632);font-weight:900;font-size:15px;cursor:pointer;font-family:inherit}' +
    '#gacha-mini60 .m61-on{background:var(--g-chip-on,linear-gradient(135deg,#3fae87,#7cc7a5))!important;color:var(--g-chip-on-color,#fff)!important;border-color:transparent!important}' +
    '#gacha-mini60 .m61-chip{display:inline-flex;align-items:center;gap:4px;background:var(--g-chip-bg,#eef7f1);color:var(--g-chip-color,#3d7a5c);border:1px solid var(--g-chip-border,#cfe3d8);border-radius:var(--g-chip-radius,999px);padding:3px 6px 3px 10px;margin:0 5px 5px 0;font-size:12.5px;font-weight:800}' +
    '#gacha-mini60 .m61-chip button{border:0;background:transparent;color:inherit;font-weight:900;cursor:pointer;padding:0 3px;font-size:13px}' +
    '#gacha-mini60 .m61-libchip{display:inline-block;background:var(--g-chip-bg,#fff);color:var(--g-chip-color,#5a4632);border:1.5px solid var(--g-chip-border,#d9c9a3);border-radius:var(--g-chip-radius,999px);padding:6px 12px;margin:0 6px 7px 0;font-size:13px;font-weight:800;cursor:pointer;font-family:inherit}' +
    '#gacha-mini60 .m61-input{flex:1;min-width:0;padding:10px 12px;border-radius:var(--g-input-radius,12px);border:1.5px solid var(--g-input-border,#d9c9a3);background:var(--g-input-bg,#fff);color:var(--g-input-color,#33302a);font-size:16px;font-family:inherit;box-sizing:border-box}' +
    '#gacha-mini60 .m61-sub{color:var(--g-sub,#8a7a5f)}' +
    '#gacha-mini60 .m61-track{height:8px;border-radius:99px;background:var(--g-track,#f0e4c8);overflow:hidden}' +
    '#gacha-mini60 .m61-fill{height:100%;border-radius:99px;background:var(--g-bar,linear-gradient(90deg,#3fae87,#7cc7a5));transition:width .4s}' +
    '#gacha-mini60 .m61-lib{max-height:190px;overflow-y:auto;-webkit-overflow-scrolling:touch;border:1.5px solid var(--g-row-border,#e8d9b8);border-radius:var(--g-row-radius,13px);padding:10px;background:var(--g-row-bg,rgba(255,255,255,.6))}';
    if (hostDoc.head && el.parentNode !== hostDoc.head) hostDoc.head.appendChild(el);
    return el;
    }
    try { ensureV61bStyle(); } catch (e) {}
    var MINI_THEME_VARS61 = ['--g-font','--g-ink','--g-sub','--g-accent','--g-primary','--g-primary-color','--g-btn-bg','--g-btn-color','--g-btn-border','--g-btn-radius','--g-chip-bg','--g-chip-color','--g-chip-border','--g-chip-radius','--g-chip-on','--g-chip-on-color','--g-input-bg','--g-input-color','--g-input-border','--g-input-radius','--g-row-bg','--g-row-border','--g-row-radius','--g-panel-card','--g-tab-bg','--g-tab-color','--g-track','--g-bar','--g-border-style'];
    function miniTheme61(el) {
    try {
        var modal = hostDoc.getElementById('gacha-modal');
        var theme = modal ? (modal.getAttribute('data-gacha-theme') || '') : '';
        el.setAttribute('data-gacha-theme', theme);
        el.setAttribute('data-mini-theme61', theme || 'default');
        if (modal && hostWindow.getComputedStyle) {
            var cs = hostWindow.getComputedStyle(modal);
            MINI_THEME_VARS61.forEach(function (v) {
                var val = cs.getPropertyValue(v);
                if (val && String(val).trim()) el.style.setProperty(v, String(val).trim());
            });
        }
        return theme;
    } catch (e) { return ''; }
    }
    var miniMode61 = state.miniMode61 === 'edit' ? 'edit' : 'quick';
    var miniDraft61 = (state.miniDraft61 && state.miniDraft61.id) ? state.miniDraft61 : null;
    var miniLib61 = { open: false, tab: '题材', q: '' };
    var miniSaving61 = false;
    var miniAi61 = { busy: false, suggest: null, err: '' };
    var miniDraftTimer61 = null;
    function miniPersist61() {
    state.miniDraft61 = miniDraft61; state.miniMode61 = miniMode61;
    if (miniDraftTimer61) return;
    miniDraftTimer61 = setTimeout(function () { miniDraftTimer61 = null; try { save(); } catch (e) {} }, 350);
    }
    function miniEnsureDraft61(card) {
    if (miniDraft61 && miniDraft61.id === card.id) return miniDraft61;
    var cur = state.summaries[card.id] || {};
    var tags = cur.tags || [];
    miniDraft61 = {
        id: card.id,
        big: tags.filter(function (t) { return BIG_CATS.indexOf(t) >= 0; })[0] || '',
        small: tags.filter(function (t) { return BIG_CATS.indexOf(t) < 0; }).slice(),
        rarity: rarityOf(card),
        dirty: false
    };
    return miniDraft61;
    }
    function miniDirty61() { if (miniDraft61) miniDraft61.dirty = true; miniPersist61(); miniSig61 = ''; renderMini60(); }
    var MINI_GENRE61 = '校园 职场 古风 仙侠 武侠 宫廷 江湖 豪门 娱乐圈 末世 科幻 星际 悬疑 系统 异能 权谋 重生 穿越 abo 哨向 现代 古代 未来 乡村 军旅 医疗 律师 警匪 黑道 吸血鬼 狼人 精灵 魔法 修仙 玄幻 奇幻 恐怖 惊悚 战争 历史 民国 兽人 人外'.split(' ');
    var MINI_REL61 = '追妻火葬场 破镜重圆 先婚后爱 强制爱 双向暗恋 契约婚姻 师生 青梅竹马 年上 年下 甜宠 虐恋 酸涩 救赎 暗恋 暧昧 欢喜冤家 骨科 兄妹 姐弟 伪骨科 包办 替身 白月光 朱砂痣 一见钟情 日久生情'.split(' ');
    function miniLibTags61() {
    var fw = frameworkTags().filter(function (t) { return BIG_CATS.indexOf(t) < 0; });
    var common = (state.miniCommonTags61 || []).slice();
    var groups = { '题材': [], '关系': [], '性格': [], '我常用': common };
    fw.forEach(function (t) {
        if (MINI_GENRE61.indexOf(t) >= 0) groups['题材'].push(t);
        else if (MINI_REL61.indexOf(t) >= 0) groups['关系'].push(t);
        else groups['性格'].push(t);
    });
    var list = groups[miniLib61.tab] || [];
    var q = String(miniLib61.q || '').trim();
    if (q) list = list.filter(function (t) { return t.indexOf(q) >= 0; });
    return list;
    }
    function miniBody61b() {
    var info = miniCards61();
    var pctAll = info.total ? Math.round(info.done / info.total * 100) : 0;
    var head = '<div style="display:flex;justify-content:space-between;align-items:baseline;font-size:12.5px;" class="m61-sub"><span>已分类 <b>' + info.done + '/' + info.total + '</b></span><span>还剩 ' + info.pend.length + ' 张</span></div>' +
    '<div class="m61-track" style="margin:6px 0 10px;"><div class="m61-fill" data-mini-bar61 style="width:' + pctAll + '%;"></div></div>' +
    (miniMsg61 ? '<div style="font-size:12.5px;font-weight:800;color:var(--g-accent,#2e7d5b);margin-bottom:8px;">' + esc(miniMsg61) + '</div>' : '');
    if (hostWindow.__gachaClassifying) {
        var done = hostWindow.__gachaClassifyDone || 0, total = hostWindow.__gachaClassifyTotal || 0;
        var pct = total ? Math.round(done / total * 100) : 0;
        var rows = apiLog54.slice(0, 3).map(function (e) {
            var ic = e.status === 'sending' ? '⏳ 发送中' : e.status === 'ok' ? '✓ 成功' : '✕ 失败';
            return '<div style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">[' + apiLogClock59(e.t0) + '] ' + ic + ' ' + esc(e.label) + ' · 累计 <b data-api-sec>' + apiLogSec56(e) + '</b> 秒</div>';
        }).join('');
        return head + '<div style="font-weight:900;font-size:15px;">AI 分类中 <span data-mini-prog61>' + done + '/' + total + '（' + pct + '%）</span></div>' +
        '<div class="m61-track" style="height:10px;margin:8px 0;"><div class="m61-fill" data-mini-clsbar61 style="width:' + pct + '%;"></div></div>' +
        (rows ? '<div style="background:rgba(18,14,30,.95);color:#d8f3e3;border-radius:10px;padding:8px 10px;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:11.5px;line-height:1.75;">' + rows + '</div>' : '<div class="m61-sub" style="font-size:12.5px;">请求发出去后这里逐条显示日志。</div>') +
        '<div style="display:flex;gap:8px;margin-top:10px;"><button class="m61-btn" style="flex:1;" onclick="window.__gachaStopClassify(this)">停止分类</button>' +
        '<button class="m61-btn" style="flex:1;" onclick="window.__gachaToggleMini()">展开大窗</button></div>' +
        '<div class="m61-sub" style="font-size:12px;margin-top:8px;">分类后台跑，上面酒馆正文照常看照常玩。</div>';
    }
    if (!info.pend.length) {
        return head + '<div style="line-height:1.8;font-weight:800;">分类都分完了 🎉</div><div class="m61-sub" style="font-size:12.5px;">点「展开」回大窗抽卡，或点 × 关小窗。</div>';
    }
    var card = info.pend[0];
    var d = miniEnsureDraft61(card);
    var personaLen = String(card.description || '').length + String(card.personality || '').length;
    var bookLen = String(card.bookText || '').length;
    var modeBtn = function (m, label) {
        return '<button class="m61-btn' + (miniMode61 === m ? ' m61-on' : '') + '" style="flex:1;padding:7px 4px;" onclick="window.__gachaMiniMode61(\'' + m + '\')">' + label + '</button>';
    };
    var catBtn = function (t) {
        return '<button class="m61-cat' + (d.big === t ? ' m61-on' : '') + '" onclick="window.__gachaMiniBig61(\'' + esc(card.id) + '\',\'' + t + '\')">' + t + '</button>';
    };
    var rarBtn = function (r) {
        return '<button class="m61-btn' + (d.rarity === r ? ' m61-on' : '') + '" style="padding:4px 12px;font-size:12.5px;" onclick="window.__gachaMiniRarity61(\'' + r + '\')">' + r + '</button>';
    };
    var chips = d.small.length ? d.small.map(function (t) {
        return '<span class="m61-chip">' + esc(t) + '<button aria-label="删标签" onclick="window.__gachaMiniDelTag61(\'' + esc(t) + '\')">×</button></span>';
    }).join('') : '<span class="m61-sub" style="font-size:12.5px;">还没小标签，从标签库选或自己打</span>';
    var suggestHtml = '';
    if (miniAi61.suggest && miniAi61.suggest.id === card.id) {
        var sg = miniAi61.suggest;
        suggestHtml = '<div style="margin-top:10px;border:1.5px dashed var(--g-accent,#3fae87);border-radius:var(--g-row-radius,13px);padding:10px;">' +
        '<div style="font-weight:900;font-size:13px;">副 API 建议：' + esc(sg.big || '没判大类') + (sg.small.length ? ' · ' + sg.small.map(esc).join(' · ') : '') + '</div>' +
        '<div style="display:flex;gap:8px;margin-top:8px;"><button class="m61-btn m61-primary" style="flex:1;" onclick="window.__gachaMiniAiAdopt61(true)">一键采用并保存</button>' +
        '<button class="m61-btn" style="flex:1;" onclick="window.__gachaMiniAiAdopt61(false)">填进小窗改完再存</button></div></div>';
    } else if (miniAi61.err) {
        suggestHtml = '<div style="margin-top:8px;font-size:12.5px;font-weight:800;color:#c0392b;">副 API 没给建议：' + esc(miniAi61.err) + '（日志在按钮下面）</div>';
    }
    var libHtml = '';
    if (miniLib61.open) {
        var tabs = ['题材','关系','性格','我常用'].map(function (t) {
            return '<button class="m61-btn' + (miniLib61.tab === t ? ' m61-on' : '') + '" style="padding:5px 12px;font-size:12.5px;" onclick="window.__gachaMiniLibTab61(\'' + t + '\')">' + t + '</button>';
        }).join('');
        var libTags = miniLibTags61();
        libHtml = '<div style="margin-top:10px;"><div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px;">' + tabs + '</div>' +
        '<input id="gacha-mini-libq61" class="m61-input" style="width:100%;margin-bottom:8px;" placeholder="搜标签" value="' + esc(miniLib61.q) + '" oninput="window.__gachaMiniLibQ61(this)">' +
        '<div class="m61-lib" data-mini-lib61="1">' + (libTags.length ? libTags.map(function (t) {
            var on = d.small.indexOf(t) >= 0;
            return '<button class="m61-libchip' + (on ? ' m61-on' : '') + '" onclick="window.__gachaMiniToggleTag61(\'' + esc(t) + '\')">' + (on ? '✓ ' : '') + esc(t) + '</button>';
        }).join('') : '<span class="m61-sub" style="font-size:12.5px;">这一栏还没有标签，自己打一个加上就会进「我常用」</span>') + '</div>' +
        '<div style="display:flex;gap:8px;margin-top:8px;"><button class="m61-btn" style="flex:1;" onclick="window.__gachaMiniClearSmall61()">清空小标签</button>' +
        '<button class="m61-btn" style="flex:1;" onclick="window.__gachaMiniLib61(false)">收起标签库</button></div></div>';
    }
    return head +
    '<div style="display:flex;gap:8px;margin-bottom:10px;">' + modeBtn('quick', '快速分 · 点大类下一张') + modeBtn('edit', '编辑分 · 改完点保存') + '</div>' +
    '<div style="display:flex;gap:11px;align-items:flex-start;">' +
    (card.img ? '<img loading="lazy" decoding="async" src="' + esc(card.img) + '" style="width:58px;height:78px;object-fit:cover;object-position:top;border-radius:10px;flex:none;border:1.5px solid var(--g-row-border,#e8d9b8);">' : '<div style="width:58px;height:78px;border-radius:10px;flex:none;background:var(--g-chip-bg,#f7ead0);display:flex;align-items:center;justify-content:center;font-size:24px;">🃏</div>') +
    '<div style="flex:1;min-width:0;"><div style="font-weight:900;font-size:16px;line-height:1.35;word-break:break-all;">' + esc(card.name) + '</div>' +
    '<div class="m61-sub" style="font-size:12px;margin-top:3px;">人设 ' + personaLen + ' 字 · 世界书 ' + bookLen + ' 字</div>' +
    '<div style="display:flex;gap:6px;margin-top:6px;">' + ['SSR','SR','R'].map(rarBtn).join('') + '</div>' +
    '<div class="m61-sub" style="font-size:12.5px;line-height:1.65;margin-top:6px;">' + esc(miniSnippet61(card)) + '</div></div></div>' +
    '<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;margin-top:12px;">' + ['BG','BL','GL'].map(catBtn).join('') + '</div>' +
    '<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px;">' + ['多人群像','系统工具卡'].map(catBtn).join('') + '</div>' +
    '<div style="margin-top:12px;font-weight:900;font-size:13px;">小标签（点 × 删这张的）</div>' +
    '<div style="margin-top:6px;">' + chips + '</div>' +
    '<div style="display:flex;gap:8px;margin-top:6px;"><input id="gacha-mini-custom61" class="m61-input" placeholder="自己打新标签，如 酸涩" onfocus="window.__gachaMiniKb61(true)" onblur="window.__gachaMiniKb61(false)" onkeydown="if(event.key===\'Enter\')window.__gachaMiniAddTag61()">' +
    '<button class="m61-btn m61-primary" style="flex:none;padding:9px 16px;" onclick="window.__gachaMiniAddTag61()">加上</button></div>' +
    '<div style="display:flex;gap:8px;margin-top:10px;"><button class="m61-btn" style="flex:1;" onclick="window.__gachaMiniLib61(' + (miniLib61.open ? 'false' : 'true') + ')">' + (miniLib61.open ? '收起标签库' : '打开标签库选') + '</button>' +
    '<button class="m61-btn" style="flex:1;" ' + (miniAi61.busy ? 'disabled' : '') + ' onclick="window.__gachaMiniAiSuggest61(this)">' + (miniAi61.busy ? '副 API 看着…' : '让副 API 看看这张') + '</button></div>' +
    suggestHtml + libHtml +
    '<div class="m61-sub" style="font-size:12px;margin-top:12px;">' + (d.dirty ? '● 有改动还没保存 · 草稿已自动留，关小窗不丢' : '没有未保存改动') + '</div>' +
    '<div style="display:flex;gap:8px;margin-top:8px;">' +
    '<button class="m61-btn m61-primary" style="flex:1.4;padding:12px 4px;font-size:15px;" ' + (miniSaving61 ? 'disabled' : '') + ' onclick="window.__gachaMiniSave61()">' + (miniSaving61 ? '保存中…' : '保存并下一张') + '</button>' +
    '<button class="m61-btn" style="flex:1;" onclick="window.__gachaMiniSkip61(\'' + esc(card.id) + '\')">跳过</button>' +
    '<button class="m61-btn" style="flex:1;opacity:' + (miniLast61 ? '1' : '.45') + ';" onclick="window.__gachaMiniUndo61()">撤销上一张</button></div>' +
    '<button class="m61-btn" style="width:100%;margin-top:8px;" onclick="window.__gachaMiniAi61(this)">AI 全部分剩下的</button>';
    }
    hostWindow.__gachaMiniMode61 = function (m) { miniMode61 = m === 'edit' ? 'edit' : 'quick'; miniPersist61(); miniSig61 = ''; renderMini60(); };
    hostWindow.__gachaMiniBig61 = function (id, tag) {
    var info = miniCards61(); var card = info.pend[0];
    if (!card || card.id !== id) return;
    var d = miniEnsureDraft61(card); d.big = tag;
    if (miniMode61 === 'quick') { d.dirty = true; hostWindow.__gachaMiniSave61(); }
    else miniDirty61();
    };
    hostWindow.__gachaMiniRarity61 = function (r) { if (miniDraft61) { miniDraft61.rarity = r; miniDirty61(); } };
    hostWindow.__gachaMiniDelTag61 = function (t) { if (miniDraft61) { miniDraft61.small = miniDraft61.small.filter(function (x) { return x !== t; }); miniDirty61(); } };
    hostWindow.__gachaMiniToggleTag61 = function (t) {
    if (!miniDraft61) return;
    var i = miniDraft61.small.indexOf(t);
    if (i >= 0) miniDraft61.small.splice(i, 1); else miniDraft61.small.push(t);
    miniDirty61();
    };
    hostWindow.__gachaMiniClearSmall61 = function () { if (miniDraft61) { miniDraft61.small = []; miniDirty61(); } };
    hostWindow.__gachaMiniAddTag61 = function () {
    var inp = hostDoc.getElementById('gacha-mini-custom61');
    var v = inp ? String(inp.value || '').trim() : '';
    if (!v || !miniDraft61) return;
    v.split(/[,，、\s]+/).filter(Boolean).forEach(function (t) {
        if (BIG_CATS.indexOf(t) >= 0) { miniDraft61.big = t; return; }
        if (miniDraft61.small.indexOf(t) < 0) miniDraft61.small.push(t);
        state.miniCommonTags61 = state.miniCommonTags61 || [];
        if (state.miniCommonTags61.indexOf(t) < 0) state.miniCommonTags61.unshift(t);
    });
    state.miniCommonTags61 = (state.miniCommonTags61 || []).slice(0, 60);
    if (inp) inp.value = '';
    miniDirty61();
    };
    hostWindow.__gachaMiniLib61 = function (open) { miniLib61.open = !!open; miniSig61 = ''; renderMini60(); };
    hostWindow.__gachaMiniLibTab61 = function (t) { miniLib61.tab = t; miniSig61 = ''; renderMini60(); };
    hostWindow.__gachaMiniLibQ61 = function (inp) { miniLib61.q = inp.value || ''; miniSig61 = ''; renderMini60(); };
    hostWindow.__gachaMiniKb61 = function (on) {
    try {
        var el = hostDoc.getElementById('gacha-mini60'); if (!el) return;
        if (on) { if (!el.dataset.kbTop61) el.dataset.kbTop61 = el.style.top; el.style.top = '8px'; el.style.maxHeight = '92dvh'; }
        else if (el.dataset.kbTop61) { el.style.top = el.dataset.kbTop61; delete el.dataset.kbTop61; var p = miniPos61(); el.style.maxHeight = p.h ? p.h + 'px' : ''; }
    } catch (e) {}
    };
    hostWindow.__gachaMiniSave61 = function () {
    if (miniSaving61 || !miniDraft61) return;
    var d = miniDraft61;
    if (!d.big) { miniMsg61 = '先选一个大类再保存'; miniSig61 = ''; renderMini60(); return; }
    miniSaving61 = true; miniSig61 = ''; renderMini60();
    setTimeout(function () {
    try {
        var old = state.summaries[d.id] ? JSON.parse(JSON.stringify(state.summaries[d.id])) : null;
        var cur = state.summaries[d.id] || (state.summaries[d.id] = {});
        cur.tags = [d.big].concat(d.small.filter(function (t) { return BIG_CATS.indexOf(t) < 0; }));
        cur.keywords = d.small.slice(0, 4);
        cur.manual = true; cur.manualAt = Date.now(); cur.localBulk = false;
        if (cur.judge) cur.judge.review = 0;
        state.rarityOverrides = state.rarityOverrides || {};
        state.rarityOverrides[d.id] = d.rarity;
        miniLast61 = { id: d.id, prev: old };
        var cards = readCards(); var c = null;
        for (var i = 0; i < cards.length; i++) if (cards[i].id === d.id) { c = cards[i]; break; }
        miniDraft61 = null; state.miniDraft61 = null;
        save();
        /* 读回校验：存不进去明确留在小窗重试，改动不丢 */
        var back = null;
        try { back = JSON.parse(hostWindow.localStorage.getItem(KEY) || 'null'); } catch (e) {}
        var bt = back && back.summaries && back.summaries[d.id] && back.summaries[d.id].tags;
        if (!bt || bt.indexOf(d.big) < 0) throw new Error('存档没写进去');
        miniMsg61 = '✓ 已保存 ' + (c ? c.name : '') + ' → ' + d.big + (d.small.length ? ' · ' + d.small.join(' · ') : '');
        try { syncReviewTags58(d.id); } catch (e) {}
    } catch (e) {
        miniDraft61 = d; d.dirty = true; state.miniDraft61 = d;
        miniMsg61 = '保存失败：' + String(e && e.message || e) + '，改动还在，点保存重试';
    }
    miniSaving61 = false; miniSig61 = ''; renderMini60();
    }, 30);
    };
    hostWindow.__gachaMiniTag61 = function (id, tag) { hostWindow.__gachaMiniBig61(id, tag); };
    hostWindow.__gachaMiniSkip61 = function (id) { miniPersist61(); miniSkip61[id] = 1; miniMsg61 = '已跳过，草稿留着，之后还会再出现'; miniSig61 = ''; renderMini60(); };
    hostWindow.__gachaMiniUndo61 = function () {
    if (!miniLast61) return;
    if (miniLast61.prev) state.summaries[miniLast61.id] = miniLast61.prev; else delete state.summaries[miniLast61.id];
    miniDraft61 = null; state.miniDraft61 = null;
    miniLast61 = null; miniMsg61 = '已撤销上一张'; save(); miniSig61 = ''; renderMini60();
    };
    hostWindow.__gachaMiniAiSuggest61 = function (btn) {
    var info = miniCards61(); var card = info.pend[0];
    if (!card || miniAi61.busy) return;
    miniAi61 = { busy: true, suggest: null, err: '' }; miniSig61 = ''; renderMini60();
    var sys = '给一张角色卡分类。只输出JSON：{"big":"BG/BL/GL/多人群像/系统工具卡之一","small":["小标签1","小标签2"]}。小标签只能从框架选：' + (state.tagFramework || DEFAULT_FRAMEWORK) + '。规则：男主+女性玩家=BG；明确双女主/百合才GL；明确双男主/攻受才BL；多个可攻略=多人群像；无恋爱主角的系统工具=系统工具卡。';
    var user = '卡名：' + card.name + '\n人设：' + miniSnippet61(card) + '\n已有标签：' + ((state.summaries[card.id] && state.summaries[card.id].tags) || []).join('、');
    askApi(sys, user, function (text, err) {
        miniAi61.busy = false;
        if (!text) { miniAi61.err = String(err || '没回复'); }
        else {
            try {
                var m = String(text).match(/\{[\s\S]*\}/);
                var o = JSON.parse(m ? m[0] : text);
                var big = BIG_CATS.indexOf(o.big) >= 0 ? o.big : '';
                var small = (Array.isArray(o.small) ? o.small : []).map(String).filter(function (t) { return BIG_CATS.indexOf(t) < 0; }).slice(0, 6);
                miniAi61.suggest = { id: card.id, big: big, small: small };
                if (!big && !small.length) miniAi61.err = '回复里没认出标签';
            } catch (e) { miniAi61.err = '回复格式不对'; }
        }
        miniSig61 = ''; renderMini60();
    }, { label: '小窗AI建议', maxTokens: 500, temperature: 0.2 });
    };
    hostWindow.__gachaMiniAiAdopt61 = function (saveNow) {
    var sg = miniAi61.suggest; if (!sg || !miniDraft61) return;
    if (sg.big) miniDraft61.big = sg.big;
    sg.small.forEach(function (t) { if (miniDraft61.small.indexOf(t) < 0) miniDraft61.small.push(t); });
    miniDraft61.dirty = true; miniAi61.suggest = null;
    if (saveNow) hostWindow.__gachaMiniSave61();
    else { miniMode61 = 'edit'; miniMsg61 = '已填进小窗，改完点「保存并下一张」才算数'; miniPersist61(); miniSig61 = ''; renderMini60(); }
    };
    function renderMini60b() {
    try {
    ensureV61Style(); ensureV61bStyle(); applyMini59();
    var on = state.miniEnabled !== false && !!state.miniWindow;
    var ov = hostDoc.getElementById('gacha-overlay');
    if (ov) { ov.classList.toggle('gacha-mini60-on', on); ov.classList.remove('gacha-mini59'); ov.setAttribute('data-mini60', on ? 'mini' : 'big'); ov.setAttribute('data-mini59', on ? 'mini' : 'big'); }
    var el = hostDoc.getElementById('gacha-mini60');
    if (!on) { miniPersist61(); if (el) el.remove(); miniSig61 = ''; return; }
    if (miniDragging61 && el) return;
    var info = miniCards61();
    var modal = hostDoc.getElementById('gacha-modal');
    var theme = modal ? (modal.getAttribute('data-gacha-theme') || '') : '';
    var sig = theme + '|' + miniMode61 + '|' + JSON.stringify(miniDraft61 || {}) + '|' + JSON.stringify(miniLib61) + '|' + miniSaving61 + '|' + JSON.stringify(miniAi61) + '|' +
        (hostWindow.__gachaClassifying ? 'cls' + (hostWindow.__gachaClassifyDone || 0) + '/' + (hostWindow.__gachaClassifyTotal || 0) + '|' + (apiLog54[0] ? apiLog54[0].t0 + apiLog54[0].status : '') : 'man' + (info.pend[0] ? info.pend[0].id : '-') + '|' + info.done + '/' + info.total + '|' + miniMsg61 + '|' + (miniLast61 ? miniLast61.id : ''));
    if (el && sig === miniSig61) {
        var secs = el.querySelectorAll('[data-api-sec]');
        apiLog54.slice(0, 3).forEach(function (e, i) { if (secs[i]) secs[i].textContent = apiLogSec56(e); });
        return;
    }
    miniSig61 = sig;
    var bodyEl = el ? el.querySelector('[data-mini-body61]') : null;
    var scrollTop = bodyEl ? bodyEl.scrollTop : 0;
    var active = hostDoc.activeElement;
    var activeId = active && el && el.contains(active) ? active.id : '';
    var activeVal = activeId ? active.value : '';
    var selStart = null;
    try { if (activeId && active.selectionStart != null) selStart = active.selectionStart; } catch (e) {}
    if (!el) {
        el = hostDoc.createElement('div'); el.id = 'gacha-mini60'; el.setAttribute('data-no-capture', '1');
        el.innerHTML = '<div class="gacha-mini60-head" data-mini-drag61="1"><span style="font-weight:900;flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">⧉ 分类小窗</span>' +
        '<button class="m61-btn" style="flex:none;padding:5px 13px;" onclick="window.__gachaToggleMini()">展开</button>' +
        '<button aria-label="关闭小窗" class="m61-btn" style="flex:none;width:30px;height:30px;border-radius:50%;padding:0;" onclick="window.__gachaMiniClose60()">×</button></div>' +
        '<div class="gacha-mini60-body" data-mini-body61="1"></div>' +
        '<div class="gacha-mini60-resize" data-mini-resize61="1" title="拖这里调大小"></div>';
        hostDoc.body.appendChild(el);
        bindMiniDrag61(el);
        var p0 = miniPos61();
        el.style.left = p0.x + 'px'; el.style.top = p0.y + 'px'; el.style.width = p0.w + 'px';
        if (p0.h) el.style.maxHeight = p0.h + 'px';
        el.dataset.pos61 = JSON.stringify(state.miniPos60 || {});
    } else {
        var posKey = JSON.stringify(state.miniPos60 || {});
        if (el.dataset.pos61 !== posKey && !el.dataset.kbTop61) {
            var p = miniPos61();
            el.style.left = p.x + 'px'; el.style.top = p.y + 'px'; el.style.width = p.w + 'px';
            if (p.h) el.style.maxHeight = p.h + 'px';
            el.dataset.pos61 = posKey;
        }
    }
    miniTheme61(el);
    bodyEl = el.querySelector('[data-mini-body61]');
    if (bodyEl) { bodyEl.innerHTML = miniBody61b(); bodyEl.scrollTop = scrollTop; }
    if (activeId) {
        var inp = hostDoc.getElementById(activeId);
        if (inp) { inp.value = activeVal; try { inp.focus(); if (selStart != null && inp.setSelectionRange) inp.setSelectionRange(selStart, selStart); } catch (e) {} }
    }
    /* 小窗重绘后把副API日志贴回小窗按钮正下方 */
    try { if ((apiLog54.length || apiLogForce57) && !apiLogHidden54) renderApiLog54(); } catch (e) {}
    } catch (e) {}
    }
    miniBody61 = miniBody61b;
    renderMini60 = renderMini60b;
    if (hostWindow.__gachaV61Internals) {
        hostWindow.__gachaV61Internals.renderMini60 = renderMini60b;
        hostWindow.__gachaV61Internals.miniBody61 = miniBody61b;
        hostWindow.__gachaV61Internals.getMiniDraft61 = function () { return miniDraft61; };
        hostWindow.__gachaV61Internals.getMiniMode61 = function () { return miniMode61; };
    }
    if (hostWindow.__gachaV60Internals) hostWindow.__gachaV60Internals.renderMini60 = renderMini60b;

'''
anchor = "\n console.log('[角色卡抽卡] v' + VERSION"
assert anchor in src
src = src.replace(anchor, BLOCK + anchor, 1)
write('gacha-v3.js', src); write('gacha-main.js', src); write('index.js', src)

vj = json.loads(read('versions.json'))
vj['beta'] = '8.3.61'; vj['stable'] = '8.3.41'
for h in vj['history']:
    if h.get('version') == '8.3.61':
        h['feature'] = FEATURE61; h['notes'] = '加强版：' + CL61.split('：',1)[1]
write('versions.json', json.dumps(vj, ensure_ascii=False, indent=2) + '\n')
os.makedirs(os.path.join(ROOT, 'backups/v8.3.61'), exist_ok=True)
for f in ['gacha-main.js', 'index.js', 'manifest.json', 'README.md', 'versions.json']:
    shutil.copy(os.path.join(ROOT, f), os.path.join(ROOT, 'backups/v8.3.61', f))
# 脚本 JSON 换新源码
sj = json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.61.json'))
def swap(o):
    if isinstance(o, dict): return {k: swap(v) for k, v in o.items()}
    if isinstance(o, list): return [swap(v) for v in o]
    if isinstance(o, str) and "var VERSION='8.3.61'" in o: return src
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.61.json', json.dumps(swap(sj), ensure_ascii=False, indent=2))

# ---- mock：修过期断言 + v61b 可编辑小窗断言 ----
mk = read('test-env/mock-test.js')
mk = mk.replace("ord53.rest[0].version === '8.3.59' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.61')",
                "ord53.rest[0].version === '8.3.60' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.61')", 1)
tests = r'''
 // ---- v8.3.61b 小窗可编辑 ----
host.__gachaTab('settings'); await sleep(40);
if (!V61.state.miniWindow) host.__gachaToggleMini();
await sleep(60);
let miniB = host.document.getElementById('gacha-mini60');
assert(!!miniB && miniB.textContent.includes('快速分') && miniB.textContent.includes('编辑分') && miniB.textContent.includes('保存并下一张') && miniB.textContent.includes('标签库') && miniB.textContent.includes('SSR'), 'v61b小窗可编辑界面齐');
assert(miniB.getAttribute('data-mini-theme61') !== null && src61.includes('miniTheme61') && src61.includes('var(--g-panel-card'), 'v61b小窗主题配套');
const pendB = V61.miniCards61().pend;
if (pendB.length) {
  const cidB = pendB[0].id;
  host.__gachaMiniMode61('edit'); await sleep(30);
  host.__gachaMiniBig61(cidB, 'GL'); await sleep(30);
  assert(V61.getMiniDraft61() && V61.getMiniDraft61().big === 'GL' && V61.getMiniDraft61().dirty === true, 'v61b编辑分选大类不跳走草稿留');
  assert(!(V61.state.summaries[cidB] && (V61.state.summaries[cidB].tags || []).includes('GL') && V61.state.summaries[cidB].manual), 'v61b编辑分没点保存不落盘');
  host.__gachaMiniLib61(true); await sleep(30);
  miniB = host.document.getElementById('gacha-mini60');
  assert(miniB.textContent.includes('题材') && miniB.textContent.includes('我常用') && miniB.textContent.includes('清空小标签'), 'v61b标签库小窗内展开');
  host.__gachaMiniToggleTag61('校园'); await sleep(30);
  const inpB = host.document.getElementById('gacha-mini-custom61');
  if (inpB) inpB.value = '自创标签61';
  host.__gachaMiniAddTag61(); await sleep(30);
  assert(V61.getMiniDraft61().small.includes('校园') && V61.getMiniDraft61().small.includes('自创标签61'), 'v61b标签库多选+自己打标签');
  host.__gachaMiniDelTag61('校园'); await sleep(30);
  assert(!V61.getMiniDraft61().small.includes('校园'), 'v61b小标签点x删');
  host.__gachaMiniRarity61('SSR'); await sleep(30);
  host.__gachaMiniSave61(); await sleep(120);
  const sumB = V61.state.summaries[cidB];
  assert(sumB && sumB.tags[0] === 'GL' && sumB.tags.includes('自创标签61') && sumB.manual === true && V61.state.rarityOverrides[cidB] === 'SSR', 'v61b保存并下一张落盘人工复核');
  const backB = JSON.parse(host.localStorage.getItem(Object.keys(host.localStorage).find(k => /gacha/.test(k)) || 'char_gacha_v3') || '{}');
  assert(backB.summaries && backB.summaries[cidB] && backB.summaries[cidB].tags.includes('GL'), 'v61b保存读回校验存档真有');
  host.__gachaMiniUndo61(); await sleep(40);
}
host.__gachaMiniClose60(); await sleep(40);
assert(src61.includes('__gachaMiniSave61') && src61.includes('保存并下一张') && src61.includes('草稿已自动留'), 'v61b源码在');
'''
anchor2 = " // ---- v8.3.28 回退修复"
assert anchor2 in mk and 'v61b小窗可编辑界面齐' not in mk
mk = mk.replace(anchor2, tests + anchor2, 1)
write('test-env/mock-test.js', mk)
print('v61b done')
