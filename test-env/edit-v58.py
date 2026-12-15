#!/usr/bin/env python3
# v8.3.57 -> v8.3.58 加强版（stable 8.3.41 不动）
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f: return f.read()
def write(p, s):
    with open(os.path.join(ROOT, p), 'w', encoding='utf-8') as f: f.write(s)

src = read('gacha-v3.js')
assert "var VERSION='8.3.57';" in src
src = src.replace("var VERSION='8.3.57';", "var VERSION='8.3.58';", 1)
CL58 = "v8.3.58（加强版）：暗黑模式字体看不清全修（打开面板就注入对比样式，推特深色/暗夜星空/星月塔罗/P站深夜的正文、按钮、标签、输入框、列表行、分区卡、横幅全部深底浅字，不再白底白字/黑底黑字；其他主题也逐套修对比，浅灰小字加深）；摇签筒配套当前主题（筒身/筒口/签条/文字全跟占卜配色走，深色主题是深色筒、粉色主题是粉筒，不再永远奶油筒）；塔罗改参考图样式（奶油牌面+深蓝线条+罗马数字+场景线描，圣杯宝剑权杖星币按点数画线描，牌背深蓝月相线描）；所有进度条随主题变色（分类进度/保底/图鉴/精选进度全跟主题强调色，轨道底色也跟主题）；解签改具体不搞笑（内置提示词禁段子禁空话，必须点名配卡、引用标签人设、给情感方向和可直接复制的开场白；没配副API的本地解签也改成具体分段）；摇签特效改高级（筒身缓摇、签条错峰轻跳、一根签带光环光束星点优雅升起）；标签改后玩后感对应位置自动改（玩后感新增标签行实时跟随，改大类/加标签/删标签/人工分类后档案分类、内容简介、粉丝榜等位置一起刷新）；所有副API调用都在底部弹日志窗口（想梗/开场白/解签/分类/提炼/AI选池/测试连接全覆盖，发送中进度条+已等秒数、成功失败一眼可见，分类时显示分类进度百分比，可收起可关闭，新请求自动再弹出来）。"
src = src.replace("var CHANGELOG = 'v8.3.57（加强版）", "var CHANGELOG = '" + CL58 + "v8.3.57（加强版）", 1)

old_fb = "feature: '全部数据备份/奶油签筒/塔罗大修/日志底部按钮展开/推特黑背景/分类题材规范'"
assert old_fb in src
src = src.replace(old_fb, "feature: '暗黑对比全修/签筒配套主题/塔罗线描/进度条跟主题/解签具体/玩后感标签同步/副API底部日志进度'", 1)
src, n = re.subn(r"(history: \[\s*\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: '[^']*', notes: ')[^']*(' \},)",
r"\g<1>加强版：" + CL58.split('：',1)[1] + r"\g<2>\n { version: '8.3.57', date: '2026-12-15', ref: 'v8.3.57', feature: '全部数据备份/奶油签筒/塔罗大修/日志底部按钮展开/推特黑背景/分类题材规范', notes: '加强版：全部数据备份、奶油签筒、塔罗大修、副API日志底部按钮展开、推特黑背景、分类题材规范'},",
src, count=1)
assert n == 1, 'fallback notes'

# ---- 打开面板就注入 v58 对比样式（根因：旧对比CSS很多页面没注入）----
old_open = "try { ensureV47Style(); ensureV50Style(); ensureV51Style(); ensureV52Style(); bindUpdateDelegation(); } catch (e) {}"
assert old_open in src
src = src.replace(old_open, "try { ensureV47Style(); ensureV50Style(); ensureV51Style(); ensureV52Style(); ensureV58Style(); bindUpdateDelegation(); } catch (e) {}", 1)

# ---- 进度条随主题：分类顶卡/内嵌进度/复核进度改主题变量 ----
old_prog = """return (hostWindow.__gachaClassifying ? '<div style="background:#eef6f1;border:1px solid #bfe3d2;border-radius:14px;padding:10px 14px;margin-bottom:12px;font-size:14px;">AI 分类中 <b id="gacha-classify-progress">' + (hostWindow.__gachaClassifyDone || 0) + '/' + (hostWindow.__gachaClassifyTotal || 0) + '</b><div style="height:10px;background:#dcefe4;border-radius:99px;margin-top:8px;overflow:hidden;"><div id="gacha-classify-bar" style="height:100%;width:' + (hostWindow.__gachaClassifyTotal ? Math.round((hostWindow.__gachaClassifyDone||0)/hostWindow.__gachaClassifyTotal*100) : 0) + '%;background:linear-gradient(90deg,#57b98d,#ffb03a);border-radius:99px;transition:width .4s;"></div></div></div>' : '') +"""
assert old_prog in src, 'classify top progress'
new_prog = """return (hostWindow.__gachaClassifying ? '<div data-progress-card="v58" style="background:var(--g-panel-card);border:1.5px solid var(--g-accent);color:var(--g-ink,inherit);border-radius:14px;padding:10px 14px;margin-bottom:12px;font-size:14px;font-weight:700;">AI 分类中 <b id="gacha-classify-progress">' + (hostWindow.__gachaClassifyDone || 0) + '/' + (hostWindow.__gachaClassifyTotal || 0) + '</b><div class="gacha-progress-track58" style="height:11px;background:var(--g-track);border-radius:99px;margin-top:8px;overflow:hidden;"><div id="gacha-classify-bar" class="gacha-progress-fill58" style="height:100%;width:' + (hostWindow.__gachaClassifyTotal ? Math.round((hostWindow.__gachaClassifyDone||0)/hostWindow.__gachaClassifyTotal*100) : 0) + '%;background:var(--g-bar);border-radius:99px;transition:width .4s;"></div></div></div>' : '') +"""
src = src.replace(old_prog, new_prog, 1)

for old_id in ['gacha-recheck-progress', 'gacha-inline-progress']:
    old_c = "'<div id=\"" + old_id + "\" style=\"display:none;background:rgba(255,255,255,.85);border-radius:12px;padding:10px 12px;margin-top:8px;font-size:14px;font-weight:700;\"></div>'"
    if old_c not in src:
        old_c = "'<div id=\"" + old_id + "\" style=\"display:none;background:#eef6f1;border:1px solid #bfe3d2;border-radius:14px;padding:10px 14px;margin-bottom:8px;font-size:14px;font-weight:700;\"></div>'"
    assert old_c in src, old_id
    new_c = "'<div id=\"" + old_id + "\" data-progress-card=\"v58\" style=\"display:none;background:var(--g-panel-card);border:1.5px solid var(--g-accent);color:var(--g-ink,inherit);border-radius:14px;padding:10px 14px;margin-bottom:8px;font-size:14px;font-weight:700;\"></div>'"
    src = src.replace(old_c, new_c, 1)

old_dyn = """'<div style="height:14px;background:#dcefe4;border-radius:99px;margin-top:8px;overflow:hidden;clear:both;">' +
                        '<div style="height:100%;width:' + pct + '%;background:linear-gradient(90deg,#57b98d,#ffb03a);border-radius:99px;transition:width .4s;"></div></div>'"""
assert old_dyn in src, 'dynamic progress bar'
src = src.replace(old_dyn, """'<div class="gacha-progress-track58" style="height:14px;background:var(--g-track);border-radius:99px;margin-top:8px;overflow:hidden;clear:both;">' +
                        '<div class="gacha-progress-fill58" style="height:100%;width:' + pct + '%;background:var(--g-bar);border-radius:99px;transition:width .4s;"></div></div>'""", 1)

# 可疑横幅改主题变量（深色不再白底白字）
old_susp = """var suspBanner = '<div class="gacha-banner" data-theme-page="classify" style="background:' + (susp.length ? '#fff8ec;border:1px solid #f0d9ae;color:#5a4630' : '#eef6f1;border:1px solid #bfe3d2;color:#2f5a46') + ';border-radius:16px;padding:14px;margin-bottom:12px;">' +"""
assert old_susp in src, 'susp banner'
src = src.replace(old_susp, """var suspBanner = '<div class="gacha-banner" data-theme-page="classify" data-banner-v58="1" style="background:var(--g-panel-card);border:1.5px solid var(--g-accent);color:var(--g-ink,inherit);border-radius:16px;padding:14px;margin-bottom:12px;">' +""", 1)

# 占卜配色次级字加深/提亮（对比）
for a, b in [
    ("po18: { bg: '#ffffff', card: '#ffffff', ink: '#333333', sub: '#8a8a8a'", "po18: { bg: '#ffffff', card: '#ffffff', ink: '#333333', sub: '#6b5a62'"),
    ("qidian: { bg: '#ffffff', card: '#ffffff', ink: '#333333', sub: '#888888'", "qidian: { bg: '#ffffff', card: '#ffffff', ink: '#333333', sub: '#6e625c'"),
    ("twitterdark: { bg: '#000000', card: '#16181c', ink: '#e7e9ea', sub: '#71767b'", "twitterdark: { bg: '#000000', card: '#16181c', ink: '#e7e9ea', sub: '#a7adb5'"),
    ("twitter: { bg: '#ffffff', card: '#ffffff', ink: '#0f1419', sub: '#536471'", "twitter: { bg: '#ffffff', card: '#ffffff', ink: '#0f1419', sub: '#42525f'"),
]:
    assert a in src, a[:40]
    src = src.replace(a, b, 1)

# ---- 玩后感标签行：通用形态 prMeta 后 + PO18 内容简介后 ----
old_meta_end = """                }).join('') + '</div>' +
                '<div style="border-top:1.5px dashed var(--g-btn-border);margin:16px 0 4px;"></div></div>';"""
assert old_meta_end in src, 'pr meta end'
src = src.replace(old_meta_end, """                }).join('') + '</div>' + reviewTagsRow58(big, small) +
                '<div style="border-top:1.5px dashed var(--g-btn-border);margin:16px 0 4px;"></div></div>';""", 1)
old_po18_intro = "po18IntroHtml(card, sum, small) + '<div style=\"font-size:12px;color:#999;margin-top:9px;\">珍珠打赏"
assert old_po18_intro in src, 'po18 intro'
src = src.replace(old_po18_intro, "po18IntroHtml(card, sum, small) + reviewTagsRow58(big, small) + '<div style=\"font-size:12px;color:#999;margin-top:9px;\">珍珠打赏", 1)

V58 = r'''
    // ================= v8.3.58 =================
    /* 1 暗黑对比全修 + 其他主题对比 + 3 进度条随主题：每套补齐 ink/sub/track/bar，打开面板就注入并保持在样式表最后 */
    function ensureV58Style() {
    var id = 'gacha-v58-style';
    var el = hostDoc.getElementById(id);
    if (!el) { el = hostDoc.createElement('style'); el.id = id; }
    var D = '#gacha-modal[data-gacha-theme="night"],#gacha-modal[data-gacha-theme="tarotnight"],#gacha-modal[data-gacha-theme="pwall"],#gacha-modal[data-gacha-theme="twitterdark"]';
    var dBtn = D.split(',').map(function (s) { return s + ' button'; }).join(',');
    var dLight = [];
    ['background:#fff;', 'background:#ffffff', 'background:rgba(255,255,255,.85)', 'background:rgba(255,255,255,.88)', 'background:rgba(255,255,255,.92)', 'background:#eef6f1', 'background:#fff8ec', 'background:#fdf6e3', 'background:#fffdf8', 'background:#fffaf5', 'background:#f3f0ee'].forEach(function (bg) {
    D.split(',').forEach(function (s) { dLight.push(s + ' [style*="' + bg + '"]'); });
    });
    el.textContent =
    /* 每套主题：正文/次级字/进度轨道/进度条渐变 */
    '#gacha-modal{--g-ink:#2c4436;--g-sub:#4f6a5a;--g-track:rgba(63,174,135,.18);--g-bar:linear-gradient(90deg,#3fae87,#7cc7a5);--g-chip-on-color:#ffffff}' +
    '#gacha-modal[data-gacha-theme="fresh"]{--g-accent:#2f8f6e;--g-ink:#274435;--g-sub:#476354;--g-bar:linear-gradient(90deg,#2f8f6e,#6fc7a8)}' +
    '#gacha-modal[data-gacha-theme="plush"]{--g-accent:#d98a4c;--g-ink:#4a3a28;--g-sub:#75593c;--g-track:rgba(217,138,76,.2);--g-bar:linear-gradient(90deg,#e8a458,#f2c078)}' +
    '#gacha-modal[data-gacha-theme="peach"]{--g-accent:#e07a4a;--g-ink:#54382a;--g-sub:#7d5a44;--g-track:rgba(224,122,74,.2);--g-bar:linear-gradient(90deg,#f09a5c,#f27d6a)}' +
    '#gacha-modal[data-gacha-theme="sakura"]{--g-accent:#d96a96;--g-ink:#5a3444;--g-sub:#85566a;--g-track:rgba(217,106,150,.2);--g-bar:linear-gradient(90deg,#e58bb0,#f2aec9)}' +
    '#gacha-modal[data-gacha-theme="nocturne"]{--g-accent:#c94a7e;--g-ink:#5c2f45;--g-sub:#85506c;--g-track:rgba(201,74,126,.2);--g-bar:linear-gradient(90deg,#d96a9a,#c94a7e)}' +
    '#gacha-modal[data-gacha-theme="toy"]{--g-accent:#d96a96;--g-ink:#5a3444;--g-sub:#85566a;--g-track:rgba(217,106,150,.2);--g-bar:linear-gradient(90deg,#ff9ec4,#ffc2d9);--g-chip-on-color:#7a2f52}' +
    '#gacha-modal[data-gacha-theme="ink"]{--g-accent:#7a6a42;--g-ink:#38311f;--g-sub:#5f5540;--g-track:rgba(122,106,66,.22);--g-bar:linear-gradient(90deg,#8a9a7a,#b08a4c)}' +
    '#gacha-modal[data-gacha-theme="ocean"]{--g-accent:#2f7fb8;--g-ink:#243d52;--g-sub:#46657e;--g-track:rgba(47,127,184,.2);--g-bar:linear-gradient(90deg,#4a9fd8,#7cc0e8)}' +
    '#gacha-modal[data-gacha-theme="celadon"]{--g-accent:#4a7a62;--g-ink:#2a4436;--g-sub:#4c6a5a;--g-track:rgba(74,122,98,.2);--g-bar:linear-gradient(90deg,#5a9474,#8fc3a8)}' +
    '#gacha-modal[data-gacha-theme="bakery"]{--g-accent:#b07a2a;--g-ink:#543e22;--g-sub:#7d6038;--g-track:rgba(176,122,42,.22);--g-bar:linear-gradient(90deg,#d99a3a,#eec27f);--g-chip-on-color:#4a3208}' +
    '#gacha-modal[data-gacha-theme="ao3"]{--g-accent:#990000;--g-ink:#2a2a2a;--g-sub:#5a4a4a;--g-track:rgba(153,0,0,.16);--g-bar:linear-gradient(90deg,#990000,#c0392b)}' +
    '#gacha-modal[data-gacha-theme="jj"]{--g-accent:#1d7a43;--g-ink:#27402a;--g-sub:#47634c;--g-track:rgba(29,122,67,.18);--g-bar:linear-gradient(90deg,#2e9e5b,#37b96a)}' +
    '#gacha-modal[data-gacha-theme="mag"]{--g-accent:#111111;--g-ink:#111111;--g-sub:#444444;--g-track:rgba(17,17,17,.16);--g-bar:linear-gradient(90deg,#111111,#555555)}' +
    '#gacha-modal[data-gacha-theme="news"]{--g-accent:#8a6a3a;--g-ink:#2b2620;--g-sub:#5f5340;--g-track:rgba(138,106,58,.22);--g-bar:linear-gradient(90deg,#8a6a3a,#c9a24f)}' +
    '#gacha-modal[data-gacha-theme="po18"]{--g-accent:#d6336c;--g-ink:#333333;--g-sub:#6b5a62;--g-track:rgba(214,51,108,.16);--g-bar:linear-gradient(90deg,#f06a96,#d6336c)}' +
    '#gacha-modal[data-gacha-theme="qidian"]{--g-accent:#b02a1e;--g-ink:#333333;--g-sub:#6e625c;--g-track:rgba(176,42,30,.16);--g-bar:linear-gradient(90deg,#e85a44,#b02a1e)}' +
    '#gacha-modal[data-gacha-theme="tomato"]{--g-accent:#e85d1f;--g-ink:#402c20;--g-sub:#75543e;--g-track:rgba(232,93,31,.18);--g-bar:linear-gradient(90deg,#f58a4a,#e85d1f)}' +
    '#gacha-modal[data-gacha-theme="twitter"]{--g-accent:#1d9bf0;--g-ink:#0f1419;--g-sub:#42525f;--g-track:rgba(29,155,240,.18);--g-bar:linear-gradient(90deg,#1d9bf0,#7ec3f7)}' +
    '#gacha-modal[data-gacha-theme="forum"]{--g-accent:#3a6a9a;--g-ink:#24364a;--g-sub:#4c627a;--g-track:rgba(58,106,154,.18);--g-bar:linear-gradient(90deg,#5a7a9a,#3a6a9a)}' +
    /* 深色四套：全变量深底浅字 */
    '#gacha-modal[data-gacha-theme="night"]{--g-accent:#8aa8e8;--g-ink:#f2f5ff;--g-sub:#c2cfee;--g-track:rgba(138,168,232,.28);--g-bar:linear-gradient(90deg,#5b7fd4,#a8c2f2);--g-btn-bg:#26365e;--g-btn-color:#eef2ff;--g-btn-border:rgba(150,175,255,.55);--g-chip-bg:#26365e;--g-chip-color:#e6edff;--g-chip-border:rgba(150,175,255,.55);--g-chip-on:linear-gradient(135deg,#e8b64c,#d98a4c);--g-chip-on-color:#3a2a08;--g-row-bg:#1d2a4a;--g-row-border:rgba(150,175,255,.35);--g-panel-card:#1d2a4a;--g-tab-bg:#16213c;--g-tab-color:#c9d6f5;--g-tab-on:linear-gradient(135deg,#5b7fd4,#8aa8e8);--g-tab-on-color:#ffffff;--g-input-bg:#141f3a;--g-input-color:#f2f5ff;--g-input-border:rgba(150,175,255,.55)}' +
    '#gacha-modal[data-gacha-theme="tarotnight"]{--g-accent:#c9a24f;--g-ink:#f8f0da;--g-sub:#d8c9ee;--g-track:rgba(201,162,79,.3);--g-bar:linear-gradient(90deg,#c9a24f,#e8cf96);--g-btn-bg:#2c1f57;--g-btn-color:#f8f0da;--g-btn-border:rgba(201,162,79,.65);--g-chip-bg:#2c1f57;--g-chip-color:#f2e8ce;--g-chip-border:rgba(201,162,79,.6);--g-chip-on:linear-gradient(135deg,#c9a24f,#a8823a);--g-chip-on-color:#2a1d08;--g-row-bg:#241a4a;--g-row-border:rgba(160,130,220,.45);--g-panel-card:#241a4a;--g-tab-bg:#1d1440;--g-tab-color:#d8c9ee;--g-tab-on:linear-gradient(135deg,#c9a24f,#a8823a);--g-tab-on-color:#2a1d08;--g-input-bg:#1d1440;--g-input-color:#f8f0da;--g-input-border:rgba(201,162,79,.6)}' +
    '#gacha-modal[data-gacha-theme="pwall"]{--g-accent:#f2762e;--g-ink:#f6efe2;--g-sub:#d3c4a8;--g-track:rgba(242,118,46,.3);--g-bar:linear-gradient(90deg,#f2762e,#ffb03a);--g-btn-bg:#262626;--g-btn-color:#f6efe2;--g-btn-border:rgba(242,118,46,.65);--g-chip-bg:#262626;--g-chip-color:#f2e6d2;--g-chip-border:rgba(242,118,46,.55);--g-chip-on:linear-gradient(135deg,#f2762e,#e85d1f);--g-chip-on-color:#ffffff;--g-row-bg:#1e1e1e;--g-row-border:#3d3d3d;--g-panel-card:#1e1e1e;--g-tab-bg:#141414;--g-tab-color:#d8cbb0;--g-tab-on:linear-gradient(135deg,#f2762e,#e85d1f);--g-tab-on-color:#ffffff;--g-input-bg:#1a1a1a;--g-input-color:#f6efe2;--g-input-border:#4a4a4a}' +
    '#gacha-modal[data-gacha-theme="twitterdark"]{--g-accent:#1d9bf0;--g-ink:#f2f4f5;--g-sub:#b8bfc5;--g-track:rgba(29,155,240,.3);--g-bar:linear-gradient(90deg,#1d9bf0,#7ec3f7);--g-btn-bg:#16181c;--g-btn-color:#f2f4f5;--g-btn-border:#3a4148;--g-chip-bg:#16181c;--g-chip-color:#dbe9f5;--g-chip-border:#3a4a58;--g-chip-on:#1d9bf0;--g-chip-on-color:#ffffff;--g-row-bg:#101214;--g-row-border:#2f3336;--g-panel-card:#16181c;--g-tab-bg:#000000;--g-tab-color:#c8ced3;--g-tab-on:#1d9bf0;--g-tab-on-color:#ffffff;--g-input-bg:#101214;--g-input-color:#f2f4f5;--g-input-border:#3a4148}' +
    /* 通用：正文/分区/横幅/列表行/标签/页签全跟变量 */
    '#gacha-modal{color:var(--g-ink)!important}' +
    '#gacha-modal .gacha-section{background:var(--g-panel-card)!important;color:var(--g-ink)!important;border-color:var(--g-row-border)!important}' +
    '#gacha-modal .gacha-banner{background:var(--g-panel-card)!important;color:var(--g-ink)!important;border:1.5px solid var(--g-accent)!important}' +
    '#gacha-modal .gacha-row{background:var(--g-row-bg)!important;color:var(--g-ink)!important;border-color:var(--g-row-border)!important}' +
    '#gacha-modal .gacha-chips span{background:var(--g-chip-bg)!important;color:var(--g-chip-color)!important;border-color:var(--g-chip-border)!important}' +
    '#gacha-modal [data-classify-chip]{background:var(--g-chip-bg)!important;color:var(--g-chip-color)!important;border:1.5px solid var(--g-chip-border)!important;font-weight:700!important}' +
    '#gacha-modal [data-classify-chip][style*="g-chip-on"]{background:var(--g-chip-on)!important;color:var(--g-chip-on-color)!important;border-color:transparent!important}' +
    '#gacha-modal .gacha-tabbar{background:var(--g-tab-bg)!important;border-color:var(--g-btn-border)!important}' +
    '#gacha-modal .gacha-tab{color:var(--g-tab-color)!important;background:transparent!important}' +
    '#gacha-modal .gacha-tab-on{background:var(--g-tab-on)!important;color:var(--g-tab-on-color)!important}' +
    '#gacha-modal input:not([type="range"]):not([type="checkbox"]),#gacha-modal textarea,#gacha-modal select{background:var(--g-input-bg)!important;color:var(--g-input-color)!important;-webkit-text-fill-color:var(--g-input-color)!important;border-color:var(--g-input-border)!important}' +
    '#gacha-modal ::placeholder{color:var(--g-sub)!important;opacity:.85}' +
    /* 浅灰小字全主题加深 */
    '#gacha-modal [style*="color:#999"],#gacha-modal [style*="color:#a08a80"],#gacha-modal [style*="color:#a08a72"],#gacha-modal [style*="color:#8a8a8a"],#gacha-modal [style*="color:#888"],#gacha-modal [style*="color:#b3a284"]{color:var(--g-sub)!important}' +
    /* 进度条随主题 */
    '#gacha-modal .gacha-progress-track58{background:var(--g-track)!important}' +
    '#gacha-modal .gacha-progress-fill58,#gacha-modal #gacha-classify-bar,#gacha-modal .gacha-pick-bar52{background:var(--g-bar)!important}' +
    '#gacha-modal [data-progress-card="v58"]{background:var(--g-panel-card)!important;color:var(--g-ink)!important;border-color:var(--g-accent)!important}' +
    '#gacha-inline-progress,#gacha-recheck-progress{background:var(--g-panel-card)!important;color:var(--g-ink)!important;border:1.5px solid var(--g-accent)!important}' +
    /* 深色：按钮不再黑字压深底；写死浅底的容器/按钮改深卡浅字 */
    dBtn + '{color:var(--g-btn-color)!important}' +
    D.split(',').map(function (s) { return s + ' button[style*="linear-gradient"],' + s + ' button[style*="g-primary"],' + s + ' button[style*="g-chip-on"],' + s + ' button[style*="#1d9bf0"]'; }).join(',') + '{color:#ffffff!important}' +
    D.split(',').map(function (s) { return s + ' button[style*="background:#fff"],' + s + ' button[style*="background:rgba(255,255,255"],' + s + ' button[style*="background:#ffe4ef"],' + s + ' button[style*="background:#fff7e0"]'; }).join(',') + '{background:var(--g-btn-bg)!important;color:var(--g-btn-color)!important;border-color:var(--g-btn-border)!important}' +
    dLight.join(',') + '{background:var(--g-panel-card)!important;color:var(--g-ink)!important;border-color:var(--g-row-border)!important}' +
    D.split(',').map(function (s) { return s + ' [style*="color:#243044"],' + s + ' [style*="color:#5a4630"],' + s + ' [style*="color:#3d5a4c"],' + s + ' [style*="color:#4a322c"],' + s + ' [style*="color:#33302a"],' + s + ' [style*="color:#2c3a48"]'; }).join(',') + '{color:var(--g-ink)!important}' +
    D.split(',').map(function (s) { return s + ' .gacha-suite-card'; }).join(',') + '{background:var(--g-panel-card)!important;color:var(--g-ink)!important}' +
    D.split(',').map(function (s) { return s + ' .gacha-suite-card div'; }).join(',') + '{color:var(--g-ink)!important}' +
    D.split(',').map(function (s) { return s + ' #gacha-beauty-combo,' + s + ' #gacha-version-center,' + s + ' #gacha-meme-weights,' + s + ' #gacha-stable-notice'; }).join(',') + '{background:var(--g-panel-card)!important;color:var(--g-ink)!important;border-color:var(--g-btn-border)!important}' +
    D.split(',').map(function (s) { return s + ' .gacha-head-title span'; }).join(',') + '{color:var(--g-sub)!important}' +
    /* 4 摇签特效高级：缓摇/错峰轻跳/光环扩散/光束/星点上浮 */
    '@keyframes gachaTubeRock58{0%,100%{transform:rotate(0deg) translateY(0)}16%{transform:rotate(-2.6deg) translateY(1px)}34%{transform:rotate(2.2deg)}52%{transform:rotate(-1.7deg) translateY(-1px)}70%{transform:rotate(1.2deg)}86%{transform:rotate(-.5deg)}}' +
    '.gacha-tube-rock58{animation:gachaTubeRock58 1.25s cubic-bezier(.36,.07,.19,.97) both;transform-origin:50% 94%}' +
    '@keyframes gachaStickJump58{0%,100%{transform:translateY(0) rotate(var(--r,0deg))}38%{transform:translateY(-11px) rotate(var(--r,0deg))}66%{transform:translateY(2px) rotate(var(--r,0deg))}84%{transform:translateY(-6px) rotate(var(--r,0deg))}}' +
    '.gacha-stick-jump58{animation:gachaStickJump58.62s cubic-bezier(.36,.07,.19,.97) 2}' +
    '@keyframes gachaStickRise58{0%{transform:translateY(52px) scale(.97);opacity:0}24%{opacity:1}64%{transform:translateY(-66px) scale(1.01)}84%{transform:translateY(-58px)}100%{transform:translateY(-62px);opacity:1}}' +
    '.gacha-stick-rise58{animation:gachaStickRise58 1.3s cubic-bezier(.22,1,.36,1) both}' +
    '@keyframes gachaHalo58{0%{transform:scale(.5);opacity:0}36%{opacity:1}100%{transform:scale(1.22);opacity:.8}}' +
    '.gacha-halo58{animation:gachaHalo58 1.3s cubic-bezier(.22,1,.36,1) both}' +
    '@keyframes gachaRing58{0%{transform:scale(.35);opacity:.9}100%{transform:scale(1.5);opacity:0}}' +
    '.gacha-ring58{animation:gachaRing58 1.25s cubic-bezier(.22,1,.36,1) both}' +
    '@keyframes gachaBeam58{0%{opacity:0;transform:scaleY(.25)}42%{opacity:.9}100%{opacity:0;transform:scaleY(1)}}' +
    '.gacha-beam58{animation:gachaBeam58 1.3s ease-out both;transform-origin:50% 100%}' +
    '@keyframes gachaSpark58{0%{transform:translateY(8px) scale(.5) rotate(0deg);opacity:0}42%{opacity:1}100%{transform:translateY(-20px) scale(1.15) rotate(40deg);opacity:0}}' +
    '.gacha-spark58{animation:gachaSpark58 1.45s ease-out both}' +
    /* 6 副API底部日志进度条 */
    '@keyframes gachaApiBar58{0%{transform:translateX(-110%)}100%{transform:translateX(320%)}}' +
    '.gacha-api-bar58{animation:gachaApiBar58 1.15s cubic-bezier(.45,0,.55,1) infinite}' +
    '@media (prefers-reduced-motion:reduce){.gacha-tube-rock58,.gacha-stick-jump58,.gacha-stick-rise58,.gacha-halo58,.gacha-ring58,.gacha-beam58,.gacha-spark58,.gacha-api-bar58{animation:none!important}}';
    hostDoc.head.appendChild(el);
    return el;
    }
    try { ensureV58Style(); } catch (e) {}
    setInterval(function () { try { ensureV58Style(); } catch (e) {} }, 4000);

'''
V58 += r'''
    /* ---- 2 摇签筒配套当前主题（占卜配色）+ 高级摇签 ---- */
    function tubeColors58() {
    var c = fortuneColors();
    var dark = ['night', 'tarotnight', 'pwall', 'twitterdark'].indexOf(beautyPartValue('fortune')) >= 0;
    return { c: c, dark: dark, body: 'linear-gradient(100deg,' + c.card + ' 0%,' + c.bg + ' 55%,' + c.card + ' 100%)',
    rim: c.gold, ink: c.ink, sub: c.sub, line: c.line,
    stick: dark ? 'linear-gradient(180deg,#fffaf0,#e9dcc0)' : 'linear-gradient(180deg,#ffffff,#f3e6cf)',
    stickInk: '#4a3a1e', glow: dark ? 'rgba(255,232,170,.5)' : 'rgba(255,224,170,.45)' };
    }
    function stickTubeHtml() {
    ensureV58Style();
    var t = tubeColors58(), c = t.c;
    var sticks = '';
    for (var i = 0; i < 15; i++) {
    var x = 40 + i * 8.8, hgt = 84 + ((i * 37) % 40), rot = (i - 7) * 1.6;
    sticks += '<div class="' + (fortuneShaking ? 'gacha-stick-jump58' : '') + '" style="--r:' + rot + 'deg;position:absolute;left:' + x + 'px;bottom:132px;width:5px;height:' + hgt + 'px;border-radius:3px 3px 1px 1px;background:' + t.stick + ';border:1px solid ' + t.rim + ';transform:rotate(' + rot + 'deg);transform-origin:50% 100%;animation-delay:' + (i * 45) + 'ms;box-shadow:1px 0 3px rgba(60,40,10,.18);"><span style="position:absolute;left:50%;top:3px;margin-left:-1.5px;width:3px;height:3px;border-radius:50%;background:' + t.rim + ';"></span></div>';
    }
    var pulled = '';
    if (fortuneShaking || fortuneResult) {
    var zh = fortuneResult ? fortuneResult.card.zh : '✦';
    pulled = '<div class="gacha-beam58" style="position:absolute;left:50%;bottom:150px;margin-left:-26px;width:52px;height:158px;background:linear-gradient(180deg,transparent,' + t.glow + ');clip-path:polygon(38% 0,62% 0,100% 100%,0 100%);z-index:3;pointer-events:none;"></div>' +
    '<div class="gacha-halo58" style="position:absolute;left:50%;bottom:198px;margin-left:-64px;width:128px;height:128px;border-radius:50%;background:radial-gradient(circle,' + t.glow + ',transparent 70%);z-index:4;pointer-events:none;"></div>' +
    '<div class="gacha-ring58" style="position:absolute;left:50%;bottom:206px;margin-left:-52px;width:104px;height:104px;border-radius:50%;border:1.5px solid ' + t.rim + ';z-index:4;pointer-events:none;"></div>' +
    '<span class="gacha-spark58" style="position:absolute;left:34px;bottom:252px;color:' + t.rim + ';font-size:14px;z-index:6;">✦</span>' +
    '<span class="gacha-spark58" style="position:absolute;right:36px;bottom:276px;color:' + t.rim + ';font-size:11px;z-index:6;animation-delay:.22s;">✦</span>' +
    '<span class="gacha-spark58" style="position:absolute;right:58px;bottom:218px;color:' + t.rim + ';font-size:10px;z-index:6;animation-delay:.45s;">✦</span>' +
    '<span class="gacha-spark58" style="position:absolute;left:56px;bottom:292px;color:' + t.rim + ';font-size:9px;z-index:6;animation-delay:.65s;">✦</span>' +
    '<div class="gacha-stick-rise58" data-stick-pull="v55" data-stick-pull-v57="1" data-stick-pull-v58="1" style="position:absolute;left:50%;bottom:116px;margin-left:-19px;width:38px;height:188px;border-radius:19px 19px 7px 7px;background:' + t.stick + ';border:1.5px solid ' + t.rim + ';box-shadow:0 14px 30px rgba(60,40,10,.28),inset 0 0 0 3px rgba(255,255,255,.55);z-index:5;display:flex;flex-direction:column;align-items:center;padding-top:12px;box-sizing:border-box;color:' + t.stickInk + ';">' +
    '<span style="width:18px;height:18px;border:1.5px solid ' + t.rim + ';border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:10px;color:' + t.rim + ';">✦</span>' +
    '<span style="writing-mode:vertical-rl;font-size:17px;font-weight:900;letter-spacing:7px;margin-top:10px;">' + esc(zh) + '</span>' +
    '<span style="margin-top:auto;margin-bottom:11px;font-size:10px;color:' + t.rim + ';letter-spacing:2px;">☾ ✦</span></div>';
    }
    return '<div id="gacha-stick-tube" data-tube="v52" data-tube-v54="1" data-tube-v55="1" data-tube-v57="cream" data-tube-v58="themed" data-tube-theme="' + esc(beautyPartValue('fortune')) + '" class="' + (fortuneShaking ? 'gacha-tube-shaking gacha-tube-rock58' : '') + '" onclick="window.__gachaShakeStick()" style="position:relative;width:206px;height:308px;margin:2px auto 0;cursor:pointer;overflow:visible;" title="点签筒摇一签">' +
    '<div style="position:absolute;left:50%;bottom:158px;margin-left:-90px;width:180px;height:150px;border-radius:50%;background:radial-gradient(circle,' + t.glow + ',transparent 68%);"></div>' +
    sticks + pulled +
    '<div style="position:absolute;left:26px;right:26px;bottom:16px;height:146px;clip-path:polygon(1% 0,99% 0,93% 100%,7% 100%);border-radius:0 0 24px 24px;background:' + t.body + ';border:1.5px solid ' + t.rim + ';box-shadow:inset 0 0 0 4px ' + c.bg + ',inset 0 0 0 5.5px ' + t.line + ',0 16px 30px rgba(40,25,10,.22);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:7px;box-sizing:border-box;">' +
    '<span style="position:absolute;left:16px;top:24px;color:' + t.rim + ';font-size:9px;">✦</span><span style="position:absolute;right:18px;top:36px;color:' + t.rim + ';font-size:8px;">✦</span><span style="position:absolute;left:24px;bottom:28px;color:' + t.rim + ';font-size:8px;">✦</span><span style="position:absolute;right:24px;bottom:22px;color:' + t.rim + ';font-size:9px;">✦</span>' +
    '<div style="font-size:11px;letter-spacing:6px;color:' + t.rim + ';text-indent:6px;">☾ ✦ ☽</div>' +
    '<div style="font-size:23px;font-weight:900;letter-spacing:11px;color:' + t.ink + ';text-indent:11px;font-family:Georgia,\'Noto Serif SC\',serif;">摇签筒</div>' +
    '<div style="width:56px;border-top:1.5px solid ' + t.rim + ';"></div>' +
    '<div style="font-size:10px;letter-spacing:5px;color:' + t.sub + ';text-indent:5px;">FORTUNE</div></div>' +
    '<div style="position:absolute;left:20px;right:20px;bottom:146px;height:20px;border-radius:50%;background:radial-gradient(50% 50% at 50% 50%,rgba(60,40,10,.38),' + t.line + ' 62%,transparent 78%);border:2px solid ' + t.rim + ';box-shadow:0 0 0 3px ' + c.bg + ',0 0 0 4.5px ' + t.rim + ';"></div>' +
    '<div style="position:absolute;left:50%;bottom:4px;transform:translateX(-50%);width:140px;height:12px;border-radius:50%;background:radial-gradient(50% 50% at 50% 50%,rgba(60,40,10,.32),transparent 70%);"></div></div>';
    }
    function longStickHtml(f, c) {
    ensureV58Style();
    var t = tubeColors58();
    var keys = String(f.card.keys || '').replace(/[·、\s]+/g, ' · ');
    return '<div class="gacha-long-stick" data-long-stick="v55" data-long-stick-v57="1" data-long-stick-v58="themed" style="flex:0 0 56px;width:56px;box-sizing:border-box;min-height:220px;background:' + t.stick + ';border:1.5px solid ' + t.rim + ';border-radius:28px 28px 10px 10px;box-shadow:0 12px 26px rgba(60,40,10,.22),inset 0 0 0 3px rgba(255,255,255,.55);display:flex;flex-direction:column;align-items:center;padding:14px 4px 12px;color:' + t.stickInk + ';">' +
    '<span style="width:19px;height:19px;border:1.5px solid ' + t.rim + ';border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:10px;color:' + t.rim + ';">✦</span>' +
    '<div style="writing-mode:vertical-rl;font-size:19px;font-weight:900;letter-spacing:5px;margin-top:11px;">' + esc(f.card.zh) + '</div>' +
    '<div style="width:18px;border-top:1px dashed ' + t.rim + ';margin:11px 0;"></div>' +
    '<div style="writing-mode:vertical-rl;font-size:12px;letter-spacing:3px;color:#7a6238;font-weight:700;">' + esc(keys) + '</div>' +
    '<div style="margin-top:auto;color:' + t.rim + ';font-size:11px;letter-spacing:2px;">☾ ✦</div></div>';
    }
    /* ---- 2 塔罗参考图样式：奶油牌面 + 深蓝线条 + 罗马数字 + 场景线描 ---- */
    var TAROT_INK58 = '#1e3a5f';
    function tarotScene58(card) {
    var ink = TAROT_INK58;
    var s = 'fill:none;stroke:' + ink + ';stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round;';
    var suit = /圣杯/.test(card.zh) ? 'cup' : /宝剑/.test(card.zh) ? 'sword' : /权杖/.test(card.zh) ? 'wand' : /星币/.test(card.zh) ? 'coin' : '';
    var numMap = { '一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9, '十': 10 };
    var num = 0;
    Object.keys(numMap).forEach(function (k) { if (card.zh.indexOf(k) >= 0) num = numMap[k]; });
    if (/侍从|骑士|王后|国王/.test(card.zh)) num = 1;
    function pip(x, y, sc) {
    sc = sc || 1;
    if (suit === 'cup') return '<g transform="translate(' + x + ',' + y + ') scale(' + sc + ')"><path style="' + s + '" d="M-7,-8 L7,-8 C7,0 4,4 0,4 C-4,4 -7,0 -7,-8 Z"/><path style="' + s + '" d="M0,4 L0,9 M-5,11 L5,11"/></g>';
    if (suit === 'sword') return '<g transform="translate(' + x + ',' + y + ') scale(' + sc + ')"><path style="' + s + '" d="M0,-13 L2.6,-6 L1,7 L-1,7 L-2.6,-6 Z"/><path style="' + s + '" d="M-6,9 L6,9 M0,9 L0,13"/></g>';
    if (suit === 'wand') return '<g transform="translate(' + x + ',' + y + ') scale(' + sc + ') rotate(14)"><path style="' + s + '" d="M0,-13 L0,12"/><path style="' + s + '" d="M0,-8 C-6,-10 -7,-15 -5,-18 C-1,-16 0,-12 0,-8 M0,-3 C6,-5 7,-10 5,-13 C1,-11 0,-7 0,-3"/></g>';
    return '<g transform="translate(' + x + ',' + y + ') scale(' + sc + ')"><circle style="' + s + '" r="8"/><path style="' + s + '" d="M0,-5 L1.6,-1.6 L5,-1.6 L2.4,.8 L3.2,4.4 L0,2.2 L-3.2,4.4 L-2.4,.8 L-5,-1.6 L-1.6,-1.6 Z"/></g>';
    }
    var inner = '';
    if (suit) {
    var pos = [[50, 30], [32, 48], [68, 48], [50, 62], [28, 76], [72, 76], [50, 88], [32, 100], [68, 100], [50, 112]];
    var n = Math.max(1, Math.min(10, num || 1));
    if (n === 1) inner = pip(50, 62, 2.1);
    else for (var i = 0; i < n; i++) inner += pip(pos[i][0], pos[i][1], .92);
    inner += '<path style="' + s + '" d="M14,122 C28,114 40,126 50,120 C60,114 72,126 86,120"/>';
    } else {
    var scenes = {
    '愚者': '<circle style="' + s + '" cx="72" cy="30" r="10"/><path style="' + s + '" d="M72,12 L72,16 M72,44 L72,48 M54,30 L58,30 M86,30 L90,30 M18,112 L46,84 L60,98 L82,76 L88,112"/><path style="' + s + '" d="M38,88 L38,66 M38,66 L52,60 M52,60 L56,70 L44,74 Z"/><circle style="' + s + '" cx="38" cy="58" r="5"/>',
    '魔术师': '<path style="' + s + '" d="M50,26 C38,14 24,26 36,34 C46,40 54,40 64,34 C76,26 62,14 50,26 Z"/><path style="' + s + '" d="M22,104 L78,104 M28,104 L28,116 M72,104 L72,116"/><circle style="' + s + '" cx="50" cy="58" r="7"/><path style="' + s + '" d="M50,65 L50,92 M50,72 L32,58 M50,72 L68,50 M68,50 L76,38"/>',
    '女祭司': '<path style="' + s + '" d="M30,118 L30,34 M70,118 L70,34 M22,34 L78,34"/><path style="' + s + '" d="M58,52 A14,14 0 1,0 58,84 A17,17 0 1,1 58,52 Z"/><path style="' + s + '" d="M38,104 L62,104 L62,116 L38,116 Z M44,104 L44,116 M56,104 L56,116"/>',
    '皇后': '<path style="' + s + '" d="M34,44 L40,28 L48,40 L56,26 L62,44 Z"/><circle style="' + s + '" cx="48" cy="58" r="8"/><path style="' + s + '" d="M34,116 C36,88 42,72 48,66 C54,72 60,88 62,116 M24,116 C34,108 62,108 76,116"/><path style="' + s + '" d="M72,86 C66,76 76,68 80,78 C84,68 94,76 88,86 C84,92 76,92 72,86 Z"/>',
    '皇帝': '<path style="' + s + '" d="M30,40 L36,24 L44,36 L52,22 L58,40 Z"/><circle style="' + s + '" cx="44" cy="54" r="8"/><path style="' + s + '" d="M28,118 L32,74 L56,74 L60,118 M24,74 L64,74 M70,60 L70,104 M64,72 L76,72"/><path style="' + s + '" d="M14,118 L30,96 L42,110 L58,92 L72,118"/>',
    '教皇': '<path style="' + s + '" d="M50,18 L50,58 M38,30 L62,30 M42,42 L58,42"/><circle style="' + s + '" cx="50" cy="70" r="8"/><path style="' + s + '" d="M32,118 C34,94 42,80 50,78 C58,80 66,94 68,118 M26,118 L74,118"/>',
    '恋人': '<path style="' + s + '" d="M50,96 C28,76 22,58 32,48 C41,39 50,46 50,54 C50,46 59,39 68,48 C78,58 72,76 50,96 Z"/><circle style="' + s + '" cx="50" cy="30" r="9"/><path style="' + s + '" d="M50,14 L50,18 M34,30 L38,30 M62,30 L66,30 M20,116 C34,108 66,108 80,116"/>',
    '战车': '<path style="' + s + '" d="M26,84 L74,84 L68,104 L32,104 Z"/><circle style="' + s + '" cx="36" cy="112" r="7"/><circle style="' + s + '" cx="64" cy="112" r="7"/><circle style="' + s + '" cx="50" cy="52" r="8"/><path style="' + s + '" d="M38,84 L42,62 L58,62 L62,84 M50,30 L50,42 M40,36 L60,36"/>',
    '力量': '<circle style="' + s + '" cx="38" cy="46" r="9"/><path style="' + s + '" d="M38,55 C34,76 36,96 40,114 M38,66 L58,58"/><path style="' + s + '" d="M58,58 C70,50 84,58 84,74 C84,92 72,102 60,98 L58,114 M84,74 L96,68 M66,66 C62,60 70,54 74,60"/><path style="' + s + '" d="M30,26 C40,16 56,16 62,26 C52,34 38,34 30,26 Z"/>',
    '隐士': '<path style="' + s + '" d="M58,34 L58,58 M48,58 L68,58 L64,84 L52,84 Z M52,84 L64,84"/><path style="' + s + '" d="M58,64 L58,78 M52,71 L64,71"/><circle style="' + s + '" cx="36" cy="56" r="8"/><path style="' + s + '" d="M36,64 C32,86 32,102 36,118 M36,76 L52,68 M20,118 L84,118"/>',
    '命运之轮': '<circle style="' + s + '" cx="50" cy="66" r="34"/><circle style="' + s + '" cx="50" cy="66" r="10"/><path style="' + s + '" d="M50,32 L50,56 M50,76 L50,100 M16,66 L40,66 M60,66 L84,66 M26,42 L43,59 M57,73 L74,90 M74,42 L57,59 M43,73 L26,90"/>',
    '正义': '<path style="' + s + '" d="M50,22 L50,104 M28,36 L72,36"/><path style="' + s + '" d="M28,36 L18,58 L38,58 Z M72,36 L62,58 L82,58 Z M18,58 A10,6 0 0,0 38,58 M62,58 A10,6 0 0,0 82,58"/><path style="' + s + '" d="M38,114 L62,114 M44,104 L56,104"/>',
    '倒吊人': '<path style="' + s + '" d="M24,30 L76,30 M50,30 L50,52"/><circle style="' + s + '" cx="50" cy="102" r="9"/><path style="' + s + '" d="M50,52 L50,93 M50,66 L34,84 M50,66 L66,84 M50,52 L38,38"/>',
    '死神': '<path style="' + s + '" d="M64,22 C44,34 36,58 40,84 L58,78 C52,58 56,40 70,30 Z"/><path style="' + s + '" d="M40,84 L34,112 M58,78 L66,104"/><circle style="' + s + '" cx="30" cy="44" r="8"/><path style="' + s + '" d="M16,118 C32,110 68,110 84,118"/>',
    '节制': '<path style="' + s + '" d="M30,44 L44,44 C44,56 40,62 37,62 C34,62 30,56 30,44 Z M37,62 L37,72 M30,76 L44,76"/><path style="' + s + '" d="M56,74 L70,74 C70,86 66,92 63,92 C60,92 56,86 56,74 Z M63,92 L63,102 M56,106 L70,106"/><path style="' + s + '" d="M40,52 C50,60 54,66 60,80"/>',
    '恶魔': '<path style="' + s + '" d="M36,44 C28,30 34,20 44,28 M64,44 C72,30 66,20 56,28"/><circle style="' + s + '" cx="50" cy="54" r="11"/><path style="' + s + '" d="M50,65 L50,96 M50,76 L30,88 M50,76 L70,88 M50,96 L38,116 M50,96 L62,116"/>',
    '高塔': '<path style="' + s + '" d="M38,118 L42,44 L58,44 L62,118 M38,44 L62,44 M44,44 L44,32 L56,32 L56,44"/><path style="' + s + '" d="M66,18 L52,42 L62,42 L46,68"/><path style="' + s + '" d="M46,74 L54,74 L54,86 L46,86 Z"/>',
    '星星': '<path style="' + s + '" d="M50,18 L55,38 L76,38 L59,50 L65,70 L50,58 L35,70 L41,50 L24,38 L45,38 Z"/><path style="' + s + '" d="M16,104 C30,94 42,112 54,102 C66,92 76,108 88,100 M22,118 C36,110 64,110 80,118"/>',
    '月亮': '<path style="' + s + '" d="M62,24 A30,30 0 1,0 62,96 A38,38 0 1,1 62,24 Z"/><path style="' + s + '" d="M72,44 L74,52 L82,52 L76,57 L78,65 L72,60 L66,65 L68,57 L62,52 L70,52 Z"/><path style="' + s + '" d="M16,114 C30,106 70,106 84,114"/>',
    '太阳': '<circle style="' + s + '" cx="50" cy="58" r="20"/><path style="' + s + '" d="M50,24 L50,32 M50,84 L50,92 M16,58 L24,58 M76,58 L84,58 M26,34 L32,40 M68,76 L74,82 M74,34 L68,40 M32,76 L26,82"/><path style="' + s + '" d="M42,54 L42,56 M58,54 L58,56 M42,66 C46,70 54,70 58,66"/><path style="' + s + '" d="M18,114 C34,106 66,106 82,114"/>',
    '审判': '<path style="' + s + '" d="M28,44 L64,30 L64,58 L28,52 Z M64,30 L76,22 L76,66 L64,58"/><path style="' + s + '" d="M36,52 L36,72"/><path style="' + s + '" d="M22,112 L78,112 M30,112 L34,92 L66,92 L70,112"/>',
    '世界': '<circle style="' + s + '" cx="50" cy="64" r="36"/><path style="' + s + '" d="M50,28 C36,44 36,84 50,100 C64,84 64,44 50,28 M14,64 C30,52 70,52 86,64"/><path style="' + s + '" d="M38,118 C46,110 54,110 62,118"/>'
    };
    inner = scenes[card.zh] || '<circle style="' + s + '" cx="50" cy="52" r="22"/><path style="' + s + '" d="M50,20 L50,28 M50,76 L50,84 M18,52 L26,52 M74,52 L82,52"/><path style="' + s + '" d="M22,112 C36,102 64,102 78,112"/>';
    }
    return '<svg viewBox="0 0 100 130" style="width:100%;height:100%;display:block;" aria-hidden="true">' + inner + '</svg>';
    }
    function tarotRoman58(card) {
    var major = { '愚者': '0', '魔术师': 'I', '女祭司': 'II', '皇后': 'III', '皇帝': 'IV', '教皇': 'V', '恋人': 'VI', '战车': 'VII', '力量': 'VIII', '隐士': 'IX', '命运之轮': 'X', '正义': 'XI', '倒吊人': 'XII', '死神': 'XIII', '节制': 'XIV', '恶魔': 'XV', '高塔': 'XVI', '星星': 'XVII', '月亮': 'XVIII', '太阳': 'XIX', '审判': 'XX', '世界': 'XXI' };
    if (major[card.zh]) return major[card.zh];
    var m = { '一': 'I', '二': 'II', '三': 'III', '四': 'IV', '五': 'V', '六': 'VI', '七': 'VII', '八': 'VIII', '九': 'IX', '十': 'X', '侍从': 'XI', '骑士': 'XII', '王后': 'XIII', '国王': 'XIV' };
    var out = '';
    Object.keys(m).forEach(function (k) { if (card.zh.indexOf(k) >= 0) out = m[k]; });
    return out || '✦';
    }
    function tarotFrontHtml(card, c) {
    ensureV58Style();
    var ink = TAROT_INK58;
    var suit = /圣杯/.test(card.zh) ? '圣杯 · 水' : /宝剑/.test(card.zh) ? '宝剑 · 风' : /权杖/.test(card.zh) ? '权杖 · 火' : /星币/.test(card.zh) ? '星币 · 土' : '大阿卡纳';
    var keys = String(card.keys || '').split(/[·、\s]+/).filter(Boolean).slice(0, 3).join(' · ');
    return '<div data-tarot="v54-front" data-tarot-v55="front" data-tarot-v57="front" data-tarot-v58="lineart" class="gacha-tarot-front2 gacha-tarot-art" style="position:relative;width:100%;height:100%;border-radius:12px;overflow:hidden;background:linear-gradient(175deg,#fbf3df,#f4e8cd);border:1.5px solid ' + ink + ';box-shadow:inset 0 0 0 4px #fbf3df,inset 0 0 0 5.5px ' + ink + ';color:' + ink + ';display:flex;flex-direction:column;align-items:center;padding:10px 9px 9px;box-sizing:border-box;font-family:Georgia,\'Noto Serif SC\',serif;">' +
    '<div style="font-size:13px;letter-spacing:3px;font-weight:900;">' + tarotRoman58(card) + ' ·</div>' +
    '<div style="width:34px;border-top:1.2px solid ' + ink + ';margin:4px 0 2px;"></div>' +
    '<div style="flex:1;min-height:0;width:100%;max-width:118px;">' + tarotScene58(card) + '</div>' +
    '<div style="font-size:9.5px;letter-spacing:3px;font-weight:800;">' + suit + '</div>' +
    '<div style="font-size:17px;font-weight:900;letter-spacing:3px;white-space:nowrap;margin-top:2px;">' + esc(card.zh) + '</div>' +
    '<div style="font-size:7.5px;letter-spacing:1.5px;text-align:center;line-height:1.35;opacity:.85;">' + esc(card.en || '') + '</div>' +
    '<div style="text-align:center;font-size:10px;font-weight:800;line-height:1.6;margin-top:auto;border-top:1px solid ' + ink + ';padding-top:5px;width:88%;">' + esc(keys) + '</div></div>';
    }
    function tarotBackHtml(c) {
    ensureV58Style();
    var ink = '#e9dfc4';
    return '<div data-tarot="v54-back" data-tarot-v55="back" data-tarot-v57="back" data-tarot-v58="lineart" class="gacha-tarot-back" style="position:relative;width:100%;height:100%;border-radius:12px;overflow:hidden;background:linear-gradient(170deg,#22406b,#16294a);border:1.5px solid ' + ink + ';box-shadow:inset 0 0 0 4px #1b3358,inset 0 0 0 5.5px ' + ink + ';color:' + ink + ';display:flex;flex-direction:column;align-items:center;justify-content:center;gap:9px;font-family:Georgia,serif;box-sizing:border-box;padding:10px;">' +
    '<div style="font-size:10px;letter-spacing:4px;">☾ ○ ◐ ● ◑ ○ ☽</div>' +
    '<svg viewBox="0 0 100 100" style="width:64px;height:64px;display:block;" aria-hidden="true"><circle cx="50" cy="50" r="40" style="fill:none;stroke:' + ink + ';stroke-width:1.6;"/><path d="M62,26 A28,28 0 1,0 62,74 A34,34 0 1,1 62,26 Z" style="fill:none;stroke:' + ink + ';stroke-width:1.6;stroke-linejoin:round;"/><path d="M70,34 L72,42 L80,42 L74,47 L76,55 L70,50 L64,55 L66,47 L60,42 L68,42 Z" style="fill:none;stroke:' + ink + ';stroke-width:1.4;stroke-linejoin:round;"/></svg>' +
    '<div style="font-size:12px;letter-spacing:6px;">☾ ✦ ☽</div>' +
    '<div style="width:54px;border-top:1px solid ' + ink + ';"></div>' +
    '<div style="font-size:10px;letter-spacing:4px;">FORTUNE</div></div>';
    }
    /* ---- 5 标签改后玩后感对应位置自动改 ---- */
    function reviewTagsRow58(big, small) {
    var tags = (big ? [big] : []).concat(small || []);
    if (!tags.length) return '<div data-review-tags="v58" style="margin-top:10px;font-size:12.5px;opacity:.85;">标签：还没分类，去复核标签里加上，这里会自动跟上</div>';
    return '<div data-review-tags="v58" style="margin-top:10px;display:flex;flex-wrap:wrap;gap:6px;align-items:center;"><span style="font-size:12px;font-weight:900;letter-spacing:2px;opacity:.85;">标签</span>' +
    tags.slice(0, 8).map(function (t, i) {
    return '<span style="display:inline-block;border:1.5px solid var(--g-accent);color:var(--g-accent);border-radius:999px;padding:2px 11px;font-size:12px;font-weight:900;' + (i === 0 && big ? 'background:var(--g-accent);color:#fff;' : '') + '">' + esc(t) + '</span>';
    }).join('') + '</div>';
    }
    function syncReviewTags58(id) {
    try {
    var sum = state.summaries[id];
    if (sum && sum.tags) {
    sum.keywords = sum.tags.filter(function (t) { return BIG_CATS.indexOf(t) < 0; }).slice(0, 4);
    saveState();
    }
    openPanel();
    } catch (e) {}
    }
    ['__gachaToggleTag', '__gachaAddTag', '__gachaDelTag', '__gachaSetBigCat'].forEach(function (name) {
    var orig = hostWindow[name];
    if (typeof orig !== 'function' || orig.__v58) return;
    var wrapped = function () { var r = orig.apply(null, arguments); if (detailCard) syncReviewTags58(detailCard.id); return r; };
    wrapped.__v58 = true;
    hostWindow[name] = wrapped;
    });
    (function () {
    var orig = hostWindow.__gachaManualTag;
    if (typeof orig !== 'function' || orig.__v58) return;
    var wrapped = function (id, tag) { var r = orig(id, tag); syncReviewTags58(id); return r; };
    wrapped.__v58 = true;
    hostWindow.__gachaManualTag = wrapped;
    })();
'''
V58 += r'''
    /* ---- 4 解签改具体：禁段子禁空话，必须绕回配卡 ---- */
    FORTUNE_AI_SYSTEM53 = '你是一位认真具体的解签师傅，只根据给你的牌面/卦象/问题/今日宜忌/命运配卡信息解签，不许编造没给的信息。' +
    '语气平实认真，禁止搞笑、禁止段子、禁止网络梗、禁止卖萌、禁止空话套话（把握机会、保持积极、顺其自然、一切都会好、相信命运、珍惜当下都不许说），禁止只复述牌面。' +
    '必须点名命运配卡名字，引用至少两个配卡标签或一句人设细节，说明为什么今天适合玩这张而不是随便哪张。' +
    '按五段输出，每段一行小标题：一句话定调+一句具体原因；点名卡名+结合标签人设说清今天开什么剧情；信息里有星座就结合说，没有就写「卡里没写星座，按性格走」不许编；今天往靠近/拉扯/治愈/试探哪个方向走+一个具体动作；第一幕具体场景（时间地点人物状态）+一句可直接复制发送的开场白，结尾留钩子等对方接话。' +
    '没有配卡时改成结合牌面说今天适合什么题材的卡，并给开场白示例，不许编卡名。全文中文（卡名是英文除外），320字以内，不做医疗法律投资断言。';
    function fortuneScene58(tags) {
    var t = (tags || []).join(' ');
    if (/校园|师生|青梅/.test(t)) return '放学后的空教室，夕阳落在课桌上，他还没走';
    if (/职场|豪门|契约/.test(t)) return '深夜的办公室只剩一盏台灯，他把文件推到你面前';
    if (/古风|宫廷|江湖|仙侠|武侠/.test(t)) return '雨夜的长廊尽头，他撑着伞站在灯下等你';
    if (/末世|科幻|星际|异能/.test(t)) return '警报刚停的走廊里，他靠着墙喘气，看见你走近';
    if (/娱乐圈/.test(t)) return '后台化妆间，他刚卸完妆，镜子里先看见了你';
    if (/追妻|破镜|酸涩|虐恋/.test(t)) return '久别重逢的雨天，他在街对面站了很久才走过来';
    if (/病娇|强制/.test(t)) return '你刚推开门，他已经坐在你常坐的位置上等你';
    if (/甜宠|日常/.test(t)) return '周末的厨房飘着香味，他系着围裙回头看你';
    return '夜里十一点的窗边，他发来一条只写了你名字的消息';
    }
    function localFortuneFallback53(kind) {
    var tf = todayFortune();
    var card = null, matched = null, what = '';
    if (kind === 'shake' && fortuneResult) { card = fortuneResult.card; matched = fortuneResult.matched; what = '得签';}
    else if (kind === 'ask' && askResult) { card = askResult.card; matched = askResult.matched; what = '问事得签';}
    else if (kind === 'tarot' && tarotDraw) { card = tarotDraw[2]; matched = tarotDraw.matched; what = '未来牌';}
    else if (kind === 'gua' && guaResult) { matched = guaResult.matched; what = '卦象';}
    else { card = tf.card; what = '今日守护牌';}
    var sum = matched? (state.summaries[matched.id] || {}): {};
    var tags = (sum.tags || []).filter(function (t) { return BIG_CATS.indexOf(t) < 0;}).slice(0, 3);
    var ess = String(sum.essence || '').replace(/\s+/g, ' ').slice(0, 60);
    var sign = kind === 'gua' && guaResult? guaResult.hex.sign: (card? card.sign: '');
    var keys = card? card.keys: '';
    var name = matched? matched.name: '';
    var lines = [];
    lines.push('' + what + (card? '「' + card.zh + '」': '「' + guaResult.hex.name + '」') + (keys? '（' + keys + '）': '') + '：' + sign + ' 今日宜' + tf.yi.join('、') + '，忌' + tf.ji.join('、') + '，按宜的方向开局最顺。');
    if (matched) {
    lines.push('就玩「' + name + '」' + (tags.length? '，它身上有' + tags.join('、') + '这些标签': '') + (ess? '，人设是「' + ess + '」': '') + '，和这支签的走向正对得上，今天开它比随便抽一张更容易入戏。');
    lines.push('今天往靠近走：先用一个小动作试探他的反应，他接住了再往前推一格，不要一上来就把话说满。');
    lines.push('第一幕：' + fortuneScene58(tags) + '。可直接复制：「' + name + '，我等你很久了——今天这场，你打算怎么收尾？」说完停住，等他接话。');
    } else {
    lines.push('今天适合开' + (keys? '带「' + keys.split(/[·、\s]+/)[0] + '」气质': '顺眼') + '的卡，先抽一张再回来解签会更准。');
    lines.push('第一幕：' + fortuneScene58([]) + '。可直接复制：「我等你很久了——今天这场，你打算怎么收尾？」');
    }
    return lines.join('\n');
    }
    function runFortuneAi53(kind, done) {
    if (!state.api.baseUrl ||!state.api.model) { done(localFortuneFallback53(kind) + '\n（还没配副 API，这是本地解签；设置页配了能解得更细。）'); return;}
    askApi(FORTUNE_AI_SYSTEM53, fortuneAiContext53(kind), function (text, err) {
    if (text && text.trim()) done(text.trim());
    else done(localFortuneFallback53(kind) + '\n（副 API 没回：' + (err || '检查设置') + '，已用本地解签兜底。）');
    }, { label: '解签', maxTokens: 900, temperature: 0.7, noThink: true});
    }
'''
V58 += r'''
    /* ---- 6 所有副API调用：底部日志窗口 + 进度/成功可见 ----
       askApi 是唯一入口（想梗/开场白/解签/分类/提炼/AI选池/测试连接全走它），
       每次开始都自动在底部弹出窗口，发送中进度条+秒数，成功/失败明确，分类显示百分比。 */
    var apiLogCollapsed58 = false, apiLogAutoTimer58 = null;
    function apiLogStart54(label, summary) {
    var e = { label: label, model: state.api.model || '(没填模型)', t0: Date.now(), status: 'sending', detail: '', summary: summary || '' };
    apiLog54.unshift(e); apiLog54 = apiLog54.slice(0, 30);
    apiLogHidden54 = false; apiLogCollapsed58 = false; apiLogExpanded56 = true; apiLogForce57 = true; apiLogSig56 = '';
    if (apiLogAutoTimer58) { clearTimeout(apiLogAutoTimer58); apiLogAutoTimer58 = null; }
    renderApiLog54();
    if (!apiLogTimer54) apiLogTimer54 = setInterval(function () {
    if (apiLog54.some(function (x) { return x.status === 'sending'; })) renderApiLog54();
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
    if (!apiLog54.some(function (x) { return x.status === 'sending'; })) {
    if (apiLogAutoTimer58) clearTimeout(apiLogAutoTimer58);
    apiLogAutoTimer58 = setTimeout(function () { apiLogCollapsed58 = true; apiLogSig56 = ''; renderApiLog54(); }, 9000);
    }
    }
    function ensureApiLogBtn58() {
    try {
    var btn = hostDoc.getElementById('gacha-api-log-btn');
    var show = !!hostDoc.getElementById('gacha-modal') || apiLog54.length > 0;
    if (!show) { if (btn) btn.remove(); return; }
    if (!btn) {
    btn = hostDoc.createElement('button');
    btn.id = 'gacha-api-log-btn'; btn.setAttribute('data-no-capture', '1');
    btn.setAttribute('data-api-log-btn', 'v58');
    btn.onclick = function () { hostWindow.__gachaApiLogOpen57(); };
    hostDoc.body.appendChild(btn);
    }
    var latest = apiLog54[0];
    var sending = apiLog54.filter(function (x) { return x.status === 'sending'; }).length;
    var dot = sending ? '⏳' : latest ? (latest.status === 'ok' ? '✓' : '✕') : '✦';
    var label = dot + ' 副API日志' + (sending ? '（发送中 ' + sending + '）' : apiLog54.length ? '（' + apiLog54.length + '）' : '');
    if (btn.textContent !== label) btn.textContent = label;
    btn.style.cssText = 'position:fixed;right:12px;bottom:12px;z-index:2147483645;border:1.5px solid rgba(227,192,127,.9);background:rgba(24,20,38,.94);color:#f6ecd2;border-radius:999px;padding:8px 14px;font-size:12.5px;font-weight:900;box-shadow:0 10px 26px rgba(20,12,40,.4);cursor:pointer;';
    } catch (e) {}
    }
    function apiLogProgress58() {
    if (hostWindow.__gachaClassifying && hostWindow.__gachaClassifyTotal) {
    var pct = Math.round((hostWindow.__gachaClassifyDone || 0) / hostWindow.__gachaClassifyTotal * 100);
    return { pct: pct, text: '分类进度 ' + (hostWindow.__gachaClassifyDone || 0) + '/' + hostWindow.__gachaClassifyTotal + '（' + pct + '%）', color: '#7cc7a5', indeterminate: false };
    }
    var sending = apiLog54.filter(function (x) { return x.status === 'sending'; }).length;
    var latest = apiLog54[0];
    if (sending) return { pct: 0, text: '发送中 ' + sending + ' 个请求，等回复…', color: '#e8b64c', indeterminate: true };
    if (latest && latest.status === 'ok') return { pct: 100, text: '✓ 成功 · ' + latest.label + ' · ' + apiLogSec56(latest) + ' 秒', color: '#57c98d', indeterminate: false };
    if (latest) return { pct: 100, text: '✕ 失败 · ' + latest.label + ' · ' + (latest.detail || ''), color: '#e58a8a', indeterminate: false };
    return { pct: 0, text: '还没有请求', color: '#8a94a6', indeterminate: false };
    }
    function renderApiLog54() {
    try {
    ensureV58Style(); ensureApiLogBtn58();
    var el = hostDoc.getElementById('gacha-api-log');
    if (apiLogHidden54 || apiLogCollapsed58 || (!apiLog54.length && !apiLogForce57)) { if (el) el.remove(); apiLogSig56 = ''; return; }
    if (!el) { el = hostDoc.createElement('div'); el.id = 'gacha-api-log'; el.setAttribute('data-no-capture', '1'); hostDoc.body.appendChild(el); }
    el.setAttribute('data-api-log', 'v58-bottom');
    var prog = apiLogProgress58();
    var sig = apiLogExpanded56 + '|' + prog.text + '|' + apiLog54.slice(0, 8).map(function (e) { return e.label + e.status + (e.detail || ''); }).join('|');
    if (sig === apiLogSig56 && el.innerHTML) {
    var secs = el.querySelectorAll('[data-api-sec]');
    apiLog54.slice(0, 8).forEach(function (e, i) { if (secs[i]) secs[i].textContent = apiLogSec56(e); });
    return;
    }
    apiLogSig56 = sig;
    var okN = apiLog54.filter(function (x) { return x.status === 'ok'; }).length;
    var failN = apiLog54.filter(function (x) { return x.status === 'fail'; }).length;
    var sendN = apiLog54.filter(function (x) { return x.status === 'sending'; }).length;
    var head = '<div style="display:flex;align-items:center;gap:7px;">' +
    '<span style="font-weight:900;flex:none;">副 API 日志</span>' +
    '<span style="flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;opacity:.9;">⏳ ' + sendN + ' · ✓ 成功 ' + okN + ' · ✕ 失败 ' + failN + '</span>' +
    '<button onclick="window.__gachaApiLogToggle()" style="flex:none;background:rgba(255,255,255,.14);color:#fff;border:1px solid rgba(255,255,255,.45);border-radius:999px;padding:3px 11px;font-size:12px;font-weight:900;cursor:pointer;">' + (apiLogExpanded56 ? '收起日志' : '看日志') + '</button>' +
    '<button onclick="window.__gachaApiLogClose()" style="flex:none;background:rgba(255,255,255,.14);color:#fff;border:1px solid rgba(255,255,255,.45);border-radius:999px;padding:3px 11px;font-size:12px;font-weight:900;cursor:pointer;">关闭</button></div>' +
    '<div data-api-progress="v58" style="margin-top:8px;font-size:12.5px;font-weight:800;color:' + prog.color + ';">' + esc(prog.text) + '</div>' +
    '<div style="height:8px;border-radius:99px;background:rgba(255,255,255,.16);margin-top:5px;overflow:hidden;position:relative;">' +
    (prog.indeterminate
    ? '<div class="gacha-api-bar58" style="position:absolute;left:0;top:0;height:100%;width:32%;border-radius:99px;background:' + prog.color + ';"></div>'
    : '<div style="height:100%;width:' + prog.pct + '%;border-radius:99px;background:' + prog.color + ';transition:width .4s;"></div>') +
    '</div>';
    var body = '';
    if (!apiLog54.length) {
    body = '<div style="margin-top:7px;opacity:.88;line-height:1.7;">还没有请求。点想梗/写开场白/解签/分类/AI选池后，这里会显示发送中、进度、模型、已等秒数、成功失败和原因。</div>';
    } else if (apiLogExpanded56) {
    body = '<div style="margin-top:7px;max-height:32vh;overflow-y:auto;">' + apiLog54.slice(0, 8).map(function (e) {
    var ic = e.status === 'sending' ? '⏳ 发送中' : e.status === 'ok' ? '✓ 成功' : '✕ 失败';
    var col = e.status === 'sending' ? '#e8b64c' : e.status === 'ok' ? '#57c98d' : '#e58a8a';
    return '<div style="padding:6px 0;border-top:1px dashed rgba(255,255,255,.22);line-height:1.65;">' +
    '<b style="color:' + col + ';">' + ic + '</b> <b>' + esc(e.label) + '</b> · ' + esc(e.model || '') + ' · <b data-api-sec>' + apiLogSec56(e) + '</b> 秒' +
    (e.summary ? '<div style="opacity:.85;word-break:break-word;">请求：' + esc(e.summary) + '</div>' : '') +
    (e.detail ? '<div style="word-break:break-word;">' + (e.status === 'ok' ? '' : '原因：') + esc(e.detail) + '</div>' : '') + '</div>';
    }).join('') + '</div>';
    }
    el.style.cssText = 'position:fixed;left:50%;transform:translateX(-50%);bottom:56px;z-index:2147483646;width:min(460px,94vw);box-sizing:border-box;background:rgba(24,20,38,.96);color:#f2ecff;border:1.5px solid rgba(227,192,127,.85);border-radius:14px;padding:10px 13px;font-size:13px;box-shadow:0 16px 40px rgba(20,12,40,.45);';
    el.innerHTML = head + body;
    } catch (e) {}
    }
    hostWindow.__gachaApiLogOpen57 = function () {
    apiLogHidden54 = false; apiLogCollapsed58 = false; apiLogForce57 = true; apiLogExpanded56 = true; apiLogSig56 = '';
    renderApiLog54();
    };
    hostWindow.__gachaApiLogToggle = function () { apiLogExpanded56 = !apiLogExpanded56; apiLogSig56 = ''; renderApiLog54(); };
    hostWindow.__gachaApiLogClose = function () {
    apiLogHidden54 = true; apiLogCollapsed58 = true; apiLogForce57 = false; apiLogExpanded56 = false; apiLogSig56 = '';
    if (apiLogTimer54) { clearInterval(apiLogTimer54); apiLogTimer54 = null; }
    if (apiLogAutoTimer58) { clearTimeout(apiLogAutoTimer58); apiLogAutoTimer58 = null; }
    var el = hostDoc.getElementById('gacha-api-log'); if (el) el.remove();
    ensureApiLogBtn58();
    };
    hostWindow.__gachaApiLogHide = hostWindow.__gachaApiLogClose;
    try { ensureV58Style(); ensureApiLogBtn58(); } catch (e) {}
    setInterval(ensureApiLogBtn58, 3000);
    hostWindow.__gachaV58Internals = { ensureV58Style: ensureV58Style, stickTubeHtml: stickTubeHtml, longStickHtml: longStickHtml, tarotFrontHtml: tarotFrontHtml, tarotBackHtml: tarotBackHtml, tarotScene58: tarotScene58, tarotRoman58: tarotRoman58, reviewTagsRow58: reviewTagsRow58, syncReviewTags58: syncReviewTags58, localFortuneFallback53: localFortuneFallback53, apiLogStart54: apiLogStart54, apiLogDone54: apiLogDone54, renderApiLog54: renderApiLog54, apiLogProgress58: apiLogProgress58, state: state };
'''
idx = src.rfind(" console.log('[角色卡抽卡] v' + VERSION")
assert idx > 0
src = src[:idx] + V58 + "\n" + src[idx:]
write('gacha-v3.js', src); write('gacha-main.js', src); write('index.js', src)

# manifest / versions / README
man = json.loads(read('manifest.json')); man['version'] = '8.3.58'
write('manifest.json', json.dumps(man, ensure_ascii=False, indent=2) + '\n')
vj = json.loads(read('versions.json'))
vj['beta'] = '8.3.58'
assert vj['stable'] == '8.3.41'
vj['history'] = [h for h in vj['history'] if h.get('version') != '8.3.58']
for h in vj['history']:
    if h.get('ref') == 'main':
        h['ref'] = 'v' + h['version']
vj['history'].insert(0, {"version": "8.3.58", "date": "2026-12-15", "ref": "main",
"feature": "暗黑对比全修/签筒配套主题/塔罗线描/进度条跟主题/解签具体/玩后感标签同步/副API底部日志进度",
"notes": "加强版：" + CL58.split('：',1)[1]})
write('versions.json', json.dumps(vj, ensure_ascii=False, indent=2) + '\n')
readme = read('README.md')
if '## v8.3.58 更新' not in readme:
    readme = readme.replace('## v8.3.57 更新', '## v8.3.58 更新\n\n' + CL58.split('：',1)[1] + '\n\n## v8.3.57 更新', 1)
write('README.md', readme)

os.makedirs(os.path.join(ROOT, 'backups/v8.3.58'), exist_ok=True)
for f in ['gacha-main.js', 'index.js', 'manifest.json', 'versions.json', 'README.md']:
    shutil.copy(os.path.join(ROOT, f), os.path.join(ROOT, 'backups/v8.3.58', f))
prev = json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.57.json'))
prev['content'] = src
write('酒馆助手脚本-角色卡抽卡v8.3.58.json', json.dumps(prev, ensure_ascii=False, indent=2))
print('v58 source done')

# mock 更新
mk = read('test-env/mock-test.js')
for a, b in [
    ("host.document.getElementById('gacha-overlay').textContent.includes('当前版本 v8.3.57')", "host.document.getElementById('gacha-overlay').textContent.includes('当前版本 v8.3.58')"),
    ("hVer.includes('当前版本 <b>v8.3.57</b>')", "hVer.includes('当前版本 <b>v8.3.58</b>')"),
    ("hVer.includes('用加强版') && hVer.includes('加强版 v8.3.57')", "hVer.includes('用加强版') && hVer.includes('加强版 v8.3.58')"),
    ("FI.channelTarget(FI.FALLBACK_VERSIONS) === '8.3.57'", "FI.channelTarget(FI.FALLBACK_VERSIONS) === '8.3.58'"),
    ("vjson.stable === '8.3.41' && vjson.beta === '8.3.57'", "vjson.stable === '8.3.41' && vjson.beta === '8.3.58'"),
    ('src46.includes("var VERSION=\'8.3.57\'")', 'src46.includes("var VERSION=\'8.3.58\'")'),
    ("'VERSION 8.3.57'", "'VERSION 8.3.58'"),
    ("""assert(h46.includes('data-tube-v57="cream"') && h46.includes('height:308px'), '签筒高筒身高级');""",
    """assert(h46.includes('data-tube-v58="themed"') && h46.includes('height:308px'), '签筒配套主题高筒身');"""),
    ("""assert(tar52.includes('data-tarot-v57="front"') && tar52.includes('V ·') && tar52.includes('♱') && tar52.includes('border-radius:29px 29px'), '教皇拱窗罗马数字');""",
    """assert(tar52.includes('data-tarot-v58="lineart"') && tar52.includes('V ·') && tar52.includes('#1e3a5f') && tar52.includes('<svg'), '教皇奶油牌面深蓝线描罗马数字');"""),
    ("""assert(tar52b.includes('圣杯 · 水') && tar52b.includes('data-tarot-v57="front"'), '圣杯七点数');""",
    """assert(tar52b.includes('圣杯 · 水') && tar52b.includes('VII ·') && tar52b.includes('data-tarot-v58="lineart"'), '圣杯七点数线描');"""),
    ("""assert(back52.includes('data-tarot-v57="back"') && back52.includes('FORTUNE'), '塔罗牌背大修');""",
    """assert(back52.includes('data-tarot-v58="lineart"') && back52.includes('FORTUNE'), '塔罗牌背深蓝线描');"""),
    ("cl53[0].version === '8.3.57' && cl53[1].version === '8.3.56'", "cl53[0].version === '8.3.58' && cl53[1].version === '8.3.57'"),
    ('clHtml53.includes(\'data-changelog-ver="8.3.57"\')', 'clHtml53.includes(\'data-changelog-ver="8.3.58"\')'),
    ("ord53.top[1].version === '8.3.57'", "ord53.top[1].version === '8.3.58'"),
    ("ord53.rest[0].version === '8.3.56' &&!ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.57')",
    "ord53.rest[0].version === '8.3.57' &&!ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.58')"),
    ('vc53.indexOf(\'data-version-row="8.3.57"\')', 'vc53.indexOf(\'data-version-row="8.3.58"\')'),
    ('!vc53.includes(\'data-gacha-arg="8.3.57"\')', '!vc53.includes(\'data-gacha-arg="8.3.58"\')'),
    ("""assert(!!log55 && log55.style.bottom === '56px' && log55.getAttribute('data-api-log') === 'v57-bottom-btn' &&!log55.innerHTML.includes('NaN'), 'API日志底部不挡无NaN');""",
    """assert(!!log55 && log55.style.bottom === '56px' && log55.getAttribute('data-api-log') === 'v58-bottom' && log55.innerHTML.includes('data-api-progress="v58"') && log55.innerHTML.includes('发送中') &&!log55.innerHTML.includes('NaN'), 'API日志底部窗口进度可见无NaN');"""),
    ("""assert(tube56.includes('data-tube-v57="cream"') && tube56.includes('#fdf3df') && tube56.includes('☾ ✦ ☽') &&!tube56.includes('#241a3e'), '摇签换回奶油瓷面筒');""",
    """assert(tube56.includes('data-tube-v58="themed"') && tube56.includes('☾ ✦ ☽'), '摇签筒配套主题');"""),
    ("""assert(tube57.includes('data-tube-v57="cream"') && tube57.includes('摇签筒') &&!tube57.includes('#241a3e'), '签筒换回奶油版');""",
    """assert(tube57.includes('data-tube-v58="themed"') && tube57.includes('摇签筒'), '签筒配套主题版');"""),
    ("""assert(tar57.includes('data-tarot-v57="front"') && tar57.includes('VIII ·') && tar57.includes('温柔的坚持') && tar57.includes('margin-top:auto') &&!tar57.includes('#f7e8c8'), '塔罗大修关键词不截断');""",
    """assert(tar57.includes('data-tarot-v58="lineart"') && tar57.includes('VIII ·') && tar57.includes('温柔的坚持') && tar57.includes('margin-top:auto') && tar57.includes('#fbf3df') && tar57.includes('#1e3a5f'), '塔罗奶油牌面深蓝线条关键词不截断');"""),
    ("""assert(V57.tarotBackHtml({}).includes('data-tarot-v57="back"'), '塔罗牌背大修');""",
    """assert(V57.tarotBackHtml({}).includes('data-tarot-v58="lineart"'), '塔罗牌背线描');"""),
    ("""assert(src57.includes('gachaTubeRock57') && src57.includes('gachaStickRise57') && src57.includes('gachaBeam57') && src57.includes('摇签特效精致'), '摇签特效精致不简陋');""",
    """assert(src57.includes('gachaTubeRock58') && src57.includes('gachaStickRise58') && src57.includes('gachaBeam58') && src57.includes('摇签特效高级'), '摇签特效高级');"""),
]:
    assert a in mk, a[:70]
    mk = mk.replace(a, b, 1)
if 'v8.3.58 ----' not in mk:
    anchor = " // ---- v8.3.28 回退修复"
    tests = r''' // ---- v8.3.58 ----
const V58 = host.__gachaV58Internals;
assert(!!V58, 'v58 internals');
const css58 = host.document.getElementById('gacha-v58-style').textContent;
assert(css58.includes('twitterdark') && css58.includes('--g-ink:#f2f4f5') && css58.includes('--g-bar:linear-gradient') && css58.includes('data-classify-chip') && css58.includes('gacha-progress-fill58'), '暗黑对比+进度条随主题CSS');
assert(css58.includes('[data-theme') === false && css58.includes('gacha-tube-rock58') && css58.includes('gacha-api-bar58'), '摇签高级+日志进度动画CSS');
// 签筒配套主题：深色主题深色筒，粉色主题粉筒
V58.state.uiTheme = 'twitterdark'; V58.state.fortuneTheme = 'twitterdark';
const tubeDark58 = V58.stickTubeHtml();
assert(tubeDark58.includes('data-tube-theme="twitterdark"') && tubeDark58.includes('#16181c') && tubeDark58.includes('#e7e9ea'), '深色主题签筒深色配套');
V58.state.uiTheme = 'sakura'; V58.state.fortuneTheme = 'sakura';
const tubePink58 = V58.stickTubeHtml();
assert(tubePink58.includes('data-tube-theme="sakura"') && tubePink58!== tubeDark58, '粉色主题签筒配套不同');
V58.state.uiTheme = 'fresh'; V58.state.fortuneTheme = 'fresh';
// 塔罗线描
const tar58 = V58.tarotFrontHtml({ zh: '月亮', en: 'THE MOON', keys: '直觉·梦境'}, {});
assert(tar58.includes('XVIII ·') && tar58.includes('<svg') && tar58.includes('#1e3a5f') && tar58.includes('#fbf3df'), '塔罗月亮线描罗马数字');
assert(V58.tarotRoman58({ zh: '圣杯七'}) === 'VII' && V58.tarotRoman58({ zh: '世界'}) === 'XXI', '罗马数字映射');
// 解签具体不搞笑
const src58 = require('fs').readFileSync('gacha-v3.js', 'utf8');
assert(src58.includes('禁止搞笑') && src58.includes('禁止段子') && src58.includes('可直接复制'), '解签提示词禁搞笑具体');
const fb58 = V58.localFortuneFallback53('today');
assert(fb58.includes('') && fb58.includes('') &&!fb58.includes('本地解签：') &&!fb58.includes('顺着这个劲儿'), '本地解签具体分段不空话');
// 玩后感标签行实时跟随
const row58a = V58.reviewTagsRow58('BG', ['校园', '甜宠']);
const row58b = V58.reviewTagsRow58('BL', ['职场', '酸涩']);
assert(row58a.includes('data-review-tags="v58"') && row58a.includes('校园') && row58b.includes('职场') &&!row58b.includes('校园'), '玩后感标签行随标签变');
// 所有副API底部日志：开始自动弹窗口，成功可见，分类进度百分比
host.__gachaApiLogClose();
const e58 = V58.apiLogStart54('想梗', '测试请求摘要');
let log58 = host.document.getElementById('gacha-api-log');
assert(!!log58 && log58.getAttribute('data-api-log') === 'v58-bottom' && log58.innerHTML.includes('发送中') && log58.innerHTML.includes('想梗'), '副API开始底部窗口自动弹');
V58.apiLogDone54(e58, '回复内容测试', '', {});
log58 = host.document.getElementById('gacha-api-log');
assert(!!log58 && log58.innerHTML.includes('✓ 成功') && log58.innerHTML.includes('回复 6 字'), '副API成功底部可见');
host.__gachaClassifying = true; host.__gachaClassifyDone = 30; host.__gachaClassifyTotal = 120;
const prog58 = V58.apiLogProgress58();
assert(prog58.pct === 25 && prog58.text.includes('30/120'), '分类进度百分比进日志窗口');
host.__gachaClassifying = false;
host.__gachaApiLogClose();
assert(!host.document.getElementById('gacha-api-log') &&!!host.document.getElementById('gacha-api-log-btn'), '日志关闭按钮常驻');
const e58b = V58.apiLogStart54('解签', '关闭后再请求');
assert(!!host.document.getElementById('gacha-api-log'), '关闭后新请求自动再弹底部窗口');
V58.apiLogDone54(e58b, null, 'HTTP 500', {});
assert(host.document.getElementById('gacha-api-log').innerHTML.includes('✕ 失败'), '副API失败底部可见');
host.__gachaApiLogClose();
'''
    assert anchor in mk
    mk = mk.replace(anchor, tests + anchor, 1)
write('test-env/mock-test.js', mk)
print('v58 mock done')
