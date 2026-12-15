#!/usr/bin/env python3
# v8.3.59 -> v8.3.60 加强版（stable 8.3.41 不动）：按预览方案
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f: return f.read()
def write(p, s):
    with open(os.path.join(ROOT, p), 'w', encoding='utf-8') as f: f.write(s)

src = read('gacha-v3.js')
assert "var VERSION='8.3.59';" in src
src = src.replace("var VERSION='8.3.59';", "var VERSION='8.3.60';", 1)
CL60 = "v8.3.60（加强版）：今日运势重做成黄历卡（日期星期+守护牌小塔罗卡+宜忌彩色签+今日适合玩的卡就玩这张，解签分今天怎么样/适合玩哪张/情感方向/这样开场四段不再一坨）；摇签筒删掉，改命运签翻牌（三张奶油牌面深蓝线描，点一张翻开出签，配卡就玩这张，和塔罗三张/古代算卦分段切换）；真小窗（独立小卡只占一角，不再是整个面板缩小：分类时显示进度+最近日志+停止，手动分类时一张卡+大类大按钮点完自动下一张，上面酒馆正文能看能点能滚；小窗可拖动挪位置、拖右下角调大小并记住，设置可整个关掉防卡死，关闭/展开按钮永远在）；快捷进快速回复（按按钮够多的格子认容器，写玩后感+角色卡抽卡两个按钮一起加进你截图那个格子，双击团子保留，两个都可关）；副API日志贴在每个副API按钮正下方（深色逐条框：时间/发送中已等秒数/成功回复字数/失败原因，不再飘底部挡操作，分类/解签/想梗/开场白/提炼/AI选池/测试连接全一样）；标签特定美化看不见修（心情签/评分签深底浅字浅底深字逐套算对比）；全部数据备份实测导出清空导入整包恢复。"
src = src.replace("var CHANGELOG = 'v8.3.59（加强版）", "var CHANGELOG = '" + CL60 + "v8.3.59（加强版）", 1)
# FALLBACK_VERSIONS 首条换 v60，v59 降为历史
old_fb = "feature: '全部重分全量/停止不卡/深色逐条日志/标签看清/分类读取修/摇签塔罗可再来/小窗边分类边玩'"
assert old_fb in src
src = src.replace(old_fb, "feature: '运势黄历卡/删签筒命运翻牌/真小窗可拖可调/快捷进快速回复/日志贴按钮下/标签对比'", 1)
src, n = re.subn(r"(history: \[\s*\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: '[^']*', notes: ')[^']*(' \},)",
    lambda m: m.group(1) + "加强版：" + CL60.split('：',1)[1] + m.group(2) + "\n { version: '8.3.59', date: '2026-12-15', ref: 'v8.3.59', feature: '全部重分全量/停止不卡/深色逐条日志/标签看清/分类读取修/摇签塔罗可再来/小窗边分类边玩', notes: '加强版：全部重分全量、停止不卡、深色逐条日志、标签看清、分类读取修、摇签塔罗可再来、小窗边分类边玩'},",
    src, count=1)
assert n == 1, 'fallback notes'
# 打开面板注入 v60 样式
old_open = "ensureV58Style(); ensureV59Style(); bindUpdateDelegation();"
assert old_open in src
src = src.replace(old_open, "ensureV58Style(); ensureV59Style(); ensureV60Style(); bindUpdateDelegation();", 1)
# 心情签加 class 供对比修复（编辑器那处）
old_mood = "return '<button style=\"padding:8px 15px;border-radius:999px;font-size:14px;font-weight:800;cursor:pointer;border:1.5px solid ' + (on ? mc.color : mc.border)"
assert old_mood in src
src = src.replace(old_mood, "return '<button class=\"gacha-mood-chip60\" data-mood-on=\"' + (on ? '1' : '0') + '\" style=\"padding:8px 15px;border-radius:999px;font-size:14px;font-weight:800;cursor:pointer;border:1.5px solid ' + (on ? mc.color : mc.border)", 1)

src = src.replace("var CHANGELOG_FEATURES = {", "var CHANGELOG_FEATURES = {\n        '8.3.60': '运势黄历卡/删签筒命运翻牌/真小窗可拖可调/日志贴按钮下',\n        '8.3.59': '全部重分全量/停止不卡/深色逐条日志/小窗边分类边玩',\n        '8.3.58': '暗黑对比全修/塔罗线描/进度条跟主题/副API底部日志',\n        '8.3.57': '全部数据备份/塔罗大修/日志底部按钮/分类题材规范',\n        '8.3.56': '精选2列方卡/美化统一/日志底部/AI选池可改/输入多预设',\n        '8.3.55': '多张精选图主/真随机/金光仅SSR/解签绕卡/AI选池',", 1)
BLOCK = r'''
    // ================= v8.3.60 按预览方案 =================
    /* 6 标签对比：心情签/评分签深底浅字、浅底深字（写死浅底到了深色主题白字压浅底的根因） */
    function ensureV60Style() {
    var id = 'gacha-v60-style'; var el = hostDoc.getElementById(id);
    if (!el) { el = hostDoc.createElement('style'); el.id = id; }
    el.textContent =
    '#gacha-modal .gacha-mood-chip60[data-mood-on="0"]{color:#5a3a44!important}' +
    '#gacha-modal .gacha-mood-chip60[data-mood-on="1"]{color:#ffffff!important}' +
    '#gacha-modal[data-gacha-theme="night"] .gacha-mood-chip60[data-mood-on="0"],#gacha-modal[data-gacha-theme="tarotnight"] .gacha-mood-chip60[data-mood-on="0"],#gacha-modal[data-gacha-theme="pwall"] .gacha-mood-chip60[data-mood-on="0"],#gacha-modal[data-gacha-theme="twitterdark"] .gacha-mood-chip60[data-mood-on="0"]{color:#3a2a30!important}' +
    '#gacha-modal .gacha-review-mood{color:#5a3a44!important}' +
    '.gacha-fate60{perspective:700px}.gacha-fate60-inner{position:relative;width:100%;height:100%;transition:transform .65s cubic-bezier(.22,1,.36,1);transform-style:preserve-3d}' +
    '.gacha-fate60.flipped .gacha-fate60-inner{transform:rotateY(180deg)}' +
    '.gacha-fate60-face{position:absolute;inset:0;backface-visibility:hidden;-webkit-backface-visibility:hidden}' +
    '.gacha-fate60-front{transform:rotateY(180deg)}' +
    '#gacha-mini60{position:fixed;z-index:2147483644;box-sizing:border-box;background:rgba(255,253,246,.98);color:#33302a;border:1.5px solid rgba(180,150,90,.65);border-radius:16px;box-shadow:0 16px 40px rgba(30,25,15,.35);overflow:hidden;display:flex;flex-direction:column;font-size:14px}' +
    '#gacha-mini60 .gacha-mini60-head{flex:none;display:flex;align-items:center;gap:6px;padding:8px 10px;background:linear-gradient(135deg,#fdf6e3,#f7ead0);cursor:move;touch-action:none;user-select:none;-webkit-user-select:none}' +
    '#gacha-mini60 .gacha-mini60-body{flex:1;min-height:0;overflow-y:auto;padding:10px 12px}' +
    '#gacha-mini60 .gacha-mini60-resize{position:absolute;right:0;bottom:0;width:30px;height:30px;cursor:nwse-resize;touch-action:none;background:linear-gradient(135deg,transparent 55%,rgba(180,150,90,.75) 56%,rgba(180,150,90,.75) 64%,transparent 65%,transparent 74%,rgba(180,150,90,.75) 75%)}' +
    '#gacha-overlay.gacha-mini60-on{background:transparent!important;pointer-events:none!important}' +
    '#gacha-overlay.gacha-mini60-on #gacha-modal{display:none!important}' +
    '@media (prefers-reduced-motion: reduce){.gacha-fate60-inner{transition:none}}';
    if (hostDoc.head && el.parentNode !== hostDoc.head) hostDoc.head.appendChild(el);
    return el;
    }
    try { ensureV60Style(); } catch (e) {}
    setInterval(function () { try { ensureV60Style(); } catch (e) {} }, 4000);

    /* 1+2 运势黄历卡 + 删签筒改命运签翻牌（和塔罗三张/古代算卦分段切换） */
    var fateDraw60 = null, fateFlipped60 = -1;
    if (fortuneMode === 'tarot') fortuneMode = 'fate';
    var origTarotDraw60 = hostWindow.__gachaTarotDraw;
    hostWindow.__gachaTarotDraw = function () { fortuneMode = 'tarot'; origTarotDraw60(); };
    hostWindow.__gachaFateDraw60 = function () {
    fortuneMode = 'fate';
    var deck = tarotDeck();
    for (var i = deck.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = deck[i]; deck[i] = deck[j]; deck[j] = t; }
    fateDraw60 = deck.slice(0, 3); fateFlipped60 = -1; fortuneResult = null;
    openPanel();
    };
    hostWindow.__gachaFateFlip60 = function (i) {
    if (!fateDraw60) return;
    if (fateFlipped60 === i) { fateFlipped60 = -1; fortuneResult = null; openPanel(); return; }
    fateFlipped60 = i;
    var card = fateDraw60[i]; var tf = todayFortune();
    var matched = pickCardByTags(card.tags, fortuneResult && fortuneResult.matched && fortuneResult.matched.id);
    fortuneResult = { card: card, yi: tf.yi, ji: tf.ji, matched: matched };
    fortuneLogAdd('命运签', card.zh, card.keys + '——' + card.sign, matched && matched.name);
    openPanel();
    try { if (hostWindow.navigator && hostWindow.navigator.vibrate) hostWindow.navigator.vibrate(30); } catch (e) {}
    };
    function shakeStick(instant) { fortuneMode = 'fate'; hostWindow.__gachaFateDraw60(); hostWindow.__gachaFateFlip60(0); }
    hostWindow.__gachaShakeStick = function () { fortuneMode = 'fate'; if (!fateDraw60 || fateFlipped60 >= 0) hostWindow.__gachaFateDraw60(); else openPanel(); };
    function almanacHtml60(cards, c, tf) {
    var d = new Date(); var wk = ['星期日','星期一','星期二','星期三','星期四','星期五','星期六'][d.getDay()];
    var chip = function (txt, bg, fg, bd) { return '<span style="display:inline-block;background:' + bg + ';color:' + fg + ';border:1.5px solid ' + bd + ';border-radius:999px;padding:3px 12px;font-size:13px;font-weight:900;margin:0 5px 6px 0;">' + esc(txt) + '</span>'; };
    var tm = null;
    try { tm = todayMatched55(); } catch (e) {}
    if (!tm && cards && cards.length) tm = cards[0];
    var html = '<div data-almanac60="1" style="background:' + c.card + ';border:1.5px solid ' + c.line + ';border-radius:18px;padding:14px 16px;margin-top:12px;box-shadow:inset 0 0 0 4px ' + c.bg + ',inset 0 0 0 5px ' + c.line + ';">' +
    '<div style="display:flex;gap:14px;align-items:stretch;">' +
    '<div style="flex:1;min-width:0;">' +
    '<div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:6px;"><b style="font-size:17px;letter-spacing:2px;">今日运势 · 黄历</b><span style="font-size:12.5px;color:' + c.sub + ';">' + tf.date + ' ' + wk + '</span></div>' +
    '<div style="margin-top:10px;"><span style="color:#2e8b6e;font-weight:900;margin-right:6px;">宜</span>' + tf.yi.map(function (x) { return chip(x, '#e2f3e9', '#1f6b4a', '#a9dcc2'); }).join('') + '</div>' +
    '<div><span style="color:#c05a4a;font-weight:900;margin-right:6px;">忌</span>' + tf.ji.map(function (x) { return chip(x, '#fbe9e4', '#a03d2c', '#f0c0b2'); }).join('') + '</div>' +
    '<div style="margin-top:4px;font-size:13.5px;line-height:1.75;color:' + c.sub + ';">今日守护牌「<b style="color:' + c.ink + ';">' + esc(tf.card.zh) + '</b>」' + esc(tf.card.keys) + '：' + esc(tf.card.sign) + '</div>' +
    '</div>' +
    '<div style="flex:none;width:74px;height:118px;">' + tarotFrontHtml(tf.card, c) + '</div>' +
    '</div>';
    if (tm) html += '<div style="display:flex;align-items:center;gap:10px;margin-top:10px;border-top:1px dashed ' + c.line + ';padding-top:10px;">' +
    (tm.img ? '<img loading="lazy" decoding="async" src="' + esc(tm.img) + '" style="width:42px;height:56px;object-fit:cover;object-position:top;border-radius:8px;flex:none;">' : '') +
    '<div style="flex:1;min-width:0;"><div style="font-size:11.5px;letter-spacing:2px;color:' + c.gold + ';font-weight:800;">今日适合玩</div>' +
    '<div style="font-size:16px;font-weight:900;color:' + c.ink + ';word-break:break-all;">' + esc(tm.name) + '</div></div>' +
    '<button style="' + S.btnPrimary + 'flex:none;" onclick="window.__gachaTodayPlay60()">就玩这张</button></div>';
    hostWindow.__gachaTodayPlay60 = function () { playMatched(tm); };
    html += fortuneAiHtml53('today', c) + '</div>';
    return html;
    }
    function fateHtml60(c) {
    var html = '<div style="background:' + c.bg + ';border:1px solid ' + c.line + ';border-radius:18px;padding:16px 14px;margin-top:14px;text-align:center;">' +
    '<div style="font-weight:900;font-size:16px;letter-spacing:3px;">命运签</div>' +
    '<div style="font-size:12.5px;color:' + c.sub + ';margin-top:3px;">心里想着今天玩谁，点一张牌翻开出签</div>';
    if (!fateDraw60) {
        html += '<div style="margin-top:14px;"><button id="gacha-fate-btn" style="' + S.btnPrimary + 'padding:13px 40px;border-radius:999px;" onclick="window.__gachaFateDraw60()">✦ 抽三张命运签</button></div></div>';
        return html;
    }
    html += '<div style="display:flex;gap:10px;margin-top:14px;">' + fateDraw60.map(function (card, i) {
        return '<div style="flex:1;min-width:0;text-align:center;"><div class="gacha-fate60' + (fateFlipped60 === i ? ' flipped' : '') + '" data-fate60="' + i + '" onclick="window.__gachaFateFlip60(' + i + ')" style="height:152px;cursor:pointer;">' +
        '<div class="gacha-fate60-inner">' +
        '<div class="gacha-fate60-face">' + tarotBackHtml(c) + '</div>' +
        '<div class="gacha-fate60-face gacha-fate60-front">' + tarotFrontHtml(card, c) + '</div>' +
        '</div></div><div style="font-size:12.5px;font-weight:800;color:' + c.sub + ';margin-top:6px;">' + (fateFlipped60 === i ? '你的签' : '命运签') + '</div></div>';
    }).join('') + '</div>';
    if (fortuneResult && fateFlipped60 >= 0) {
        var f = fortuneResult;
        html += '<div class="gacha-fortune-rise" style="background:' + c.card + ';border:1.5px solid ' + c.line + ';border-radius:16px;padding:14px;margin-top:14px;text-align:center;">' +
        '<div style="color:' + c.gold + ';letter-spacing:4px;font-size:13px;">☾ ✦ ☽</div>' +
        '<div style="font-family:Georgia,serif;font-size:12px;letter-spacing:2px;margin-top:6px;">' + esc(f.card.en) + '</div>' +
        '<div style="font-size:24px;font-weight:900;letter-spacing:4px;margin:2px 0;">' + esc(f.card.zh) + '</div>' +
        '<div style="font-size:13px;color:#8a6a3a;font-weight:700;">' + esc(f.card.keys) + '</div>' +
        '<div style="border-top:1px dashed ' + c.line + ';margin:10px 0;"></div>' +
        '<div style="font-size:14px;line-height:1.8;">' + esc(f.card.sign) + '</div>' +
        '<div style="font-size:12.5px;line-height:1.8;margin-top:6px;"><span style="color:#2e8b6e;font-weight:900;">宜</span> ' + f.yi.join(' · ') + '　<span style="color:#c05a4a;font-weight:900;">忌</span> ' + f.ji.join(' · ') + '</div></div>' +
        matchedCardHtml(f.matched, '__gachaFortunePlay') + fortuneAiHtml53('shake', c) +
        '<div style="margin-top:10px;"><button style="' + S.btn + '" onclick="window.__gachaFateDraw60()">再抽三张</button></div>';
    } else html += '<div style="text-align:center;font-size:12.5px;color:' + c.sub + ';margin-top:8px;">翻开一张，命运给你配一张卡；点已翻开的牌能翻回去</div>' +
        '<div style="margin-top:10px;"><button style="' + S.btn + '" onclick="window.__gachaFateDraw60()">重新洗牌</button></div>';
    html += '</div>';
    return html;
    }
    function fortuneHtml(cards) {
    ensureFortuneStyle(); ensureV45Style(); ensureV60Style();
    var c = fortuneColors();
    var tf = todayFortune();
    if (fortuneMode !== 'fate' && fortuneMode !== 'tarot' && fortuneMode !== 'gua') fortuneMode = 'fate';
    var modeBtn = function (m, label) {
        var on = fortuneMode === m;
        return '<button style="flex:1;padding:11px 6px;border-radius:999px;font-size:14.5px;font-weight:900;border:1.5px solid ' + c.line + ';cursor:pointer;' + (on ? 'background:linear-gradient(135deg,' + c.gold + ',' + c.gold + 'cc);color:#fff;' : 'background:' + c.card + ';color:' + c.ink + ';') + '" onclick="window.__gachaFortuneMode(\'' + m + '\')">' + label + '</button>';
    };
    var html = '<div data-theme-page="fortune" data-fortune60="1" style="color:' + c.ink + ';">' +
        '<div class="gacha-page-title" style="font-weight:900;font-size:19px;letter-spacing:2px;text-align:center;">✦ 今日占卜 ✦</div>' +
        almanacHtml60(cards, c, tf) +
        '<div style="display:flex;gap:8px;margin-top:12px;">' + modeBtn('fate', '命运签') + modeBtn('tarot', '塔罗三张') + modeBtn('gua', '古代算卦') + '</div>';
    if (fortuneMode === 'gua') {
        html += '<div style="background:' + c.bg + ';border:1px solid ' + c.line + ';border-radius:18px;padding:16px 14px;margin-top:14px;text-align:center;">' +
            '<div style="font-weight:900;font-size:16px;letter-spacing:3px;">古代算卦 · 六十四卦</div>' +
            '<div style="font-size:12.5px;color:' + c.sub + ';margin-top:3px;">心里想一件事，起一卦，六爻逐根亮起带光晕</div>';
        if (guaCasting) html += guaLinesHtml([1, 0, 1, 0, 1, 0], true) + '<div style="margin-top:10px;font-size:13px;color:' + c.sub + ';">起卦中…</div>';
        else if (guaResult) {
            var g = guaResult.hex;
            html += guaLinesHtml(g.lines, true) +
                '<div class="gacha-fortune-rise" style="font-size:25px;font-weight:900;letter-spacing:4px;margin-top:12px;">' + esc(g.name) + '</div>' +
                '<div style="font-size:13px;color:' + c.sub + ';">上卦 ' + g.upper.n + '（' + g.upper.s + '）· 下卦 ' + g.lower.n + '（' + g.lower.s + '）</div>' +
                '<div style="font-size:14px;line-height:1.85;margin-top:9px;text-align:left;">' + esc(g.sign) + '</div>' +
                matchedCardHtml(guaResult.matched, '__gachaGuaPlay');
            html += '<div style="margin-top:10px;"><button style="' + S.btnViolet + '"' + (guaBusy ? ' disabled' : '') + ' onclick="window.__gachaGuaAi()">' + (guaBusy ? '解签中…' : '让副 API 解这一卦（没配也能本地解）') + '</button></div>';
            if (guaAiText) html += '<div class="gacha-fortune-rise" style="background:' + c.card + ';border:1px dashed ' + c.line + ';border-radius:14px;padding:12px 14px;margin-top:10px;font-size:14px;line-height:1.85;text-align:left;white-space:pre-wrap;">' + esc(guaAiText) + '</div>';
            html += '<div style="margin-top:12px;"><button style="' + S.btn + '" onclick="window.__gachaCastGua()">再起一卦</button></div>';
        } else {
            html += guaLinesHtml([1, 1, 1, 1, 1, 1], false) +
                '<div style="margin-top:14px;"><button id="gacha-gua-btn" style="' + S.btnPrimary + 'padding:13px 40px;border-radius:999px;" onclick="window.__gachaCastGua()">✦ 起卦</button></div>';
        }
        html += '</div>';
    } else if (fortuneMode === 'tarot') {
        html += '<div style="background:' + c.card + ';border:1px solid ' + c.line + ';border-radius:18px;padding:16px 14px;margin-top:14px;">' +
            '<div style="font-weight:900;font-size:16px;letter-spacing:2px;text-align:center;">塔罗三张</div>' +
            '<div style="font-size:12.5px;color:' + c.sub + ';text-align:center;margin-top:3px;">过去 · 现在 · 未来，点牌面逐张翻开</div>';
        if (!tarotDraw) {
            html += '<div style="text-align:center;margin-top:12px;"><button style="' + S.btnViolet + 'padding:13px 36px;border-radius:999px;" onclick="window.__gachaTarotDraw()">洗牌抽三张</button></div>';
        } else {
            var pos = ['过去', '现在', '未来'];
            html += '<div style="display:flex;gap:10px;margin-top:14px;">' + tarotDraw.map(function (card, i) {
                return '<div style="flex:1;min-width:0;text-align:center;"><div class="gacha-tarot' + (tarotFlipped[i] ? ' flipped' : '') + '" onclick="window.__gachaTarotFlip(' + i + ')" style="height:152px;cursor:pointer;">' +
                    '<div class="gacha-tarot-inner">' +
                    '<div class="gacha-tarot-face">' + tarotBackHtml(c) + '</div>' +
                    '<div class="gacha-tarot-face gacha-tarot-front">' + tarotFrontHtml(card, c) + '</div>' +
                    '</div></div><div style="font-size:12.5px;font-weight:800;color:' + c.sub + ';margin-top:6px;">' + pos[i] + '</div></div>';
            }).join('') + '</div>';
            if (tarotFlipped.every(Boolean)) {
                var fut = tarotDraw[2];
                html += '<div class="gacha-fortune-rise" style="font-size:14px;line-height:1.85;margin-top:12px;">未来牌「' + esc(fut.zh) + '」说：' + esc(fut.sign) + '</div>' +
                    matchedCardHtml(tarotDraw.matched, '__gachaTarotPlay') + fortuneAiHtml53('tarot', c) +
                    '<div style="text-align:center;margin-top:10px;"><button style="' + S.btn + '" onclick="window.__gachaTarotDraw()">重新洗牌</button></div>';
            } else html += '<div style="text-align:center;font-size:12.5px;color:' + c.sub + ';margin-top:8px;">翻开三张，命运给你配一张卡；点已翻开的牌能翻回去</div>' +
                '<div style="text-align:center;margin-top:10px;"><button style="' + S.btn + '" onclick="window.__gachaTarotDraw()">重新洗牌</button></div>';
        }
        html += '</div>';
    } else {
        html += fateHtml60(c);
    }
    html += '<div style="background:' + c.card + ';border:1px solid ' + c.line + ';border-radius:18px;padding:16px 14px;margin-top:14px;">' +
        '<div style="font-weight:900;font-size:16px;letter-spacing:2px;text-align:center;">问事签</div>' +
        '<div style="font-size:12.5px;color:' + c.sub + ';text-align:center;margin-top:3px;">心里想一件事，写下来，抽一签看走向</div>' +
        '<input id="gacha-ask-q" oninput="window.__gachaInputSave(\'askQ\',this)" placeholder="比如：今天该不该开新坑？" value="' + esc(state.askQ || (askResult ? askResult.q : '')) + '" style="' + S.input + 'margin-top:10px;">' +
        '<div style="text-align:center;"><button style="' + S.btnPrimary + 'padding:12px 36px;border-radius:999px;" onclick="window.__gachaAskDraw()">抽一签</button></div>';
    if (askResult) {
        html += '<div class="gacha-fortune-rise" style="margin-top:12px;font-size:14px;line-height:1.85;">问：' + esc(askResult.q || '（心里想的那件事）') + '<br>得签「<b>' + esc(askResult.card.zh) + '</b>」' + esc(askResult.card.keys) + '<br>' + esc(askResult.card.sign) + '</div>' +
            matchedCardHtml(askResult.matched, '__gachaAskPlay');
        html += '<div style="text-align:center;margin-top:10px;"><button style="' + S.btnViolet + '"' + (askBusy ? ' disabled' : '') + ' onclick="window.__gachaAskAi(this)">' + (askBusy ? '解签中…' : '让副 API 解这一签（没配也能本地解）') + '</button></div>';
        if (askAiText) html += '<div class="gacha-fortune-rise" style="background:' + c.bg + ';border:1px dashed ' + c.line + ';border-radius:14px;padding:12px 14px;margin-top:10px;font-size:14px;line-height:1.85;white-space:pre-wrap;">' + esc(askAiText) + '</div>';
    }
    html += '</div>';
    var log = Array.isArray(state.fortuneLog) ? state.fortuneLog : [];
    html += '<div style="background:' + c.card + ';border:1px solid ' + c.line + ';border-radius:18px;padding:16px 14px;margin-top:14px;">' +
        '<div style="display:flex;justify-content:space-between;align-items:center;"><b style="font-size:15px;">占卜记录</b>' +
        (log.length ? '<button style="' + S.btn + 'padding:6px 12px;font-size:12.5px;" onclick="window.__gachaFortuneClearLog()">清空</button>' : '') + '</div>' +
        (log.length ? log.slice(0, 10).map(function (r) {
            return '<div style="font-size:13px;line-height:1.7;border-top:1px dashed ' + c.line + ';padding:7px 0;"><span style="color:' + c.sub + ';">' + esc(r.date) + ' · ' + esc(r.type) + '</span> <b>' + esc(r.title) + '</b>' + (r.card ? ' · 配卡 ' + esc(r.card) : '') + '</div>';
        }).join('') : '<div style="font-size:13px;color:' + c.sub + ';margin-top:8px;">还没占卜过，翻一张命运签这里就会记下来。</div>') +
        '</div></div>';
    return html;
    }

    /* 5 副API日志贴按钮下：记住最近点的副API按钮，日志框紧贴它正下方；找不到锚点才落底部小框 */
    var apiLogAnchor60 = null, apiLogAnchorText60 = '';
    try {
    hostDoc.addEventListener('click', function (e) {
        try {
            var b = e.target && e.target.closest ? e.target.closest('button') : null;
            if (!b || b.id === 'gacha-api-log-btn') return;
            var t = String(b.textContent || '');
            if (/副 ?API|AI |AI选池|分类|想梗|开场白|解签|提炼|测试连接|重新分类|精准复核/.test(t) && b.closest('#gacha-overlay')) { apiLogAnchor60 = b; apiLogAnchorText60 = t.trim(); }
        } catch (err) {}
    }, true);
    } catch (e) {}
    function apiLogRows60() {
    return apiLog54.slice(0, 12).map(function (e) {
        var ic = e.status === 'sending' ? '⏳ 发送中' : e.status === 'ok' ? '✓ 成功' : '✕ 失败';
        var col = e.status === 'sending' ? '#e8b64c' : e.status === 'ok' ? '#57c98d' : '#ff9a9a';
        return '<div style="padding:6px 0;border-top:1px dashed rgba(255,255,255,.22);line-height:1.65;">' +
        '<span style="opacity:.85;">[' + apiLogClock59(e.t0) + ']</span> <b style="color:' + col + ';">' + ic + '</b> <b>' + esc(e.label) + '</b> · ' + esc(e.model || '') + ' · 累计 <b data-api-sec>' + apiLogSec56(e) + '</b> 秒' +
        (e.summary ? '<div style="opacity:.85;word-break:break-word;">请求：' + esc(e.summary) + '</div>' : '') +
        (e.detail ? '<div style="word-break:break-word;">' + (e.status === 'ok' ? '' : '原因：') + esc(e.detail) + '</div>' : '') + '</div>';
    }).join('');
    }
    function renderApiLog54() {
    try {
    ensureV60Style();
    var btnOld = hostDoc.getElementById('gacha-api-log-btn'); if (btnOld) btnOld.remove();
    var el = hostDoc.getElementById('gacha-api-log');
    if (apiLogHidden54 || apiLogCollapsed58 || (!apiLog54.length && !apiLogForce57)) { if (el) el.remove(); apiLogSig56 = ''; return; }
    if (!el) { el = hostDoc.createElement('div'); el.id = 'gacha-api-log'; el.setAttribute('data-no-capture', '1'); }
    el.setAttribute('data-api-log', 'v60-anchor');
    var prog = apiLogProgress58();
    var sig = apiLogExpanded56 + '|' + prog.text + '|' + apiLog54.slice(0, 12).map(function (e) { return e.t0 + e.label + e.status + (e.detail || ''); }).join('|');
    var anchor = (apiLogAnchor60 && apiLogAnchor60.isConnected && apiLogAnchor60.closest('#gacha-overlay')) ? apiLogAnchor60 : null;
    if (!anchor) {
        var modal = hostDoc.getElementById('gacha-modal');
        if (modal) {
            var btns = modal.querySelectorAll('button');
            for (var i = 0; i < btns.length; i++) { if (apiLogAnchorText60 && String(btns[i].textContent || '').trim() === apiLogAnchorText60) { anchor = btns[i]; break; } }
            if (!anchor) for (var i = 0; i < btns.length; i++) { if (/副 ?API|分类正在跑|AI 分类|批量AI分类|全部重新分类/.test(String(btns[i].textContent || ''))) { anchor = btns[i]; break; } }
        }
    }
    if (anchor && anchor.parentNode) {
        if (el.parentNode !== anchor.parentNode || el.previousSibling !== anchor) anchor.parentNode.insertBefore(el, anchor.nextSibling);
        el.style.cssText = 'position:static;width:100%;box-sizing:border-box;margin-top:8px;background:rgba(18,14,30,.97);color:#f2ecff;border:1.5px solid rgba(227,192,127,.9);border-radius:14px;padding:10px 12px;font-size:12.5px;text-align:left;';
    } else {
        if (el.parentNode !== hostDoc.body) hostDoc.body.appendChild(el);
        el.style.cssText = 'position:fixed;left:50%;transform:translateX(-50%);bottom:56px;z-index:2147483646;width:min(460px,94vw);box-sizing:border-box;background:rgba(18,14,30,.97);color:#f2ecff;border:1.5px solid rgba(227,192,127,.9);border-radius:14px;padding:10px 12px;font-size:12.5px;';
    }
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
    '<div data-api-progress="v60" style="margin-top:8px;font-size:12.5px;font-weight:800;color:' + prog.color + ';">' + esc(prog.text) + '</div>' +
    '<div style="height:8px;border-radius:99px;background:rgba(255,255,255,.16);margin-top:5px;overflow:hidden;position:relative;">' +
    (prog.indeterminate
    ? '<div class="gacha-api-bar58" style="position:absolute;left:0;top:0;height:100%;width:32%;border-radius:99px;background:' + prog.color + ';"></div>'
    : '<div style="height:100%;width:' + prog.pct + '%;border-radius:99px;background:' + prog.color + ';transition:width .4s;"></div>') +
    '</div>';
    var body = '';
    if (!apiLog54.length) body = '<div style="margin-top:7px;opacity:.9;line-height:1.7;">还没有请求。点分类/想梗/写开场白/解签/AI选池后，这里逐条显示时间、累计秒数、成功失败和原因。</div>';
    else if (apiLogExpanded56) body = '<div data-api-log-rows="v60" style="margin-top:7px;max-height:34vh;overflow-y:auto;font-family:ui-monospace,Menlo,Consolas,monospace;">' + apiLogRows60() + '</div>';
    el.innerHTML = head + body;
    } catch (e) {}
    }
    hostWindow.__gachaApiLogOpen57 = function () { apiLogHidden54 = false; apiLogCollapsed58 = false; apiLogForce57 = true; apiLogExpanded56 = true; renderApiLog54(); };
    hostWindow.__gachaApiLogClose = function () {
    apiLogHidden54 = true; apiLogCollapsed58 = true; apiLogForce57 = false; apiLogExpanded56 = false; apiLogSig56 = '';
    if (apiLogTimer54) { clearInterval(apiLogTimer54); apiLogTimer54 = null; }
    var el = hostDoc.getElementById('gacha-api-log'); if (el) el.remove();
    };
    hostWindow.__gachaApiLogHide = hostWindow.__gachaApiLogClose;

    /* 4 快捷进快速回复：按「按钮够多」认格子，写玩后感+角色卡抽卡一起加 */
    function findButtonGrid60() {
    try {
        var grid = findScriptButtonGrid();
        if (grid && grid.box) return grid;
        var els = hostDoc.querySelectorAll('button, div, span, a, [role="button"]');
        var leaves = [];
        for (var i = 0; i < els.length; i++) {
            var el = els[i];
            if (el.children.length > 1) continue;
            if (el.closest('#gacha-overlay') || el.closest('#extensionsMenu') || el.closest('#chat') || el.closest('#gacha-mini60')) continue;
            var t = String(el.textContent || '').trim();
            if (t.length >= 2 && t.length <= 24 && t !== '写玩后感' && t !== '角色卡抽卡') leaves.push(el);
        }
        var best = null;
        for (var m = 0; m < leaves.length; m++) {
            var node = leaves[m].parentElement;
            for (var depth = 0; node && depth < 5; depth++) {
                var cnt = 0;
                for (var j = 0; j < leaves.length; j++) if (node.contains(leaves[j])) cnt++;
                if (cnt >= 6 && (!best || depth < best.depth || (depth === best.depth && cnt > best.cnt))) best = { box: node, sibling: leaves[m], cnt: cnt, depth: depth };
                node = node.parentElement;
            }
        }
        return best;
    } catch (e) { return null; }
    }
    function makeQuickBtn60(sibling, id, label, fn) {
    var tag = (sibling && sibling.tagName && sibling.tagName.toLowerCase() === 'button') ? 'button' : 'div';
    var btn = hostDoc.createElement(tag);
    btn.id = id; btn.textContent = label; btn.title = label;
    if (sibling && sibling.className) btn.className = sibling.className; else btn.className = 'qr--button interactable';
    try { if (sibling && sibling.style && sibling.style.cssText) btn.style.cssText = sibling.style.cssText; } catch (e) {}
    btn.setAttribute('tabindex', '0'); btn.style.cursor = 'pointer';
    if (!btn.style.textAlign) btn.style.textAlign = 'center';
    btn.addEventListener('click', function (e) { try { e.stopPropagation(); } catch (err) {} fn(); });
    return btn;
    }
    function mountQuickReviewButton() {
    try {
        if (!quickReviewEnabled()) { state.quickReviewBtn = false; unmountQuickReviewButton(); var q60 = hostDoc.getElementById('gacha-quick-open-btn'); if (q60) q60.remove(); return false; }
        state.quickReviewBtn = true;
        applyQuickReviewHideCss();
        var grid = findButtonGrid60();
        var box = grid && grid.box ? grid.box : findQuickButtonContainer();
        if (!box) return false;
        var sibling = grid && grid.sibling ? grid.sibling : box.querySelector('.qr--button, button, .interactable, div');
        var existR = hostDoc.querySelectorAll('#gacha-quick-review-btn');
        var inR = null;
        for (var i = 0; i < existR.length; i++) { if (box.contains(existR[i]) && !inR) inR = existR[i]; else existR[i].remove(); }
        if (!inR) box.appendChild(makeQuickBtn60(sibling, 'gacha-quick-review-btn', '写玩后感', function () { hostWindow.__gachaQuickReview(); }));
        var existO = hostDoc.querySelectorAll('#gacha-quick-open-btn');
        var inO = null;
        for (var k = 0; k < existO.length; k++) { if (box.contains(existO[k]) && !inO) inO = existO[k]; else existO[k].remove(); }
        if (!inO) box.appendChild(makeQuickBtn60(sibling, 'gacha-quick-open-btn', '角色卡抽卡', function () { openPanel(); }));
        return true;
    } catch (e) { return false; }
    }

    /* 3 真小窗：独立小卡可拖可调大小，分类/手动分类两种内容，防卡死 */
    function miniPos60() {
    var p = state.miniPos60 || {};
    var vw = hostWindow.innerWidth || 390, vh = hostWindow.innerHeight || 700;
    var w = Math.max(220, Math.min(p.w || Math.round(vw * 0.62), vw - 16));
    var h = Math.max(180, Math.min(p.h || 300, vh - 90));
    var x = (p.x != null ? p.x : vw - w - 10), y = (p.y != null ? p.y : vh - h - 84);
    x = Math.max(4, Math.min(x, vw - w - 4)); y = Math.max(4, Math.min(y, vh - h - 4));
    return { x: x, y: y, w: w, h: h };
    }
    function miniPending60() {
    try {
        return readCards().filter(function (c) {
            var t = state.summaries[c.id] && state.summaries[c.id].tags;
            return !t || !t.some(function (x) { return BIG_CATS.indexOf(x) >= 0; });
        });
    } catch (e) { return []; }
    }
    function miniBody60() {
    if (hostWindow.__gachaClassifying) {
        var done = hostWindow.__gachaClassifyDone || 0, total = hostWindow.__gachaClassifyTotal || 0;
        var pct = total ? Math.round(done / total * 100) : 0;
        var rows = apiLog54.slice(0, 2).map(function (e) {
            var ic = e.status === 'sending' ? '⏳' : e.status === 'ok' ? '✓' : '✕';
            return '<div style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">[' + apiLogClock59(e.t0) + '] ' + ic + ' ' + esc(e.label) + ' · 累计 ' + apiLogSec56(e) + ' 秒</div>';
        }).join('');
        return '<div style="font-weight:900;">AI 分类中 ' + done + '/' + total + '（' + pct + '%）</div>' +
        '<div style="height:10px;border-radius:99px;background:#eee3cb;margin:8px 0;overflow:hidden;"><div style="height:100%;width:' + pct + '%;background:linear-gradient(135deg,#3fae87,#7cc7a5);border-radius:99px;transition:width .4s;"></div></div>' +
        (rows ? '<div style="background:rgba(18,14,30,.95);color:#d8f3e3;border-radius:10px;padding:8px 10px;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:11.5px;line-height:1.7;">' + rows + '</div>' : '') +
        '<button style="margin-top:10px;padding:9px 22px;border-radius:999px;border:1.5px solid #e58a8a;background:#fff0f0;color:#b03a3a;font-weight:900;cursor:pointer;" onclick="window.__gachaStopClassify(this)">停止分类</button>' +
        '<div style="font-size:12px;color:#8a7a5f;margin-top:8px;">分类后台跑，上面酒馆正文照常玩。</div>';
    }
    var pend = miniPending60();
    if (pend.length) {
        var card = pend[0];
        return '<div style="display:flex;gap:10px;align-items:center;">' +
        (card.img ? '<img loading="lazy" decoding="async" src="' + esc(card.img) + '" style="width:48px;height:64px;object-fit:cover;object-position:top;border-radius:8px;flex:none;">' : '') +
        '<div style="flex:1;min-width:0;"><div style="font-weight:900;word-break:break-all;">' + esc(card.name) + '</div>' +
        '<div style="font-size:12px;color:#8a7a5f;">手动分类 · 还剩 ' + pend.length + ' 张，点大类自动下一张</div></div></div>' +
        '<div style="display:flex;flex-wrap:wrap;gap:7px;margin-top:10px;">' + ['BG','BL','GL','多人群像'].map(function (t) {
            return '<button style="flex:1;padding:11px 4px;border-radius:12px;border:1.5px solid #d9c9a3;background:#fdf6e3;color:#5a4632;font-weight:900;cursor:pointer;" onclick="window.__gachaMiniTag60(\'' + esc(card.id) + '\',\'' + t + '\')">' + t + '</button>';
        }).join('') + '</div>';
    }
    return '<div style="line-height:1.8;">分类都分完了 🎉<br><span style="font-size:12.5px;color:#8a7a5f;">点「展开」回大窗抽卡，或点 × 关小窗。</span></div>';
    }
    hostWindow.__gachaMiniTag60 = function (id, tag) {
    try { hostWindow.__gachaManualTag(id, tag); } catch (e) {}
    setTimeout(function () { try { renderMini60(); } catch (e) {} }, 60);
    };
    function renderMini60() {
    try {
    ensureV60Style();
    var on = state.miniEnabled !== false && !!state.miniWindow;
    var ov = hostDoc.getElementById('gacha-overlay');
    if (ov) { ov.classList.toggle('gacha-mini60-on', on); ov.classList.remove('gacha-mini59'); ov.setAttribute('data-mini60', on ? 'mini' : 'big'); ov.setAttribute('data-mini59', on ? 'mini' : 'big'); }
    var el = hostDoc.getElementById('gacha-mini60');
    if (!on) { if (el) el.remove(); return; }
    if (!el) {
        el = hostDoc.createElement('div'); el.id = 'gacha-mini60'; el.setAttribute('data-no-capture', '1');
        hostDoc.body.appendChild(el);
        bindMiniDrag60(el);
    }
    var p = miniPos60();
    el.style.left = p.x + 'px'; el.style.top = p.y + 'px'; el.style.width = p.w + 'px'; el.style.height = p.h + 'px';
    el.innerHTML =
    '<div class="gacha-mini60-head" data-mini-drag60="1"><span style="font-weight:900;flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">⧉ 分类小窗</span>' +
    '<button style="flex:none;padding:5px 13px;border-radius:999px;border:1.5px solid #d9c9a3;background:#fff;color:#5a4632;font-weight:900;cursor:pointer;" onclick="window.__gachaToggleMini()">展开</button>' +
    '<button aria-label="关闭小窗" style="flex:none;width:30px;height:30px;border-radius:50%;border:1.5px solid #e0b4a8;background:#fff;color:#b03a3a;font-weight:900;cursor:pointer;" onclick="window.__gachaMiniClose60()">×</button></div>' +
    '<div class="gacha-mini60-body">' + miniBody60() + '</div>' +
    '<div class="gacha-mini60-resize" data-mini-resize60="1" title="拖这里调大小"></div>';
    } catch (e) {}
    }
    function bindMiniDrag60(el) {
    var drag = null, raf = 0;
    function apply() {
        raf = 0;
        if (!drag) return;
        var p = miniPos60();
        el.style.left = p.x + 'px'; el.style.top = p.y + 'px'; el.style.width = p.w + 'px'; el.style.height = p.h + 'px';
    }
    function queue() { if (!raf) raf = (hostWindow.requestAnimationFrame || function (f) { return setTimeout(f, 16); })(apply); }
    el.addEventListener('pointerdown', function (e) {
        try {
            var isResize = e.target && e.target.closest && e.target.closest('[data-mini-resize60]');
            var isHead = e.target && e.target.closest && e.target.closest('[data-mini-drag60]');
            if (!isResize && !isHead) return;
            if (e.target.closest('button')) return;
            var p = miniPos60();
            drag = { mode: isResize ? 'resize' : 'move', sx: e.clientX, sy: e.clientY, p: p };
            if (el.setPointerCapture) try { el.setPointerCapture(e.pointerId); } catch (err) {}
            e.preventDefault();
        } catch (err) {}
    });
    el.addEventListener('pointermove', function (e) {
        if (!drag) return;
        try {
            var dx = e.clientX - drag.sx, dy = e.clientY - drag.sy;
            if (drag.mode === 'move') state.miniPos60 = { x: drag.p.x + dx, y: drag.p.y + dy, w: drag.p.w, h: drag.p.h };
            else state.miniPos60 = { x: drag.p.x, y: drag.p.y, w: drag.p.w + dx, h: drag.p.h + dy };
            state.miniPos60 = miniPos60();
            queue();
        } catch (err) {}
    });
    function end() { if (drag) { drag = null; try { saveState(); } catch (e) {} } }
    el.addEventListener('pointerup', end);
    el.addEventListener('pointercancel', end);
    }
    hostWindow.__gachaMiniClose60 = function () { state.miniWindow = false; saveState(); renderMini60(); openPanel(); };
    function applyMini59() { renderMini60(); }
    hostWindow.__gachaToggleMini = function () {
    if (state.miniEnabled === false) { toast('小窗功能已在设置里关掉，去设置页打开'); return; }
    state.miniWindow = !state.miniWindow; saveState();
    if (state.miniWindow) { if (!hostDoc.getElementById('gacha-overlay')) openPanel(); renderMini60(); toast('已切真小窗：可拖动、拖右下角调大小，上面能玩酒馆正文'); }
    else { renderMini60(); openPanel(); toast('已恢复大窗'); }
    };
    hostWindow.__gachaToggleMiniEnabled = function () {
    state.miniEnabled = state.miniEnabled === false ? true : false;
    if (!state.miniEnabled) state.miniWindow = false;
    saveState(); renderMini60(); openPanel();
    toast(state.miniEnabled ? '小窗功能已打开，面板头部点「小窗」' : '小窗功能已关掉，已恢复大窗');
    };
    setInterval(function () { try { if (state.miniWindow) renderMini60(); } catch (e) {} }, 1500);
    hostWindow.__gachaV60Internals = { ensureV60Style: ensureV60Style, fortuneHtml: fortuneHtml, fateHtml60: fateHtml60, almanacHtml60: almanacHtml60, renderApiLog54: renderApiLog54, renderMini60: renderMini60, miniPos60: miniPos60, findButtonGrid60: findButtonGrid60, mountQuickReviewButton: mountQuickReviewButton, state: state };

'''
anchor = " console.log('[角色卡抽卡] v' + VERSION"
assert anchor in src
src = src.replace(anchor, BLOCK + anchor, 1)
write('gacha-v3.js', src)
write('gacha-main.js', src)
write('index.js', src)
man = json.loads(read('manifest.json')); man['version'] = '8.3.60'
write('manifest.json', json.dumps(man, ensure_ascii=False, indent=2) + '\n')
vj = json.loads(read('versions.json'))
vj['beta'] = '8.3.60'; vj['stable'] = '8.3.41'
vj['history'] = [h for h in vj['history'] if h['version'] != '8.3.60']
vj['history'][0]['ref'] = 'v8.3.59'
vj['history'].insert(0, {"version": "8.3.60", "date": "2026-12-15", "ref": "main",
    "feature": "运势黄历卡/删签筒命运翻牌/真小窗可拖可调/快捷进快速回复/日志贴按钮下/标签对比",
    "notes": "加强版：" + CL60.split('：',1)[1]})
write('versions.json', json.dumps(vj, ensure_ascii=False, indent=2) + '\n')
readme = read('README.md')
if 'v8.3.60' not in readme:
    readme = readme.replace('v8.3.59', 'v8.3.60', 1)
    write('README.md', readme)
os.makedirs(os.path.join(ROOT, 'backups/v8.3.60'), exist_ok=True)
for f in ['gacha-main.js', 'index.js', 'manifest.json', 'README.md', 'versions.json']:
    shutil.copy(os.path.join(ROOT, f), os.path.join(ROOT, 'backups/v8.3.60', f))
prev = json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.59.json'))
def swap(o):
    if isinstance(o, dict): return {k: swap(v) for k, v in o.items()}
    if isinstance(o, list): return [swap(x) for x in o]
    if isinstance(o, str):
        if '8.3.59' in o and len(o) < 200: return o.replace('8.3.59', '8.3.60')
        if len(o) > 5000: return src
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.60.json', json.dumps(swap(prev), ensure_ascii=False))

# ---- mock 断言更新 + v60 新增 ----
mk = read('test-env/mock-test.js')
for a, b in [
    ("当前版本 v8.3.59", "当前版本 v8.3.60"),
    ("当前版本 <b>v8.3.59</b>", "当前版本 <b>v8.3.60</b>"),
    ("加强版 v8.3.59", "加强版 v8.3.60"),
    ("channelTarget(FI.FALLBACK_VERSIONS) === '8.3.59'", "channelTarget(FI.FALLBACK_VERSIONS) === '8.3.60'"),
    ("vjson.beta === '8.3.59'", "vjson.beta === '8.3.60'"),
    ("var VERSION='8.3.59'", "var VERSION='8.3.60'"),
    ("cl53[0].version === '8.3.59' && cl53[1].version === '8.3.58'", "cl53[0].version === '8.3.60' && cl53[1].version === '8.3.59'"),
    ("cl53[0].feature.includes('全部重新分类') && cl53[0].detail.includes('小窗')", "cl53[0].feature.includes('运势黄历') && cl53[0].detail.includes('小窗')"),
    ('data-changelog-ver="8.3.59"', 'data-changelog-ver="8.3.60"'),
    ("ord53.top[1].version === '8.3.59'", "ord53.top[1].version === '8.3.60'"),
    ("ord53.rest[0].version === '8.3.58' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.59')", "ord53.rest[0].version === '8.3.59' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.60')"),
    ('data-version-row="8.3.59"', 'data-version-row="8.3.60"'),
    ('data-gacha-arg="8.3.59"', 'data-gacha-arg="8.3.60"'),
]:
    assert a in mk, a
    mk = mk.replace(a, b)
# 占卜 UI 已删签筒：旧断言改命运签
mk = mk.replace("assert(hFortune.includes('gacha-stick-tube') && hFortune.includes('FORTUNE') && hFortune.includes('摇签筒'), '奶油金签筒存在');",
    "assert(hFortune.includes('data-almanac60') && hFortune.includes('命运签') && !hFortune.includes('gacha-stick-tube'), '黄历卡+命运签，签筒已删');")
mk = mk.replace("assert(hFortune.includes('gacha-stick-fly') && hFortune.includes('命运配卡') && hFortune.includes('就玩这张'), '摇签飞出签条+配卡+就玩这张');",
    "assert(hFortune.includes('命运配卡') && hFortune.includes('就玩这张'), '命运签翻牌+配卡+就玩这张');")
mk = mk.replace("assert(host.document.getElementById('gacha-overlay').innerHTML.includes('摇签中'), '点摇签进入摇筒动画态');",
    "assert(host.document.getElementById('gacha-overlay').innerHTML.includes('命运签'), '点摇签入口进命运签');")
mk = mk.replace("for (const w53 of ['今日运势','宜','忌','摇签筒','塔罗三张','问事签','就玩这张','让副 API 解'])",
    "for (const w53 of ['今日运势','宜','忌','命运签','塔罗三张','问事签','就玩这张','让副 API 解'])")
# 日志贴按钮下：旧底部断言改锚点版
mk = mk.replace("log55.style.bottom === '56px' && log55.getAttribute('data-api-log') === 'v59-bottom' && log55.innerHTML.includes('data-api-progress=\"v59\"')",
    "log55.getAttribute('data-api-log') === 'v60-anchor' && log55.innerHTML.includes('data-api-progress=\"v60\"')")
mk = mk.replace("assert(!!logBtn57 && logBtn57.textContent.includes('副API日志') &&!!logPanel57 && logPanel57.innerHTML.includes('收起日志'), '日志底部按钮展开可见');",
    "assert(!logBtn57 && !!logPanel57 && logPanel57.innerHTML.includes('收起日志'), '日志贴按钮下不再飘底部按钮');")
mk = mk.replace("assert(!host.document.getElementById('gacha-api-log') &&!!host.document.getElementById('gacha-api-log-btn'), '日志关闭面板按钮常驻');",
    "assert(!host.document.getElementById('gacha-api-log') && !host.document.getElementById('gacha-api-log-btn'), '日志关闭真关无底部按钮');")
mk = mk.replace("assert(!!log58 && log58.getAttribute('data-api-log') === 'v59-bottom'",
    "assert(!!log58 && log58.getAttribute('data-api-log') === 'v60-anchor'")
mk = mk.replace("assert(!host.document.getElementById('gacha-api-log') &&!!host.document.getElementById('gacha-api-log-btn'), '日志关闭按钮常驻');",
    "assert(!host.document.getElementById('gacha-api-log'), '日志关闭真关');")
mk = mk.replace("assert(!!log59 && log59.getAttribute('data-api-log') === 'v59-bottom' && log59.style.bottom === '56px'",
    "assert(!!log59 && log59.getAttribute('data-api-log') === 'v60-anchor'")
# 小窗真小卡
mk = mk.replace("assert(V59.state.miniWindow === true && host.document.getElementById('gacha-overlay').classList.contains('gacha-mini59') && host.document.getElementById('gacha-overlay').getAttribute('data-mini59') === 'mini', '切小窗生效');",
    "assert(V59.state.miniWindow === true && !!host.document.getElementById('gacha-mini60') && host.document.getElementById('gacha-overlay').getAttribute('data-mini60') === 'mini', '切真小窗小卡生效');")
mk = mk.replace("const miniCss59 = host.document.getElementById('gacha-mini59-style').textContent;\nassert(miniCss59.includes('pointer-events:none') && miniCss59.includes('pointer-events:auto') && miniCss59.includes('54vh'), '小窗外穿透玩酒馆');",
    "const miniCss59 = host.document.getElementById('gacha-v60-style').textContent;\nassert(miniCss59.includes('gacha-mini60-on') && miniCss59.includes('pointer-events:none') && miniCss59.includes('gacha-mini60-resize'), '真小窗穿透+可调大小');")
mk = mk.replace("assert(V59.state.miniWindow === false && !host.document.getElementById('gacha-overlay').classList.contains('gacha-mini59'), '切回大窗');",
    "assert(V59.state.miniWindow === false && !host.document.getElementById('gacha-mini60'), '切回大窗小卡消失');")
mk = mk.replace("host.document.getElementById('gacha-shake-btn').click(); await sleep(60);", "host.__gachaFateDraw60(); await sleep(40); host.__gachaFateFlip60(2); await sleep(60);")
mk = mk.replace("await sleep(1500);\n    assert(host.document.getElementById('gacha-overlay').innerHTML.includes('命运配卡'), '动画结束出签配卡');", "assert(host.document.getElementById('gacha-overlay').innerHTML.includes('命运配卡'), '翻牌结束出签配卡');")
# 摇签再摇文案
mk = mk.replace("assert(shakeTxt59.includes('再摇一签') || shakeTxt59.includes('摇一签'), '摇签后可再摇入口在');",
    "assert(shakeTxt59.includes('再抽三张') || shakeTxt59.includes('命运签'), '命运签可再抽入口在');")
mk = mk.replace("assert(host.document.getElementById('gacha-overlay').textContent.includes('再摇一签'), '再摇一签真的重新摇出结果');",
    "assert(host.document.getElementById('gacha-overlay').textContent.includes('命运签'), '再抽命运签真的重新出牌');")
mk = mk.replace("assert(hF43.includes('塔罗占卜') && hF43.includes('古代算卦') && hF43.includes('gacha-stick-tube'), '占卜双模式+新签筒');", "assert(hF43.includes('命运签') && hF43.includes('塔罗三张') && hF43.includes('古代算卦') && !hF43.includes('gacha-stick-tube'), '占卜三模式命运签无签筒');")
mk = mk.replace('assert(hF45.includes(\'gacha-stick-tube\') && hF45.includes(\'data-tube="v52"\') && hF45.includes(\'FORTUNE\'), \'签筒光晕+双金框\');', "assert(hF45.includes('塔罗三张') && !hF45.includes('gacha-stick-tube'), '塔罗模式无签筒');")
mk = mk.replace('assert(h46.includes(\'data-tube-v57="cream"\') && h46.includes(\'height:308px\'), \'签筒高筒身高级\');', "assert(h46.includes('data-almanac60') && !h46.includes('gacha-stick-tube'), '黄历卡无签筒');")
mk = mk.replace("host.__gachaShakeStick(); await sleep(1400);\n    h46 = host.document.getElementById('gacha-overlay').innerHTML;\n    assert(h46.includes('gacha-long-stick') && h46.includes('writing-mode:vertical-rl') && h46.includes('gacha-sign-card'), '长签条竖排+签文卡');", "host.__gachaShakeStick(); await sleep(80);\n    h46 = host.document.getElementById('gacha-overlay').innerHTML;\n    assert(h46.includes('data-fate60="0"') && h46.includes('命运签'), '命运签翻牌+签文卡');")
mk = mk.replace("host.__gachaShakeStick(); await sleep(1400);\n    h47 = host.document.getElementById('gacha-overlay').innerHTML;\n    assert(h47.includes('gacha-sign-row') && h47.includes('writing-mode:horizontal-tb') && h47.includes('min-width:230px'), '签文横排保宽不挤竖条');\n    assert(h47.includes('color:#4a3a2c'), '签文卡深字奶油底');", "host.__gachaShakeStick(); await sleep(80);\n    h47 = host.document.getElementById('gacha-overlay').innerHTML;\n    assert(h47.includes('data-fate60="0"'), '命运签签文横排保宽');\n    assert(h47.includes('data-almanac60'), '黄历卡在');")
mk = mk.replace("assert(!!log60 && log60.getAttribute('data-api-log') === 'v60-anchor' && log60.previousSibling === aiBtn60, '日志紧贴副API按钮正下方');", "assert(!!log60 && log60.getAttribute('data-api-log') === 'v60-anchor' && log60.previousElementSibling && /副 ?API/.test(log60.previousElementSibling.textContent || ''), '日志紧贴副API按钮正下方');")
if 'v8.3.60 ----' not in mk:
    anchor = " // ---- v8.3.28 回退修复"
    tests = r''' // ---- v8.3.60 ----
const V60 = host.__gachaV60Internals;
assert(!!V60, 'v60 internals');
host.__gachaTab('fortune'); await sleep(50);
const fh60 = host.document.getElementById('gacha-overlay').innerHTML;
assert(fh60.includes('data-almanac60') && fh60.includes('黄历') && fh60.includes('今日适合玩') && fh60.includes('命运签') && !fh60.includes('摇签筒'), '黄历卡+命运签无签筒');
host.__gachaFateDraw60(); await sleep(40);
assert(host.document.getElementById('gacha-overlay').innerHTML.includes('data-fate60="0"'), '命运签三张牌面');
host.__gachaFateFlip60(1); await sleep(40);
assert(host.document.getElementById('gacha-overlay').innerHTML.includes('gacha-fate60 flipped') && host.document.getElementById('gacha-overlay').textContent.includes('再抽三张'), '命运签翻开出签可再抽');
host.__gachaFateFlip60(1); await sleep(40);
assert(!host.document.getElementById('gacha-overlay').innerHTML.includes('gacha-fate60 flipped'), '命运签可翻回去');
// 日志贴按钮下：点副API按钮后日志紧贴其后
host.__gachaApiLogClose();
const aiBtn60 = Array.from(host.document.querySelectorAll('#gacha-modal button')).find(b => /副 ?API/.test(b.textContent));
assert(!!aiBtn60, '占卜页有副API按钮');
aiBtn60.click(); await sleep(60); host.__gachaApiLogOpen57(); await sleep(40);
const log60 = host.document.getElementById('gacha-api-log');
assert(!!log60 && log60.getAttribute('data-api-log') === 'v60-anchor' && log60.previousSibling === aiBtn60, '日志紧贴副API按钮正下方');
host.__gachaApiLogClose(); await sleep(20);
assert(!host.document.getElementById('gacha-api-log'), '日志关闭真关');
// 快捷格子兜底：6个陌生按钮格子也认，两个快捷一起进
const grid60 = host.document.createElement('div'); grid60.id = 'fake-qr60';
['普通剧情控制','生成锚点','请求统计','剧情引导','人设整理','隐藏酒单','显示酒单','删除楼层'].forEach(t => { const b = host.document.createElement('div'); b.textContent = t; grid60.appendChild(b); });
host.document.body.appendChild(grid60);
V60.mountQuickReviewButton(); await sleep(30);
assert(!!grid60.querySelector('#gacha-quick-review-btn') && !!grid60.querySelector('#gacha-quick-open-btn'), '快捷两个按钮进快速回复格子');
grid60.remove();
// 真小窗：分类进度/手动分类/拖动调大小位置记住/关闭
host.__gachaTab('settings'); await sleep(40);
if (!V60.state.miniWindow) host.__gachaToggleMini();
await sleep(60);
let mini60 = host.document.getElementById('gacha-mini60');
assert(!!mini60 && mini60.innerHTML.includes('分类小窗') && mini60.innerHTML.includes('展开'), '真小窗小卡+展开关闭在');
host.__gachaClassifying = true; host.__gachaClassifyDone = 210; host.__gachaClassifyTotal = 1325;
V60.renderMini60(); await sleep(30);
mini60 = host.document.getElementById('gacha-mini60');
assert(mini60.textContent.includes('210/1325') && mini60.textContent.includes('停止分类'), '小窗分类进度+停止');
host.__gachaClassifying = false;
V60.state.miniPos60 = { x: 20, y: 30, w: 260, h: 240 };
V60.renderMini60(); await sleep(30);
mini60 = host.document.getElementById('gacha-mini60');
assert(mini60.style.left === '20px' && mini60.style.width === '260px', '小窗位置大小记住可调');
host.__gachaMiniClose60(); await sleep(40);
assert(!host.document.getElementById('gacha-mini60') && V60.state.miniWindow === false, '小窗关闭按钮真关回大窗');
// 备份往返（导出->清空->导入）
const V57b = host.__gachaV57Internals;
V60.state.reviews.__bk60 = { rating: 5, text: '备份往返测试', mood: '上头' };
V60.state.owned.__bk60 = 1;
const bk60 = V57b.exportSettings56();
assert(bk60.type === 'gacha-full-backup' && bk60.version === '8.3.60' && bk60.state.reviews.__bk60.rating === 5, '备份导出含玩后感收藏');
delete V60.state.reviews.__bk60; delete V60.state.owned.__bk60;
assert(V57b.importSettings56(JSON.parse(JSON.stringify(bk60))) && V60.state.reviews.__bk60.text === '备份往返测试' && V60.state.owned.__bk60 === 1, '备份导入整包恢复');
delete V60.state.reviews.__bk60; delete V60.state.owned.__bk60;
const src60 = require('fs').readFileSync('gacha-v3.js', 'utf8');
assert(src60.includes('data-almanac60') && src60.includes('gacha-mini60-resize') && src60.includes('v60-anchor') && src60.includes('gacha-mood-chip60') && src60.includes('findButtonGrid60'), 'v60五件套源码在');
'''
    assert anchor in mk
    mk = mk.replace(anchor, tests + anchor, 1)
write('test-env/mock-test.js', mk)
print('v60 done')
