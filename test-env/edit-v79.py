#!/usr/bin/env python3
# v8.3.79 尝鲜: 公告真能关/删吸底条/上一张下一张栈/流畅去重渲染
import json, os, re, shutil
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.78';" in src
FEATURE='公告能关/删吸底条/上一张下一张/流畅去卡顿'
CL=("v8.3.79（尝鲜版）：真机反馈大修——①公告关不掉修好：以前点关闭只关这一次、每次打开又弹出来占半屏，这版公告改小条，"
"点×或「知道了」就真关掉、记住不再弹，只有版本档位变了才再出现，版本中心里三档照样能选；"
"②底部吸底的「写玩后感/回顶部/关闭」条删掉——太突兀还挡内容、滑动时跟着重绘一顿一顿，写玩后感在头部、详情顶部、双击团子、快速回复都还有；"
"③上一张/下一张修好：以前只有上一张、换一张后回不去下一张，四个按钮还挤出屏幕右边被裁，这版上一张/下一张/换一张是一条浏览记录，来回走不丢，按钮等宽不溢出，换卡自动回顶部；"
"④卡顿一顿顿专项：公告不再每次渲染都查更新、详情补人设回来不再整面板重建只换正文、玩后感池和记录区改一遍数完不再反复扫全部卡、"
"折叠抽屉关着时里面的重内容先不渲染点开才渲染、详情人设长文截断展示不再一整坨撑爆页面；"
"⑤详情页页签选中态回来，不再七个页签全没选中看着诡异。推荐稳定版还是 v8.3.77 不动。小窗还是删的。")
src=src.replace("var VERSION='8.3.78';","var VERSION='8.3.79';",1)
src=src.replace("var CHANGELOG = 'v8.3.78（尝鲜版）：","var CHANGELOG = '"+CL+"v8.3.78（尝鲜版）：",1)
old_fb=re.search(r"(\{ version: VERSION, date: '2026-12-16', ref: 'main', feature: ')([^']*)(', notes: ')([^']*)(' \},)",src)
assert old_fb,'fallback78'
new_fb=("{ version: VERSION, date: '2026-12-16', ref: 'main', feature: '"+FEATURE+"', notes: '尝鲜版："+CL.split('：',1)[1]+"' },\n"
"            { version: '8.3.78', date: '2026-12-16', ref: 'v8.3.78', feature: '"+old_fb.group(2)+"', notes: '"+old_fb.group(4)+"' },")
src=src[:old_fb.start()]+new_fb+src[old_fb.end():]
anchor="    var CHANGELOG_FEATURES = {\n"; assert anchor in src
src=src.replace(anchor,anchor+"        '8.3.79': '"+FEATURE+"',\n",1)

def rep(old,new,cnt=1,label=''):
    global src
    assert old in src, label or old[:100]
    src=src.replace(old,new,cnt)

# ---- 1 删吸底条 ----
rep("""                    '<div class="g78-quickbar" data-quickbar78="1"><button class="g78-qb-main" onclick="window.__gachaQuickReview()">✎ 写玩后感</button><button onclick="window.__gachaTop78()">↑ 回顶部</button><button onclick="window.__gachaClose()">关闭</button></div>' + /*v78吸底快捷条*/\n""",
"",1,'remove quickbar')
rep("'html body #gacha-modal .g78-quickbar{position:sticky;",
    "'html body #gacha-modal .g78-quickbar{display:none!important;position:sticky;",1,'quickbar css off')

# ---- 2 页签选中态: 详情页也保留 ----
rep("(tab === t[0] && !detailCard ? ' gacha-tab-on' : '')","(tab === t[0] ? ' gacha-tab-on' : '')",1,'tab on detail')
rep("(tab === t[0] && !detailCard ? S.tabActive : S.tabBtn)","(tab === t[0] ? S.tabActive : S.tabBtn)",1,'tab style detail')

# ---- 3 详情顶部导航行: 等宽不溢出 + 下一张 ----
rep("""            return '<div style="display:flex;gap:8px;margin-bottom:10px;">' +
                '<button style="' + S.btn + 'flex:1;" onclick="window.__gachaBack()">← 返回列表</button>' +
                '<button style="' + S.btn + 'flex:1;" onclick="window.__gachaPrev()">上一张</button>' +
                '<button style="' + S.btnViolet + 'flex:1;" onclick="window.__gachaSwap()">换一张</button>' +
                '<button style="' + S.btnPrimary + 'flex:1;" onclick="window.__gachaPlayReviewEdit()">✎ 写玩后感</button></div>' + /*v78详情顶部直达玩后感*/""",
"""            var _navBtn79 = 'flex:1 1 0;min-width:0;padding:10px 2px;font-size:13.5px;white-space:nowrap;overflow:hidden;';
            var _hasPrev79 = typeof detailPos !== 'undefined' && detailPos > 0;
            var _hasNext79 = typeof detailPos !== 'undefined' && detailHistory && detailPos < detailHistory.length - 1;
            return '<div data-detail-nav79="1" style="display:flex;gap:6px;margin-bottom:10px;width:100%;box-sizing:border-box;">' +
                '<button style="' + S.btn + _navBtn79 + '" onclick="window.__gachaBack()">← 返回</button>' +
                '<button style="' + S.btn + _navBtn79 + (_hasPrev79 ? '' : 'opacity:.45;') + '" onclick="window.__gachaPrev()">上一张</button>' +
                '<button style="' + S.btn + _navBtn79 + (_hasNext79 ? '' : 'opacity:.45;') + '" onclick="window.__gachaNext()">下一张</button>' +
                '<button style="' + S.btnViolet + _navBtn79 + '" onclick="window.__gachaSwap()">换一张</button>' +
                '<button style="' + S.btnPrimary + _navBtn79 + '" onclick="window.__gachaPlayReviewEdit()">✎ 玩后感</button></div>' + /*v79详情导航等宽不溢出*/""",
1,'detail nav row')

# 详情人设长文截断
rep("'<div style=\"line-height:1.8;margin-top:10px;\">' + esc(clean(sum.essence, card.name)) + '</div>' +",
    "'<div style=\"line-height:1.8;margin-top:10px;word-break:break-word;\">' + esc(clean(sum.essence, card.name).slice(0, 900)) + (clean(sum.essence, card.name).length > 900 ? '…' : '') + '</div>' +",
    1,'essence cap')

# ---- 4 上一张/下一张/换一张浏览栈 ----
rep("""    var detailHistory = [];
    hostWindow.__gachaBack = function () { detailCard = null; detailHistory = []; reviewMode = false; playReviewEdit = false; if (suspReturn) { suspReturn = false; suspListMode = true; tab = 'classify'; } openPanel(); };
    hostWindow.__gachaPrev = function () {
        var prev = detailHistory.pop();
        if (!prev) { toast('没有上一张了'); return; }
        detailCard = prev; openPanel();
        enrichCard(detailCard, function () { if (detailCard) openPanel(); });
    };
    hostWindow.__gachaSwap = function () {
        var cards = readCards();
        if (cards.length < 2) return;
        if (detailCard) detailHistory.push(detailCard);
        var next = detailCard;
        while (next === detailCard) next = cards[Math.floor(Math.random() * cards.length)];
        detailCard = next; openPanel();
        enrichCard(detailCard, function () { if (detailCard) openPanel(); });
    };""",
"""    var detailHistory = [];
    var detailPos = -1;
    function detailShow79(card) {
        detailCard = card; playReviewEdit = false; reviewMode = false;
        openPanel();
        try { var m79 = hostDoc.getElementById('gacha-modal'); if (m79) m79.scrollTop = 0; } catch (e) {}
        var id79 = card && card.id;
        enrichCard(card, function () {
            if (!detailCard || detailCard.id !== id79) return; /* 已换走就不重绘 */
            try { if (typeof renderBody76 === 'function' && renderBody76()) return; } catch (e) {}
            openPanel();
        });
    }
    hostWindow.__gachaBack = function () { detailCard = null; detailHistory = []; detailPos = -1; reviewMode = false; playReviewEdit = false; if (suspReturn) { suspReturn = false; suspListMode = true; tab = 'classify'; } openPanel(); };
    hostWindow.__gachaPrev = function () {
        if (detailPos <= 0 || !detailHistory[detailPos - 1]) { toast('没有上一张了'); return; }
        detailPos--; detailShow79(detailHistory[detailPos]);
    };
    hostWindow.__gachaNext = function () {
        if (detailPos < 0 || detailPos >= detailHistory.length - 1 || !detailHistory[detailPos + 1]) { toast('没有下一张了，点换一张抽新的'); return; }
        detailPos++; detailShow79(detailHistory[detailPos]);
    };
    hostWindow.__gachaSwap = function () {
        var cards = readCards();
        if (cards.length < 2) return;
        var next = detailCard, guard79 = 0;
        while (next === detailCard && guard79++ < 30) next = cards[Math.floor(Math.random() * cards.length)];
        if (!next || next === detailCard) return;
        detailHistory = detailHistory.slice(0, detailPos + 1);
        detailHistory.push(next);
        if (detailHistory.length > 60) detailHistory = detailHistory.slice(detailHistory.length - 60);
        detailPos = detailHistory.length - 1;
        detailShow79(next);
    };""",
1,'nav stack')

# 详情入口重置栈 + enrich 只换正文
rep("""        openPanel();
        if (detailCard) enrichCard(detailCard, function () { if (detailCard) openPanel(); });
    };
    hostWindow.__gachaPlay = function () {""",
"""        if (detailCard) { detailHistory = [detailCard]; detailPos = 0; detailShow79(detailCard); }
        else openPanel();
    };
    hostWindow.__gachaPlay = function () {""",
1,'detail entry stack')
# local76 包装下一张
rep("'__gachaSwap','__gachaPrev','__gachaDetail'].forEach(local76);",
    "'__gachaSwap','__gachaPrev','__gachaNext','__gachaDetail'].forEach(local76);",1,'local76 next')

# ---- 5 公告真能关: 持久记住 + 小条 + 关闭不整页重建 ----
rep("""    var noticeClosed78 = false;
    stableNoticeHtml = function () {
        if (noticeClosed78) return '';
        try { checkUpdatePopup54(); } catch (e) {}
        var t = tierData78(versionsData || FALLBACK_VERSIONS);""",
"""    var noticeClosed78 = false;
    var noticePopupChecked79 = false;
    function noticeKey79(t) { return t.stable + '|' + t.beta + '|' + t.legacy; }
    stableNoticeHtml = function () {
        var t = tierData78(versionsData || FALLBACK_VERSIONS);
        if (noticeClosed78) return '';
        try { if (lsGet('gacha_notice_dismiss79') === noticeKey79(t)) return ''; } catch (e) {}
        if (!noticePopupChecked79) { noticePopupChecked79 = true; try { checkUpdatePopup54(); } catch (e) {} }""",
1,'notice persistent')
rep("""            '<div style="font-weight:900;font-size:15px;">📣 版本公告 · 三个版本选一个</div>' +
            '<div style="font-size:13.5px;line-height:1.8;margin-top:4px;">' +
            '⭐ <b>推荐稳定版 v' + esc(t.stable) + '</b>（昨晚版，已确认没问题，大多数人用这个）<br>' +
            '🧪 <b>尝鲜版 v' + esc(t.beta) + '</b>（最新功能先试，可能有小毛病，现在这个就是）<br>' +
            '🕰 前天稳定版 v' + esc(t.legacy) + '（还能选，但<b>标签设置保存有问题，建议升级</b>到推荐稳定版）<br>' +
            '<span style="opacity:.8;">都是可选项，不强制。公告会保留，更新后也不会消失。</span></div>' +
            '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:9px;">' +
            '<button data-gacha-act="rollback" data-gacha-arg="' + esc(t.stable) + '" style="' + S.btnPrimary + 'padding:9px 15px;font-size:13.5px;" onclick="window.__gachaRollback(\\'' + esc(t.stable) + '\\')">用推荐稳定版 v' + esc(t.stable) + '</button>' +
            '<button style="' + S.btn + 'padding:9px 15px;font-size:13.5px;" onclick="window.__gachaStableNoticeClose()">继续尝鲜版（先关这次）</button>' +
            '<button data-gacha-act="rollback" data-gacha-arg="' + esc(t.legacy) + '" style="' + S.btn + 'padding:9px 15px;font-size:13.5px;" onclick="window.__gachaRollback(\\'' + esc(t.legacy) + '\\')">回前天版 v' + esc(t.legacy) + '</button>' +
            '</div></div>';""",
"""            '<div style="display:flex;align-items:flex-start;gap:8px;"><div style="font-weight:900;font-size:14.5px;flex:1;min-width:0;">📣 版本公告 · 三个版本选一个</div>' +
            '<button aria-label="关闭公告" style="flex:none;width:34px;height:34px;border-radius:50%;border:1.5px solid var(--g-btn-border,#ccc);background:var(--g-btn-bg,#fff);color:var(--g-ink,inherit);font-size:16px;font-weight:900;cursor:pointer;line-height:1;" onclick="window.__gachaStableNoticeClose()">×</button></div>' +
            '<div style="font-size:13px;line-height:1.7;margin-top:2px;">' +
            '⭐ 推荐稳定版 v' + esc(t.stable) + ' · 🧪 尝鲜版 v' + esc(t.beta) + '（现在这个） · 🕰 前天版 v' + esc(t.legacy) + '（标签保存有问题，建议升级）。可选不强制，关掉不再弹，版本中心也能选。</div>' +
            '<div style="display:flex;gap:7px;flex-wrap:wrap;margin-top:8px;">' +
            '<button data-gacha-act="rollback" data-gacha-arg="' + esc(t.stable) + '" style="' + S.btnPrimary + 'padding:8px 13px;font-size:13px;" onclick="window.__gachaRollback(\\'' + esc(t.stable) + '\\')">用推荐稳定版</button>' +
            '<button style="' + S.btn + 'padding:8px 13px;font-size:13px;" onclick="window.__gachaStableNoticeClose()">知道了，继续尝鲜</button>' +
            '</div></div>';""",
1,'notice compact')
rep("""    hostWindow.__gachaStableNoticeClose = function () { noticeClosed78 = true; openPanel(); };
    hostWindow.__gachaStableNoticeOff = hostWindow.__gachaStableNoticeClose;
    var origGachaOpen78 = hostWindow.__gachaOpen;
    if (origGachaOpen78) hostWindow.__gachaOpen = function () { noticeClosed78 = false; return origGachaOpen78.apply(null, arguments); };""",
"""    hostWindow.__gachaStableNoticeClose = function () {
        noticeClosed78 = true;
        try { lsSet('gacha_notice_dismiss79', noticeKey79(tierData78(versionsData || FALLBACK_VERSIONS))); } catch (e) {}
        try { var n79 = hostDoc.getElementById('gacha-stable-notice'); if (n79) n79.remove(); } catch (e) {}
        try { var ov79 = hostDoc.getElementById('gacha-overlay'); if (ov79) ov79.__gachaLastHtml = null; } catch (e) {}
        toast('公告关了，不再弹（版本中心还能选版本）');
    };
    hostWindow.__gachaStableNoticeOff = hostWindow.__gachaStableNoticeClose;""",
1,'notice close no rebuild')

# ---- 6 流畅: 玩后感池一遍数完 ----
rep("""        var btns = REVIEW_POOLS78.map(function (p) {
            var n = cards.filter(function (c) { return reviewPoolMatch78(c, p[0]); }).length;""",
"""        var counts79 = {};
        REVIEW_POOLS78.forEach(function (p) { counts79[p[0]] = 0; });
        cards.forEach(function (c) { REVIEW_POOLS78.forEach(function (p) { if (reviewPoolMatch78(c, p[0])) counts79[p[0]]++; }); });
        var btns = REVIEW_POOLS78.map(function (p) {
            var n = counts79[p[0]];""",
1,'pool counts one pass')
# 记录区只数已收集的 SSR
rep("var ssrN = cards.filter(function (c) { return state.owned[c.id] && rarityOf(c) === 'SSR'; }).length;",
    "var ssrN = 0; cards.forEach(function (c) { if (state.owned[c.id] && rarityOf(c) === 'SSR') ssrN++; });",
    1,'records ssr count')

# ---- 7 折叠懒渲染: 关着不渲染重内容 ----
rep("""    function fold78(id, title, sub, inner, openDefault) {
        var open = foldOpen78[id] != null ? foldOpen78[id] : !!openDefault;
        return '<details class="g78-fold" data-fold78="' + id + '"' + (open ? ' open' : '') + ' ontoggle="window.__g78FoldState(\\'' + id + '\\',this.open)">' +
            '<summary><span class="g78-fold-t">' + esc(title) + '</span>' + (sub ? '<span class="g78-fold-s">' + esc(sub) + '</span>' : '') + '<span class="g78-fold-chev">▾</span></summary>' +
            '<div class="g78-fold-body">' + inner + '</div></details>';
    }
    hostWindow.__g78FoldState = function (id, open) { foldOpen78[id] = !!open; };""",
"""    function fold78(id, title, sub, inner, openDefault) {
        var open = foldOpen78[id] != null ? foldOpen78[id] : !!openDefault;
        var lazy79 = typeof inner === 'function';
        var body79 = lazy79 ? (open ? inner() : '<div data-fold-lazy79="1" style="font-size:13px;opacity:.75;padding:6px 0;">点开加载…</div>') : inner;
        return '<details class="g78-fold" data-fold78="' + id + '"' + (open ? ' open' : '') + ' ontoggle="window.__g78FoldState(\\'' + id + '\\',this.open)">' +
            '<summary><span class="g78-fold-t">' + esc(title) + '</span>' + (sub ? '<span class="g78-fold-s">' + esc(sub) + '</span>' : '') + '<span class="g78-fold-chev">▾</span></summary>' +
            '<div class="g78-fold-body">' + body79 + '</div></details>';
    }
    hostWindow.__g78FoldState = function (id, open) {
        var was79 = foldOpen78[id];
        foldOpen78[id] = !!open;
        if (open && !was79) {
            try {
                var d79 = hostDoc.querySelector('[data-fold78="' + id + '"]');
                if (d79 && d79.querySelector('[data-fold-lazy79]')) {
                    var m79 = hostDoc.getElementById('gacha-modal'), st79 = m79 ? m79.scrollTop : 0;
                    if (!(typeof renderBody76 === 'function' && renderBody76())) openPanel();
                    var m2 = hostDoc.getElementById('gacha-modal'); if (m2) m2.scrollTop = st79;
                }
            } catch (e) {}
        }
    };""",
1,'fold lazy')
rep("fold78('wall', '今日精选 / SSR 墙', '图鉴进度和成就，点开看', ssrWallHtml(cards), false)",
    "fold78('wall', '今日精选 / SSR 墙', '图鉴进度和成就，点开看', function () { return ssrWallHtml(cards); }, false)",1,'wall lazy')
rep("fold78('limited', '限定池 / 自建池', '本月限定、自选限定、让副 API 选池', customPoolHtml(cards), !!state.activePoolId)",
    "fold78('limited', '限定池 / 自建池', '本月限定、自选限定、让副 API 选池', function () { return customPoolHtml(cards); }, !!state.activePoolId)",1,'limited lazy')
rep("rest.map(function (h) { return tierRow78(h, 'other', t); }).join(''), false)",
    "function () { return rest.map(function (h) { return tierRow78(h, 'other', t); }).join(''); }, false)",1,'otherversions lazy')

# v79 internals
rep("hostWindow.__gachaV78Internals = {",
    "hostWindow.__gachaV79Internals = { noticeKey79: noticeKey79, detailNav79: function () { return { pos: detailPos, len: detailHistory.length, id: detailCard && detailCard.id }; }, state: state };\n    hostWindow.__gachaV78Internals = {",
    1,'v79 internals')

write('gacha-v3.js',src)
write('gacha-main.js',src); write('index.js',src)
man=json.loads(read('manifest.json')); man['version']='8.3.79'
write('manifest.json',json.dumps(man,ensure_ascii=False,indent=2)+'\n')
vj=json.loads(read('versions.json'))
assert vj['stable']=='8.3.77' and vj['beta']=='8.3.78'
vj['beta']='8.3.79'
vj['history'].insert(0,{"version":"8.3.79","date":"2026-12-16","ref":"main","feature":FEATURE,"notes":"尝鲜版："+CL.split('：',1)[1]})
write('versions.json',json.dumps(vj,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
write('README.md',"## v8.3.79 更新\n\n"+CL+"\n\n"+readme)
bk=os.path.join(ROOT,'backups','v8.3.79'); os.makedirs(bk,exist_ok=True)
for f in ['gacha-main.js','index.js','manifest.json','versions.json','README.md']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(bk,f))
# 脚本 JSON: 以 v78 为底换代码
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.78.json'))
def swap_code(o):
    if isinstance(o,dict): return {k:swap_code(v) for k,v in o.items()}
    if isinstance(o,list): return [swap_code(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.78'" in o: return src
    if isinstance(o,str): return o.replace('8.3.78','8.3.79')
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.79.json',json.dumps(swap_code(sj),ensure_ascii=False,indent=2))

# ---- mock ----
mock=read('test-env/mock-test.js')
pairs=[
 ("当前版本 v8.3.78","当前版本 v8.3.79"),
 ("当前版本 <b>v8.3.78</b>","当前版本 <b>v8.3.79</b>"),
 ('"var VERSION=\'8.3.78\'"','"var VERSION=\'8.3.79\'"'),
 ("cl53[0].version === '8.3.78' && cl53[1].version === '8.3.77'","cl53[0].version === '8.3.79' && cl53[1].version === '8.3.78'"),
 ("bk60.version === '8.3.78'","bk60.version === '8.3.79'"),
 ("setItem('gacha_version_lock','8.3.78')","setItem('gacha_version_lock','8.3.79')"),
 ("V72.versionLock() === '8.3.78'","V72.versionLock() === '8.3.79'"),
 ("FI.FALLBACK_VERSIONS.beta === '8.3.78'","FI.FALLBACK_VERSIONS.beta === '8.3.79'"),
 ("vjson.beta === '8.3.78'","vjson.beta === '8.3.79'"),
 ("ord53.top[1].version === '8.3.78'","ord53.top[1].version === '8.3.79'"),
 ("!ord53.rest.some(h => h.version === '8.3.77' || h.version === '8.3.78')","!ord53.rest.some(h => h.version === '8.3.77' || h.version === '8.3.79')"),
 ("const iStable53 = vc53.indexOf('data-version-row=\"8.3.77\"'), iBeta53 = vc53.indexOf('data-version-row=\"8.3.78\"');",
  "const iStable53 = vc53.indexOf('data-version-row=\"8.3.77\"'), iBeta53 = vc53.indexOf('data-version-row=\"8.3.79\"');"),
 ("!vc53.includes('data-gacha-arg=\"8.3.78\"')","!vc53.includes('data-gacha-arg=\"8.3.79\"')"),
 ("notice78.includes('尝鲜版 v8.3.78')","notice78.includes('尝鲜版 v8.3.79')"),
 ("assert(drawHtml78.includes('data-quickbar78') && drawHtml78.includes('写玩后感'), 'v78吸底快捷条写玩后感');",
  "assert(!drawHtml78.includes('data-quickbar78'), 'v79吸底条已删');"),
]
for a,b in pairs:
    assert a in mock,'mock pair '+a
    mock=mock.replace(a,b,1)
anchor_mock=" // ---- v8.3.63b"; assert anchor_mock in mock
v79_test=r"""
// ---- v8.3.79 公告能关/删吸底/上一张下一张 ----
const V79 = host.__gachaV79Internals;
assert(!!V79 && typeof V79.detailNav79 === 'function', 'v79内部接口在');
assert(V78.stableNoticeHtml().includes('知道了，继续尝鲜'), 'v79公告有知道了关闭');
host.__gachaStableNoticeClose(); await sleep(20);
assert(V78.stableNoticeHtml() === '', 'v79公告关掉不再弹');
assert(!host.document.getElementById('gacha-stable-notice'), 'v79公告节点已移除不整页重建');
assert(!host.document.getElementById('gacha-overlay').innerHTML.includes('data-quickbar78'), 'v79无吸底条');
const anyCard79 = Object.keys(V79.state.owned)[0] || 'c1';
host.__gachaDetail(anyCard79); await sleep(40);
assert(host.document.getElementById('gacha-overlay').innerHTML.includes('data-detail-nav79'), 'v79详情导航行在');
assert(host.document.getElementById('gacha-overlay').innerHTML.includes('下一张'), 'v79有下一张按钮');
const nav0 = V79.detailNav79();
host.__gachaSwap(); await sleep(40);
const nav1 = V79.detailNav79();
assert(nav1.len === nav0.len + 1 && nav1.pos === nav1.len - 1, 'v79换一张进浏览栈');
host.__gachaPrev(); await sleep(40);
assert(V79.detailNav79().id === nav0.id, 'v79上一张回到原卡');
host.__gachaNext(); await sleep(40);
assert(V79.detailNav79().id === nav1.id, 'v79下一张再回去不丢');
host.__gachaBack(); await sleep(40);
host.__gachaTab('draw'); await sleep(40);

 // ---- v8.3.63b"""
mock=mock.replace(anchor_mock,v79_test,1)
write('test-env/mock-test.js',mock)
print('v79 done')
