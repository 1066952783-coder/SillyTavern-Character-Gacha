#!/usr/bin/env python3
# v8.3.83 尝鲜: 分类提示词互斥打分+自信字段, 可疑/待复核口径降噪
import json, os, re, shutil
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.82';" in src
FEATURE='分类提示词互斥打分/可疑待复核降噪'
CL=("v8.3.83（尝鲜版）：分类可疑数为什么复核完还那么高，这版从提示词和口径两头治——"
"①查清截图那种464张的根源：旧版把所有BL/GL/多人群像/系统工具一律算可疑，复核判得再对、只要还是非BG就又回名单，待复核同判也不消，永远清不完（v74已修这层）；"
"②剩下的是分数重叠：以前五项分各打各的，多人群像卡BG也给60、系统恋爱卡系统也给45，分差拉不开就全标待复核。这版提示词改互斥概率：五项分加起来约100、只有最终大类能高分，恋爱对象1个时多人群像不许超过10、2个以上时BG/BL/GL不许超过25、有恋爱主角时系统工具不许超过20；"
"③玩家性别没写清不许五五开：单个男主/女主又没有同性恋爱证据时默认BG高分、BL/GL低分，不再BG55/BL50一起标待复核；"
"④每张多报一个自信高/中/低，证据必须引用称呼或关系原词；自信低才标待复核，自信高且分差够不再误标；"
"⑤旧待复核里其实判得有把握的，更新完直接移出可疑名单不用再跑一遍；真拿不准的才留。推荐稳定版还是 v8.3.77 不动。小窗还是删的。")
src=src.replace("var VERSION='8.3.82';","var VERSION='8.3.83';",1)
src=src.replace("var CHANGELOG = 'v8.3.82（尝鲜版）：","var CHANGELOG = '"+CL+"v8.3.82（尝鲜版）：",1)
old_fb=re.search(r"(\{ version: VERSION, date: '2026-12-16', ref: 'main', feature: ')([^']*)(', notes: ')([^']*)(' \},)",src)
assert old_fb,'fallback82'
new_fb=("{ version: VERSION, date: '2026-12-16', ref: 'main', feature:'"+FEATURE+"', notes: '尝鲜版："+CL.split('：',1)[1]+"' },\n"
"            { version: '8.3.82', date: '2026-12-16', ref: 'v8.3.82', feature: '"+old_fb.group(2)+"', notes: '"+old_fb.group(4)+"' },")
# fix spacing to match style
new_fb=new_fb.replace("feature:'","feature: '")
src=src[:old_fb.start()]+new_fb+src[old_fb.end():]
anchor="    var CHANGELOG_FEATURES = {\n"; assert anchor in src
src=src.replace(anchor,anchor+"        '8.3.83': '"+FEATURE+"',\n",1)

def rep(old,new,cnt=1,label=''):
    global src
    assert old in src, label or old[:120]
    src=src.replace(old,new,cnt)

# ---- 1 decide: 自信字段 + 待复核只留真拿不准 ----
rep("""        var sorted = BIG_CATS.map(function (c) { return scores[c]; }).sort(function (a, b) { return b - a; });
        var diff = sorted[0] - (sorted[1] || 0);
        var evidence = String(ai.evidence || '').trim();
        var needReview = evidence.length < 4 || (!hardStrong && (diff < 15 || scores[big] < 55));
        return { big: big, scores: scores, lead: lead, player: player, love: love, why: why, needReview: needReview, diff: diff, hardStrong: hardStrong }; /*v74*/""",
"""        var sorted = BIG_CATS.map(function (c) { return scores[c]; }).sort(function (a, b) { return b - a; });
        var diff = sorted[0] - (sorted[1] || 0);
        var evidence = String(ai.evidence || '').trim();
        var confidence83 = /高/.test(String(ai.confidence || '')) ? '高' : (/低/.test(String(ai.confidence || '')) ? '低' : '中'); /*v83自信字段*/
        var explicit83 = !!(ev.blExplicit || ev.yuri || ev.multiStrong || ev.femalePlayer || ev.malePlayer || systemEvidence);
        var otherMax83 = 0;
        BIG_CATS.forEach(function (c) { if (c !== big && allowed[c] && scores[c] > otherMax83) otherMax83 = scores[c]; });
        var margin83 = scores[big] - otherMax83;
        var needReview;
        if (confidence83 === '低' && !explicit83) needReview = true;
        else if (hardStrong) needReview = !explicit83 && otherMax83 >= scores[big] + 30; /*v83硬判与分数强烈矛盾才待复核,明确证据不误标*/
        else if (confidence83 === '高' && scores[big] >= 60 && margin83 >= 15) needReview = false; /*v83自信高分差够不误标*/
        else needReview = (evidence.length < 4 && !explicit83) || margin83 < 15 || scores[big] < 55;
        return { big: big, scores: scores, lead: lead, player: player, love: love, why: why, needReview: needReview, diff: diff, hardStrong: hardStrong, confidence: confidence83, margin: margin83 }; /*v83*/""",
label='decide83')

# ---- 2 parse 自信 ----
rep("var out = { idx: Number(m[1]), scores: null, leadGender: '', playerGender: '', loveCount: 0, evidence: '', genre: [], persona: [], title: '' };",
    "var out = { idx: Number(m[1]), scores: null, leadGender: '', playerGender: '', loveCount: 0, evidence: '', confidence: '', genre: [], persona: [], title: '' }; /*v83*/",
    label='parse-out83')
rep("""            } else if (/^证据/.test(p)) {""",
"""            } else if (/^自信/.test(p)) {
                out.confidence = p.replace(/^自信(度)?\\s*[:：]?\\s*/, '').slice(0, 4); /*v83*/
            } else if (/^证据/.test(p)) {""",
label='parse-conf83')

# ---- 3 apply 存自信 ----
rep("diff: dec.diff, hard: dec.hardStrong ? 1 : 0,",
    "diff: dec.diff, hard: dec.hardStrong ? 1 : 0, conf: dec.confidence || '', /*v83*/",
    label='apply-conf83')

# ---- 4 口径: 高置信旧待复核直接移出, 门槛按互斥分校准 ----
rep("""        return mine >= 65 && (mine - second) >= 20;
    }""",
"""        return (mine >= 60 && (mine - second) >= 15) || (j.hard && mine >= 50 && (mine - second) >= 10) || (j.conf === '高' && mine >= 60); /*v83互斥分校准*/
    }""",
label='confident83')
rep("""        if (sum.judge && sum.judge.confirmed) return false;
        if (sum.judge && sum.judge.review) return true;""",
"""        if (sum.judge && sum.judge.confirmed) return false;
        if (judgeConfident74(sum)) return false; /*v83旧待复核里判得有把握的直接移出,不用再跑*/
        if (sum.judge && sum.judge.review) return true;""",
label='susp83')

# ---- 5 提示词: 互斥概率+上限+未知不五五开+自信 ----
rep("var fmt = '序号|BG=分,BL=分,GL=分,多人群像=分,系统工具卡=分|主角:男/女/多/无|玩家:男/女/未知|恋爱对象:人数|证据:15字内|题材:标签|人设:标签';",
    "var fmt = '序号|BG=分,BL=分,GL=分,多人群像=分,系统工具卡=分|主角:男/女/多/无|玩家:男/女/未知|恋爱对象:人数|自信:高/中/低|证据:20字内|题材:标签|人设:标签'; /*v83*/",
    label='fmt83')
old_rules_start = src.index("        var rules = '判定顺序")
old_rules_end = src.index("\n", old_rules_start)
new_rules = ("        var rules = '判定顺序：先定主角性别、玩家性别、恋爱对象人数，再打五项分，每张独立判不许抄上一张。玩家性别只看文本对玩家的称呼（称玩家夫人/小姐/老婆/她=女，称玩家先生/他/男朋友=男），配角是小姐/夫人/男朋友不算玩家性别，没写清填未知不许猜。'"
" + '定义：BG=男女恋爱（男主+女性玩家，或女主+男性玩家）；BL=男男恋爱（双男主/攻受/男主+男性玩家）；GL=女女恋爱（双女主/百合/女主+女性玩家）；多人群像=2个以上可攻略恋爱对象都有感情线（修罗场/多男主可攻略），普通多配角/家人朋友多不算；系统工具卡=没有恋爱主角、只有系统/面板/工具功能，带系统设定的男主女主恋爱卡不算系统工具。恋爱对象只数可攻略的，配角家人朋友不数。'"
" + '五项分是互斥概率、加起来约100，只有最终大类能高分，其余压低：最符合75-95、第二名不许超过25、明显不是0-10；真拿不准才让前两名接近并填自信:低。硬上限：恋爱对象1个时多人群像≤10；恋爱对象2个以上且都可攻略时多人群像最高、BG/BL/GL≤25；有恋爱主角时系统工具卡≤20；恋爱对象0个且无恋爱主角时BG/BL/GL≤15。'"
" + '玩家未知不许五五开：单个男主或单个女主、又没有双男主/攻受/双女主/百合证据时，默认BG=80上下、BL和GL≤10、自信:中，不要BG55/BL50。输出前自查：最高分那类必须和主角/玩家性别、恋爱对象人数对得上，对不上就改分。证据20字内引用性别或关系的原词，如称玩家夫人、双女主百合、三位可攻略、玩家性别未写。'; /*v83提示词互斥*/")
src = src[:old_rules_start] + new_rules + src[old_rules_end:]

# level>=1 简化版同步互斥口径
rep("'给角色卡分类，每张一行，格式：' + fmt + '。五项分各0-100，最符合80-100、明显不是0-15。' + rules +",
    "'给角色卡分类，每张一行，格式：' + fmt + '。五项分互斥加起来约100，只有最终大类高分。' + rules + /*v83*/",
    label='prompt-l1-83')
rep("'。五项分各0-100独立打：最符合80-100，有点像30-60，明显不是0-15。证据15字内，不要用|符号。' + rules +",
    "'。五项分互斥概率加起来约100：最符合75-95，第二名≤25，明显不是0-10。证据20字内，不要用|符号。' + rules + /*v83*/",
    label='prompt-l0-83')
rep("'例：将军称玩家夫人→BG=92,BL=2,GL=0,主角:男,玩家:女,恋爱对象:1；女主师姐称玩家师弟→BG=90,GL=3,主角:女,玩家:男；学姐与女性玩家百合→GL=90,BG=5；双男主攻受→BL=92,BG=4；三位男主都可攻略→多人群像=90,BG=35,恋爱对象:3；男主带任务系统谈恋爱→BG=88,系统工具卡=20；只有任务系统面板无恋爱主角→系统工具卡=92,恋爱对象:0；配角是小姐但玩家性别没写→玩家:未知,不许因为小姐就判BG或GL。' + /*v74提示词精确*/",
    "'例：将军称玩家夫人→BG=92,BL=2,GL=0,多人群像=3,系统工具卡=3,主角:男,玩家:女,恋爱对象:1,自信:高；女主师姐称玩家师弟→BG=90,GL=3,主角:女,玩家:男,自信:高；学姐与女性玩家百合→GL=90,BG=5,自信:高；双男主攻受→BL=92,BG=4,自信:高；三位男主都可攻略→多人群像=85,BG=10,恋爱对象:3,自信:高；男主带任务系统谈恋爱→BG=85,系统工具卡=10,自信:高；只有任务系统面板无恋爱主角→系统工具卡=92,恋爱对象:0,自信:高；单个男主、玩家性别没写、无攻受证据→BG=80,BL=8,GL=2,玩家:未知,自信:中,不许五五开；配角是小姐但玩家性别没写→玩家:未知,不许因为小姐就判BG或GL。' + /*v83提示词互斥*/",
    label='prompt-examples83')

# ---- 6 UI 文案 + internals ----
rep("（人工复核过的不算，AI判得有把握的非BG也不算可疑了）。点下面只重查这些卡：复核和之前判得一样就自动确认移出名单，以后不再回来，不用反复复核。",
    "（人工复核过的不算，AI判得有把握的也不算可疑，旧待复核里有把握的已自动移出）。点下面只重查这些真拿不准的卡：复核和之前判得一样就自动确认移出名单，以后不再回来，不用反复复核。 /*v83*/",
    label='ui83')
rep("judgeConfident74: judgeConfident74, cardClassifyText: cardClassifyText,",
    "judgeConfident74: judgeConfident74, classifyPrompt: classifyPrompt, cardClassifyText: cardClassifyText, /*v83*/",
    label='internals83')

write('gacha-v3.js',src)
write('gacha-main.js',src); write('index.js',src)
man=json.loads(read('manifest.json')); man['version']='8.3.83'
write('manifest.json',json.dumps(man,ensure_ascii=False,indent=2)+'\n')
vj=json.loads(read('versions.json'))
assert vj['stable']=='8.3.77' and vj['beta']=='8.3.82'
vj['beta']='8.3.83'
vj['history'].insert(0,{"version":"8.3.83","date":"2026-12-16","ref":"main","feature":FEATURE,"notes":"尝鲜版："+CL.split('：',1)[1]})
write('versions.json',json.dumps(vj,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
write('README.md',"## v8.3.83 更新\n\n"+CL+"\n\n"+readme)
bk=os.path.join(ROOT,'backups','v8.3.83'); os.makedirs(bk,exist_ok=True)
for f in ['gacha-main.js','index.js','manifest.json','versions.json','README.md']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(bk,f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.82.json'))
def swap_code(o):
    if isinstance(o,dict): return {k:swap_code(v) for k,v in o.items()}
    if isinstance(o,list): return [swap_code(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.82'" in o: return src
    if isinstance(o,str): return o.replace('8.3.82','8.3.83')
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.83.json',json.dumps(swap_code(sj),ensure_ascii=False,indent=2))

# ---- mock ----
mock=read('test-env/mock-test.js')
pairs=[
 ("当前版本 v8.3.82","当前版本 v8.3.83"),
 ("当前版本 <b>v8.3.82</b>","当前版本 <b>v8.3.83</b>"),
 ("FI.FALLBACK_VERSIONS.beta === '8.3.82'","FI.FALLBACK_VERSIONS.beta === '8.3.83'"),
 ("vjson.beta === '8.3.82'","vjson.beta === '8.3.83'"),
 ("src46.includes(\"var VERSION='8.3.82'\")","src46.includes(\"var VERSION='8.3.83'\")"),
 ("cl53[0].version === '8.3.82' && cl53[1].version === '8.3.81'","cl53[0].version === '8.3.83' && cl53[1].version === '8.3.82'"),
 ("ord53.top[1].version === '8.3.82'","ord53.top[1].version === '8.3.83'"),
 ("!ord53.rest.some(h => h.version === '8.3.77' || h.version === '8.3.82')","!ord53.rest.some(h => h.version === '8.3.77' || h.version === '8.3.83')"),
 ('data-version-row=\\"8.3.82\\"','data-version-row=\\"8.3.83\\"'),
 ('data-gacha-arg=\\"8.3.82\\"','data-gacha-arg=\\"8.3.83\\"'),
 ("bk60.version === '8.3.82'","bk60.version === '8.3.83'"),
 ("尝鲜版 v8.3.82","尝鲜版 v8.3.83"),
]
for a,b in pairs:
    assert a in mock,'mock pair '+a
    mock=mock.replace(a,b,1)
anchor_mock=" // ---- v8.3.63b"; assert anchor_mock in mock
v83_test=r"""
// ---- v8.3.83 分类提示词互斥+可疑待复核降噪 ----
const CI83 = host.__gachaClassifyInternals;
const mk83 = (id, description) => ({ id, name: id, tags: [], description, personality: '', scenario: '', firstMes: '', bookText: '' });
const prompt83 = CI83.classifyPrompt(0);
assert(prompt83.includes('互斥概率') && prompt83.includes('加起来约100') && prompt83.includes('玩家未知不许五五开') && prompt83.includes('自信:高/中/低'), 'v83提示词互斥+未知不五五开+自信字段');
assert(prompt83.includes('恋爱对象1个时多人群像≤10') && prompt83.includes('有恋爱主角时系统工具卡≤20'), 'v83提示词硬上限防分数重叠');
const parsed83 = CI83.parseClassifyLine('0|BG=80,BL=8,GL=2,多人群像=5,系统工具卡=5|主角:男|玩家:未知|恋爱对象:1|自信:中|证据:玩家性别未写|题材:古风|人设:病娇');
assert(parsed83 && parsed83.confidence === '中', 'v83自信字段解析');
// 旧待复核里判得有把握的直接移出可疑(不用再跑), 真拿不准仍留
CI83.state.summaries['v83-old-conf'] = { tags:['BL'], manual:false, judge:{ s:[10,72,0,10,0], review:1 } };
CI83.state.summaries['v83-old-weak'] = { tags:['BL'], manual:false, judge:{ s:[45,52,0,0,0], review:1 } };
assert(!CI83.isSuspicious(mk83('v83-old-conf','x')), 'v83旧待复核高置信移出可疑');
assert(CI83.isSuspicious(mk83('v83-old-weak','x')), 'v83真拿不准仍可疑');
// 自信高+分差够不误标待复核; 自信低标待复核; 明确证据不因证据短误标
let dec83 = CI83.decideBigCat(mk83('v83-a','男主与玩家恋爱'), { scores:{BG:78,BL:10,GL:2,'多人群像':5,'系统工具卡':5}, leadGender:'男', playerGender:'未知', loveCount:1, confidence:'高', evidence:'男主恋爱线' });
assert(dec83.big === 'BG' && !dec83.needReview, 'v83自信高不误标待复核');
dec83 = CI83.decideBigCat(mk83('v83-b','身份不明'), { scores:{BG:45,BL:40,GL:5,'多人群像':5,'系统工具卡':5}, leadGender:'未知', playerGender:'未知', loveCount:1, confidence:'低', evidence:'证据不明' });
assert(dec83.needReview === true, 'v83自信低标待复核');
dec83 = CI83.decideBigCat(mk83('v83-c','双男主攻受'), { scores:{BG:4,BL:92,GL:0,'多人群像':2,'系统工具卡':2}, leadGender:'男', playerGender:'男', loveCount:1, confidence:'高', evidence:'攻受' });
assert(dec83.big === 'BL' && !dec83.needReview, 'v83明确攻受短证据不误标');
['v83-old-conf','v83-old-weak'].forEach(id=>delete CI83.state.summaries[id]);
host.__gachaTab('draw'); await sleep(40);

 // ---- v8.3.63b"""
mock=mock.replace(anchor_mock,v83_test,1)
write('test-env/mock-test.js',mock)
print('v83 done')
