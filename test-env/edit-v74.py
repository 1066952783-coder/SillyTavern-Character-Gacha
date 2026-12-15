#!/usr/bin/env python3
# v8.3.74: 可疑408重复复核降噪
# 根因: isSuspicious 把所有非BG(BL/GL/多人群像/系统工具)一律算可疑, 不看把握;
#   精准复核完只要还是非BG就又进可疑名单 -> 复核两三次还是408, 永远清不完。
#   待复核同理: 复核同判也不消, 143张反复回来。
# 修: ①高置信非BG(本类分>=65且领先第二名>=20且没标待复核)不再算可疑, 存量立刻降;
#   ②精准复核与复核前同判 = 两次一致自动确认(confirmed), 移出可疑永不回流,
#     待复核标记同时消掉; 复核改判且把握足也确认; 改判又没把握才留待人工看;
#   ③没判定数据/低置信非BG/多个大类/待复核仍算可疑(真需要看的才留);
#   ④横幅文案说清新口径+复核报告写确认移出张数; reviewCount只数真可疑的待复核。
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.73';" in src and 'isSuspicious' in src
FEATURE='可疑分类降噪/高置信非BG不算可疑/复核同判自动确认/分类准确度提升'
CL=("v8.3.74（加强版）：可疑分类408张复核两三次还是400多，这版根治——查清是旧口径把所有BL/GL/多人群像/系统工具卡"
"一律算可疑，不管AI判得多有把握，精准复核完只要还是非BG就又回到可疑名单，永远清不完；待复核也一样，复核同判也不消。"
"这版：①AI判得有把握的非BG（本类分高、明显领先第二名）不再算可疑，更新完可疑数立刻大降，不用再跑一遍；"
"②精准复核和复核前判得一样，就是两次一致自动确认，直接移出可疑名单、待复核标记也消掉，以后不再回来；"
"复核改判但把握足也确认，只有改判又没把握的才留下来等你人工看；"
"③留下来的都是真需要看的：没把握的、多个大类的、待复核的，人工复核过的照旧不算；"
"④复核报告会写清这次确认移出了几张。分类准确度一起提升：以前卡里随便出现小姐/夫人/男朋友这类词就当玩家性别硬判，"
"配角的称呼会把BL/GL误杀成BG、把BG误判GL，这版只有明确称呼玩家的才算玩家性别；群像/系统硬判加分数门槛，"
"AI分数明显反对时不再硬套；喂给AI的文本优先保留带性别/关系证据的句子，长人设后面的关键证据不再被截掉；"
"提示词重写精确：先判主角/玩家性别和恋爱对象数再打分，每类给定义和反例（女主+男性玩家也是BG、配角小姐不算玩家性别、"
"多配角不算群像、带系统的男主恋爱卡不算系统工具），分类温度调低判得更稳。小窗还是删的，下版补回只放复核/可疑。")
src=src.replace("var VERSION='8.3.73';","var VERSION='8.3.74';",1)
src=src.replace("var CHANGELOG = 'v8.3.73（加强版）：","var CHANGELOG = '"+CL+"v8.3.73（加强版）：",1)
old_fb=re.search(r"(\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: ')([^']*)(', notes: ')([^']*)(' \},)",src)
assert old_fb, 'fallback'
new_fb="{ version: VERSION, date: '2026-12-15', ref: 'main', feature: '"+FEATURE+"', notes: '加强版："+CL.split('：',1)[1]+"' },\n            { version: '8.3.73', date: '2026-12-15', ref: 'v8.3.73', feature: '"+old_fb.group(2)+"', notes: '"+old_fb.group(4)+"' },"
src=src[:old_fb.start()]+new_fb+src[old_fb.end():]
anchor_feat="    var CHANGELOG_FEATURES = {\n"
assert anchor_feat in src
src=src.replace(anchor_feat,anchor_feat+"        '8.3.74': '"+FEATURE+"',\n",1)

def rep(old,new,cnt=1,label=''):
    global src
    assert old in src, label or old[:80]
    src=src.replace(old,new,cnt)

# ---- 1 decideBigCat 带回 hardStrong ----
rep("return { big: big, scores: scores, lead: lead, player: player, love: love, why: why, needReview: needReview, diff: diff };",
    "return { big: big, scores: scores, lead: lead, player: player, love: love, why: why, needReview: needReview, diff: diff, hardStrong: hardStrong }; /*v74*/",
    1,'decide hardStrong')

# ---- 2 applyClassification: 复核同判自动确认, 存 diff/hard/rechecked/confirmed ----
rep("    function applyClassification(card, parsed) {",
    "    function applyClassification(card, parsed, opts74) { /*v74 opts74:{recheck,beforeBig}*/",
    1,'apply sig')
rep("""            judge: {
                s: BIG_CATS.map(function (c) { return dec.scores[c]; }),
                lead: dec.lead, player: dec.player, love: dec.love,
                ev: String(parsed.evidence || '').slice(0, 80),
                why: dec.why, review: dec.needReview ? 1 : 0, at: Date.now()
            }""",
"""            judge: (function () { /*v74复核同判自动确认移出可疑*/
                var oj = old.judge || {};
                var isRecheck = !!(opts74 && opts74.recheck);
                var settled74 = !!(isRecheck && opts74.beforeBig && opts74.beforeBig === dec.big);
                return {
                    s: BIG_CATS.map(function (c) { return dec.scores[c]; }),
                    lead: dec.lead, player: dec.player, love: dec.love,
                    ev: String(parsed.evidence || '').slice(0, 80),
                    why: dec.why, review: (dec.needReview && !settled74) ? 1 : 0, at: Date.now(),
                    diff: dec.diff, hard: dec.hardStrong ? 1 : 0,
                    rechecked: (oj.rechecked || 0) + (isRecheck ? 1 : 0),
                    confirmed: (settled74 || (isRecheck && !dec.needReview)) ? 1 : 0
                };
            })()""",
    1,'apply judge')

# ---- 3 isSuspicious 降噪口径 ----
rep("""    function isSuspicious(card) {
        var sum = state.summaries[card.id];
        if (!sum || sum.manual) return false;
        var bigs = bigCatsOf(sum);
        if (bigs.length > 1) return true;
        if (sum.judge && sum.judge.review) return true;
        if (bigs.length === 1 && bigs[0] !== 'BG') return true;
        return false;
    }""",
"""    function judgeConfident74(sum) { /*v74: 本类分>=65且领先第二名>=20 = 判得有把握*/
        var j = sum && sum.judge;
        if (!j || !Array.isArray(j.s)) return false;
        var bigs = bigCatsOf(sum);
        if (bigs.length !== 1) return false;
        var idx = BIG_CATS.indexOf(bigs[0]);
        var mine = Number(j.s[idx]) || 0;
        var second = 0;
        j.s.forEach(function (v, i) { if (i !== idx && Number(v) > second) second = Number(v); });
        return mine >= 65 && (mine - second) >= 20;
    }
    function isSuspicious(card) { /*v74降噪: 高置信非BG/复核已确认不再算可疑, 不再复核循环*/
        var sum = state.summaries[card.id];
        if (!sum || sum.manual) return false;
        var bigs = bigCatsOf(sum);
        if (bigs.length > 1) return true;
        if (sum.judge && sum.judge.confirmed) return false;
        if (sum.judge && sum.judge.review) return true;
        if (bigs.length === 1 && bigs[0] !== 'BG') return !judgeConfident74(sum);
        return false;
    }""",
    1,'isSuspicious')

# ---- 4 suspiciousReason 说清把握 ----
rep("        if (bigs.length === 1 && bigs[0] !== 'BG') rs.push('AI判为' + bigs[0] + '，请确认');",
    "        if (bigs.length === 1 && bigs[0] !== 'BG') rs.push('AI判为' + bigs[0] + '但把握不大，请确认'); /*v74*/",
    1,'suspiciousReason')

# ---- 5 runClassify 传 recheck/beforeBig, 报告写确认移出 ----
rep("                        var dec = applyClassification(card, parsed);",
    "                        var dec = applyClassification(card, parsed, { recheck: mode === 'recheck', beforeBig: card._bigBefore }); /*v74*/",
    1,'runClassify apply')
rep("        var beforeCounts = {}, changed = 0, reviewedNow = 0, finishedFlag = false;",
    "        var beforeCounts = {}, changed = 0, reviewedNow = 0, confirmedNow74 = 0, finishedFlag = false; /*v74*/",
    1,'confirmed counter')
rep("""                            if (card._bigBefore && card._bigBefore !== dec.big) changed++;
                            if (dec.needReview) reviewedNow++;""",
"""                            if (card._bigBefore && card._bigBefore !== dec.big) changed++;
                            if (dec.needReview && !(mode === 'recheck' && card._bigBefore === dec.big)) reviewedNow++; /*v74同判已确认不算仍待复核*/
                            var _j74 = state.summaries[card.id] && state.summaries[card.id].judge;
                            if (mode === 'recheck' && _j74 && _j74.confirmed) confirmedNow74++; /*v74*/""",
    1,'confirmed count')
rep("""                    (reviewedNow ? '，其中 ' + reviewedNow + ' 张仍标待复核，去待复核列表看 AI 理由确认' : '，没有新增待复核');""",
"""                    (confirmedNow74 ? '，' + confirmedNow74 + ' 张复核确认移出可疑名单（以后不再回来）' : '') + /*v74*/
                    (reviewedNow ? '，其中 ' + reviewedNow + ' 张仍标待复核，去待复核列表看 AI 理由确认' : '，没有新增待复核');""",
    1,'recheck report')

# ---- 6 横幅口径文案 + reviewCount 只数真可疑 ----
rep("            var reviewCount = cards.filter(function (c) { var sm = state.summaries[c.id]; return sm && !sm.manual && sm.judge && sm.judge.review; }).length;",
    "            var reviewCount = susp.filter(function (c) { var sm = state.summaries[c.id]; return sm && sm.judge && sm.judge.review; }).length; /*v74只数真可疑的待复核*/",
    1,'reviewCount')
rep("? ('包括 ' + (suspDetail || '待复核') + (reviewCount ? ' · 待复核 ' + reviewCount : '') + (multiBigCount ? ' · 多个大类 ' + multiBigCount : '') + '（人工复核过的不算）。点下面只重查这些卡，带更全的人设/世界书按打分制重判，不用全部重跑，也不会自动跑。')",
    "? ('包括 ' + (suspDetail || '待复核') + (reviewCount ? ' · 待复核 ' + reviewCount : '') + (multiBigCount ? ' · 多个大类 ' + multiBigCount : '') + '（人工复核过的不算，AI判得有把握的非BG也不算可疑了）。点下面只重查这些卡：复核和之前判得一样就自动确认移出名单，以后不再回来，不用反复复核。') /*v74*/",
    1,'banner copy')
rep(": 'BL/GL/多人群像/系统工具卡、待复核、多个大类的卡都没有，不用复核。') + '</div>' +",
    ": '没把握的非BG、待复核、多个大类的卡都没有，不用复核（判得有把握的BL/GL/多人群像/系统工具不算可疑）。') + '</div>' + /*v74*/",
    1,'banner empty copy')

# ---- 7 internals 暴露 judgeConfident74 ----
rep("suspiciousMatches: suspiciousMatches, suspiciousReason: suspiciousReason, state: state };",
    "suspiciousMatches: suspiciousMatches, suspiciousReason: suspiciousReason, judgeConfident74: judgeConfident74, state: state }; /*v74*/",
    1,'internals')


# ---- 8 分类准确度: 玩家性别只认明确称呼玩家的, 配角称呼不硬判 ----
rep("            femalePlayer: /女性玩家|玩家是女性|玩家为女性|女主视角|你是她|你的妻子|妻子|老婆|夫人|小姐|姑娘|娘子|王妃|太子妃|新娘|女朋友|女友|未婚妻|嫁给他|她的丈夫|称她|叫她|把她娶/.test(t),",
    "            femalePlayer: /女性玩家|玩家是女性|玩家为女性|玩家是她|女主视角|你是她|你的妻子|玩家[^。；\\n]{0,8}(夫人|小姐|老婆|妻子|姑娘|娘子|王妃|太子妃|新娘|女朋友|女友|未婚妻)|称玩家为|叫玩家|把玩家娶|嫁给他|她的丈夫/.test(t), /*v74准确:配角小姐夫人不算玩家性别*/",
    1,'femalePlayer strong')
rep("            malePlayer: /男性玩家|玩家是男性|玩家为男性|男主视角|你是他|男朋友|男友|未婚夫|他的丈夫|嫁给她/.test(t),",
    "            malePlayer: /男性玩家|玩家是男性|玩家为男性|玩家是他|男主视角|你是他|玩家[^。；\\n]{0,8}(男朋友|男友|未婚夫|丈夫)|他的丈夫|嫁给她/.test(t), /*v74准确:配角男朋友不算玩家性别*/",
    1,'malePlayer strong')
# 硬判加分数门槛: AI分数明显反对时不硬套群像/系统
rep("        if (systemEvidence && scores['系统工具卡'] >= 35) {",
    "        if (systemEvidence && scores['系统工具卡'] >= 35 && Math.max(scores['BG'], scores['BL'], scores['GL']) < 70) { /*v74准确*/",
    1,'system guard')
rep("        } else if (love >= 3 || (ev.multiStrong && scores['多人群像'] >= 30)) {",
    "        } else if ((love >= 3 && scores['多人群像'] >= 40) || (ev.multiStrong && scores['多人群像'] >= 45)) { /*v74准确:群像硬判要分数支持*/",
    1,'multi guard')
# GL/BL显式词与分数强烈矛盾时不标hardStrong -> 进待复核而不是装确定
rep("""        var sorted = BIG_CATS.map(function (c) { return scores[c]; }).sort(function (a, b) { return b - a; });""",
"""        if (hardStrong && scores[big] <= 15 && Math.max.apply(null, BIG_CATS.map(function (c) { return scores[c]; })) >= 85) hardStrong = false; /*v74准确:规则与分数强烈矛盾标待复核*/
        var sorted = BIG_CATS.map(function (c) { return scores[c]; }).sort(function (a, b) { return b - a; });""",
    1,'contradiction review')
# 喂AI文本优先保留证据句, 长文本关键证据不被截掉
rep("""    function cardClassifyText(card, level) {""",
"""    function clipEvidence74(text, lim) { /*v74准确:长文本保留带性别/关系证据的句子*/
        text = String(text || '');
        if (text.length <= lim) return text;
        var head = text.slice(0, Math.floor(lim * 0.55));
        var sents = text.match(/[^。！？；\\n]+[。！？；]?/g) || []; /*不用lookbehind,老WebView兼容*/
        var kw = /玩家|夫人|小姐|老婆|妻子|丈夫|男主|女主|百合|攻受|耽美|可攻略|修罗场|未婚|恋爱|攻略|系统|群像|嫁|娶/;
        var picked = '';
        for (var i = 0; i < sents.length && head.length + picked.length < lim; i++) {
            var st = sents[i].trim();
            if (st && kw.test(st) && head.indexOf(st.slice(0, 12)) < 0) picked += (picked ? ' ' : ' …') + st;
        }
        return (head + picked).slice(0, lim);
    }
    function cardClassifyText(card, level) {""",
    1,'clipEvidence74')
for field,idx in [('personality',0),('description',1),('scenario',2),('firstMes',3),('bookText',4)]:
    rep("evidenceField(card.%s, card).slice(0, lim[%d])"%(field,idx),
        "clipEvidence74(evidenceField(card.%s, card), lim[%d])"%(field,idx),1,'clip '+field)
rep("suspiciousMatches: suspiciousMatches, suspiciousReason: suspiciousReason, judgeConfident74: judgeConfident74, state: state }; /*v74*/",
    "suspiciousMatches: suspiciousMatches, suspiciousReason: suspiciousReason, judgeConfident74: judgeConfident74, cardClassifyText: cardClassifyText, localEvidence: localEvidence, state: state }; /*v74*/",
    1,'internals74b')


# ---- 9 提示词精确: 判定顺序+定义反例+温度调低 ----
rep("        var rules = '规则：男主+女性玩家（她/女主/妻子/老婆/小姐/夫人）=BG，绝不是BL/GL；明确双女主/百合才GL；明确男性玩家/双男主/攻受才BL；多个可攻略/修罗场/群像=多人群像；无恋爱主角的系统工具=系统工具卡。';",
    "        var rules = '判定顺序：先定主角性别、玩家性别、恋爱对象人数，再打五项分。玩家性别只看文本对玩家的称呼（称玩家夫人/小姐/老婆/她=女，称玩家先生/他/男朋友=男），配角是小姐/夫人/男朋友不算玩家性别，没写清就填未知不许猜。定义：BG=男女恋爱（男主+女性玩家，或女主+男性玩家）；BL=男男恋爱（双男主/攻受/男主+男性玩家）；GL=女女恋爱（双女主/百合/女主+女性玩家）；多人群像=2个以上可攻略恋爱对象都有感情线（修罗场/多男主可攻略），普通多配角/家人朋友多不算；系统工具卡=没有恋爱主角、只有系统/面板/工具功能，带系统设定的男主女主恋爱卡不算系统工具。恋爱对象只数可攻略的，配角家人朋友不数。五项分拉开差距：最符合80-100、明显不是0-15、拿不准才给30-60，不要五项都给中间分；最高分那类必须和主角/玩家性别对得上。证据15字内引用性别或关系的原词，如称玩家夫人、双女主百合、三位可攻略。'; /*v74提示词精确*/",
    1,'prompt precise')
rep("            '例：将军称玩家夫人→BG=92,BL=2,GL=0；学姐与女性玩家百合→GL=90；双男主攻受→BL=92；三男主可攻略→多人群像=90；任务系统无恋爱主角→系统工具卡=92。' +",
    "            '例：将军称玩家夫人→BG=92,BL=2,GL=0,主角:男,玩家:女,恋爱对象:1；女主师姐称玩家师弟→BG=90,GL=3,主角:女,玩家:男；学姐与女性玩家百合→GL=90,BG=5；双男主攻受→BL=92,BG=4；三位男主都可攻略→多人群像=90,BG=35,恋爱对象:3；男主带任务系统谈恋爱→BG=88,系统工具卡=20；只有任务系统面板无恋爱主角→系统工具卡=92,恋爱对象:0；配角是小姐但玩家性别没写→玩家:未知,不许因为小姐就判BG或GL。' + /*v74提示词精确*/",
    1,'prompt examples')
rep("                temperature: 0.2,",
    "                temperature: 0.1, /*v74分类温度调低判得更稳*/",
    1,'classify temperature')


rep("        } else if ((leadMale && playerFemale) || ev.femalePlayer) {",
    "        } else if ((leadMale && playerFemale) || (leadFemale && playerMale) || ev.femalePlayer) { /*v74女主+男性玩家也是BG*/",
    1,'female lead male player BG')

# ---- 10 心情标签跟美化配套: 走主题chip变量, 只留小圆点区分心情 ----
rep("        return '<span class=\"gacha-review-mood\" style=\"display:inline-block;background:' + c.bg + ';color:' + c.color + ';border:1px solid ' + c.border + ';border-radius:999px;padding:1px 9px;font-size:12px;font-weight:800;line-height:1.55;white-space:nowrap;\">' + esc(label) + '</span>';",
    "        return '<span class=\"gacha-review-mood\" data-mood74=\"' + esc(label) + '\" style=\"display:inline-flex;align-items:center;gap:5px;background:var(--g-chip-bg,#fff);color:var(--g-chip-color,#5a3a44);border:1px solid var(--g-chip-border,#e8a8bc);border-radius:var(--g-chip-radius,999px);padding:1px 9px;font-size:12px;font-weight:800;line-height:1.55;white-space:nowrap;\"><span style=\"width:7px;height:7px;border-radius:50%;background:' + c.color + ';flex:none;\"></span>' + esc(label) + '</span>'; /*v74心情跟美化*/",
    1,'mood pill theme')
rep("                    return '<button class=\"gacha-mood-chip60\" data-mood-on=\"' + (on ? '1' : '0') + '\" style=\"padding:8px 15px;border-radius:999px;font-size:14px;font-weight:800;cursor:pointer;border:1.5px solid ' + (on ? mc.color : mc.border) + ';' + (on ? 'background:' + mc.color + ';color:#fff;box-shadow:0 6px 16px ' + mc.border + ';transform:scale(1.04);' : 'background:' + mc.bg + ';color:' + mc.color + ';') + '\" onclick=\"window.__gachaPlayReviewMood(\\'' + m + '\\')\">' + (on ? '✓ ' : '') + m + '</button>';",
    "                    return '<button class=\"gacha-mood-chip60\" data-mood-on=\"' + (on ? '1' : '0') + '\" data-mood74=\"' + m + '\" style=\"display:inline-flex;align-items:center;gap:6px;padding:8px 15px;border-radius:var(--g-chip-radius,999px);font-size:14px;font-weight:800;cursor:pointer;border:1.5px solid var(--g-chip-border,#e8a8bc);' + (on ? 'background:var(--g-chip-on,#e86a9a);color:var(--g-chip-on-color,#fff);transform:scale(1.04);' : 'background:var(--g-chip-bg,#fff);color:var(--g-chip-color,#5a3a44);') + '\" onclick=\"window.__gachaPlayReviewMood(\\'' + m + '\\')\"><span style=\"width:8px;height:8px;border-radius:50%;background:' + mc.color + ';flex:none;box-shadow:0 0 0 1.5px rgba(255,255,255,.65);\"></span>' + (on ? '✓ ' : '') + m + '</button>'; /*v74心情跟美化*/",
    1,'mood chip theme')
rep("    'html body #gacha-modal[data-gacha-theme] button.gacha-mood-chip60[data-mood-on=\"1\"]{background:linear-gradient(135deg,#d94f70,#e86a9a)!important;color:#ffffff!important;border:1.5px solid #c94a5e!important;opacity:1!important;}',",
    "    'html body #gacha-modal[data-gacha-theme] button.gacha-mood-chip60[data-mood-on=\"1\"]{background:var(--g-chip-on,#e86a9a)!important;color:var(--g-chip-on-color,#ffffff)!important;border:1.5px solid var(--g-chip-border,#c94a5e)!important;opacity:1!important;}', /*v74心情跟美化*/",
    1,'v72 mood on theme')
rep("    'html body #gacha-modal[data-gacha-theme] button.gacha-mood-chip60[data-mood-on=\"0\"]{background:#fff0f4!important;color:#6b2438!important;border:1.5px solid #e8a8bc!important;opacity:1!important;}',",
    "    'html body #gacha-modal[data-gacha-theme] button.gacha-mood-chip60[data-mood-on=\"0\"]{background:var(--g-chip-bg,#fff0f4)!important;color:var(--g-chip-color,#6b2438)!important;border:1.5px solid var(--g-chip-border,#e8a8bc)!important;opacity:1!important;}', /*v74心情跟美化*/",
    1,'v72 mood off theme')
rep("    'html body #gacha-modal .gacha-review-mood{color:#6b2438!important;}',",
    "    'html body #gacha-modal .gacha-review-mood{background:var(--g-chip-bg,#fff)!important;color:var(--g-chip-color,#6b2438)!important;border-color:var(--g-chip-border,#e8a8bc)!important;}', /*v74心情跟美化*/",
    1,'v72 mood pill theme')
rep("    D.split(',').map(function(s){return s+' .gacha-review-mood';}).join(',')+'{color:#ffd9e6!important;}',",
    "    D.split(',').map(function(s){return s+' .gacha-review-mood';}).join(',')+'{background:var(--g-chip-bg,rgba(255,255,255,.12))!important;color:var(--g-chip-color,#ffd9e6)!important;}', /*v74心情跟美化深色*/",
    1,'v72 mood pill dark theme')


# ---- 11 BL/GL误分修: 性别组合硬判要本类分数够, BG高分不被硬套BL/GL ----
rep("        } else if (allowed['GL'] && (ev.yuri || (leadFemale && playerFemale))) {",
    "        } else if (allowed['GL'] && (ev.yuri || (leadFemale && playerFemale && scores['GL'] >= 40))) { /*v74 GL误分修*/",
    1,'GL hard score gate')
rep("        } else if (allowed['BL'] && (ev.blExplicit || (leadMale && playerMale))) {",
    "        } else if (allowed['BL'] && (ev.blExplicit || (leadMale && playerMale && scores['BL'] >= 40))) { /*v74 BL误分修:BG92/BL5不再硬判BL*/",
    1,'BL hard score gate')
rep("        } else if ((leadMale && playerFemale) || (leadFemale && playerMale) || ev.femalePlayer) { /*v74女主+男性玩家也是BG*/",
    "        } else if (((leadMale && playerFemale) || (leadFemale && playerMale)) && scores['BG'] >= 35 || ev.femalePlayer) { /*v74女主+男性玩家也是BG,硬判要BG分数够*/",
    1,'BG hard score gate')

# ---- 12 设置: 清空已收集(只清图鉴收集数, 保底/分类/玩后感不动) ----
rep("""                    '<button data-clear-records="v55" style="' + S.btn + 'color:#c0392b;border-color:#e6b0aa;" onclick="window.__gachaClearRecords()">🗑 清空抽卡记录</button>' + _dangerRestore66() + '</div>';};""",
"""                    '<button data-clear-records="v55" style="' + S.btn + 'color:#c0392b;border-color:#e6b0aa;" onclick="window.__gachaClearRecords()">🗑 清空抽卡记录</button>' +
                    '<button data-clear-owned="v74" style="' + S.btn + 'color:#c0392b;border-color:#e6b0aa;" onclick="window.__gachaClearOwned74()">清空已收集（' + Object.keys(state.owned || {}).filter(function (k) { return state.owned[k]; }).length + ' 张）</button>' + _dangerRestore66() + '</div>' +
                    '<div style="' + S.note + 'margin-top:8px;">「清空已收集」只清图鉴收集数，保底进度、分类、玩后感、设置都不动；「清空抽卡记录」连保底一起清。</div>';}; /*v74收集清空设置*/""",
    1,'clear owned button')
rep("    hostWindow.__gachaV55Internals = Object.assign(hostWindow.__gachaV55Internals || {}, { ssrWallHtml: ssrWallHtml, memeWeightsHtml: memeWeightsHtml, tarotFrontHtml: tarotFrontHtml, tarotBackHtml: tarotBackHtml, pickFxName52: pickFxName52, confirmDanger55: confirmDanger55 });",
"""    hostWindow.__gachaClearOwned74 = function () { /*v74只清已收集图鉴, 保底/分类/玩后感不动*/
        var n = Object.keys(state.owned || {}).filter(function (k) { return state.owned[k]; }).length;
        if (!n) { toast('已收集本来就是空的，不用清'); return; }
        confirmDanger55('清空已收集？', '只清图鉴里已收集的 <b>' + n + ' 张</b>，收集数变回 0。保底进度、分类、玩后感、设置、限定池<b>不会</b>动。清了不能恢复。', '确认清空已收集', function () {
            state.owned = {};
            lastResults = [];
            saveState();
            openPanel();
            toast('已收集已清空，图鉴从零开始（保底没动）', 'success');
        });
    };
    hostWindow.__gachaV55Internals = Object.assign(hostWindow.__gachaV55Internals || {}, { ssrWallHtml: ssrWallHtml, memeWeightsHtml: memeWeightsHtml, tarotFrontHtml: tarotFrontHtml, tarotBackHtml: tarotBackHtml, pickFxName52: pickFxName52, confirmDanger55: confirmDanger55 });""",
    1,'clear owned handler')


# ---- 13 提示词专项测试测出: 配角攻受/百合显式词也要本类分数支持才硬判 ----
rep("        } else if (allowed['GL'] && (ev.yuri || (leadFemale && playerFemale && scores['GL'] >= 40))) { /*v74 GL误分修*/",
    "        } else if (allowed['GL'] && ((ev.yuri && scores['GL'] >= 25) || (leadFemale && playerFemale && scores['GL'] >= 40))) { /*v74 GL误分修+配角百合不硬判*/",
    1,'yuri score gate')
rep("        } else if (allowed['BL'] && (ev.blExplicit || (leadMale && playerMale && scores['BL'] >= 40))) { /*v74 BL误分修:BG92/BL5不再硬判BL*/",
    "        } else if (allowed['BL'] && ((ev.blExplicit && scores['BL'] >= 25) || (leadMale && playerMale && scores['BL'] >= 40))) { /*v74 BL误分修+配角攻受不硬判*/",
    1,'blExplicit score gate')
assert 'mufy' not in src.lower() and 'localhost' not in src
write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
man=json.loads(read('manifest.json'));man['version']='8.3.74';write('manifest.json',json.dumps(man,ensure_ascii=False,indent=2)+'\n')
ver=json.loads(read('versions.json'));ver['beta']='8.3.74';assert ver['stable']=='8.3.41'
ver['history']=[h for h in ver['history'] if h['version']!='8.3.74']
for h in ver['history']:
    if h['version']=='8.3.73':h['ref']='v8.3.73'
ver['history'].insert(0,{'version':'8.3.74','date':'2026-12-15','ref':'main','feature':FEATURE,'notes':'加强版：'+CL.split('：',1)[1]})
write('versions.json',json.dumps(ver,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
if '## v8.3.74 更新' not in readme:
    readme=readme.replace('## v8.3.73 更新','## v8.3.74 更新\n\n'+CL+'\n\n## v8.3.73 更新',1)
    write('README.md',readme)
os.makedirs(os.path.join(ROOT,'backups/v8.3.74'),exist_ok=True)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.74',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.73.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.73'" in o:return src
    return o
sj=swap(sj)
if isinstance(sj,dict) and 'name' in sj:sj['name']='角色卡抽卡 v8.3.74'
write('酒馆助手脚本-角色卡抽卡v8.3.74.json',json.dumps(sj,ensure_ascii=False,indent=2))
print('v74 done')
