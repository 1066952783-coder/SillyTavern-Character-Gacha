#!/usr/bin/env python3
# v8.3.82 尝鲜: 美化杂交/字体显示不全/按钮挤压重叠 + 流畅
import json, os, re, shutil
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.81';" in src
FEATURE='美化不杂交/字体显示全/按钮不挤压/流畅'
CL=("v8.3.82（尝鲜版）：真机截图 UI 大修——"
"①美化杂交修好：粉色主题里冒绿按钮、宜忌签永远绿红、收藏筛选永远薄荷绿，都是旧颜色写死没跟主题，这版按钮/标签/输入框/宜忌签/版本徽章全部跟当前美化走，换哪套是哪套；"
"②字体显示不全修好：玩后感池七个按钮以前挤一行互相重叠、字被裁掉一半，这版自动换行排整齐，每个池名和张数都完整；收藏星级筛选同样换行不再藏到右边；"
"③长按钮字不再被裁：「让副 API 解今日运势（没配也能本地解）」这类长字以前右边被切掉，这版自动换行完整显示，占卜三个模式按钮等宽不挤；"
"④折叠抽屉标题和副标题不再挤压重叠，长标题自动让位换行；"
"⑤流畅：去掉两处横向滚动条的合成层，样式只注入一次不加巡逻，滑动更轻。推荐稳定版还是 v8.3.77 不动。小窗还是删的。")
src=src.replace("var VERSION='8.3.81';","var VERSION='8.3.82';",1)
src=src.replace("var CHANGELOG = 'v8.3.81（尝鲜版）：","var CHANGELOG = '"+CL+"v8.3.81（尝鲜版）：",1)
old_fb=re.search(r"(\{ version: VERSION, date: '2026-12-16', ref: 'main', feature: ')([^']*)(', notes: ')([^']*)(' \},)",src)
assert old_fb,'fallback81'
new_fb=("{ version: VERSION, date: '2026-12-16', ref: 'main', feature: '"+FEATURE+"', notes: '尝鲜版："+CL.split('：',1)[1]+"' },\n"
"            { version: '8.3.81', date: '2026-12-16', ref: 'v8.3.81', feature: '"+old_fb.group(2)+"', notes: '"+old_fb.group(4)+"' },")
src=src[:old_fb.start()]+new_fb+src[old_fb.end():]
anchor="    var CHANGELOG_FEATURES = {\n"; assert anchor in src
src=src.replace(anchor,anchor+"        '8.3.82': '"+FEATURE+"',\n",1)

def rep(old,new,cnt=1,label=''):
    global src
    assert old in src, label or old[:100]
    src=src.replace(old,new,cnt)
def repall(old,new,label=''):
    global src
    assert old in src, label or old[:100]
    src=src.replace(old,new)

# ---- 1 美化杂交: 基础按钮/标签/输入框全走主题变量, 不再写死薄荷绿 ----
rep("chip: 'display:inline-block;padding:5px 11px;margin:0 6px 6px 0;border-radius:999px;background:rgba(255,255,255,.75);border:1px solid rgba(140,190,165,.45);font-size:13px;white-space:nowrap;color:#4a5a50;',",
    "chip: 'display:inline-block;padding:5px 11px;margin:0 6px 6px 0;border-radius:var(--g-chip-radius,999px);background:var(--g-chip-bg,rgba(255,255,255,.75));border:1px solid var(--g-chip-border,rgba(140,190,165,.45));font-size:13px;color:var(--g-chip-color,#4a5a50);',",1,'S.chip theme')
rep("tabActive: 'flex:1 1 0;min-width:0;min-height:44px;padding:11px 0;border-radius:999px;border:none;background:linear-gradient(135deg,#3fae87,#7cc7a5);color:#fff;",
    "tabActive: 'flex:1 1 0;min-width:0;min-height:44px;padding:11px 0;border-radius:999px;border:none;background:var(--g-tab-on,linear-gradient(135deg,#3fae87,#7cc7a5));color:var(--g-tab-on-color,#fff);",1,'S.tabActive theme')
rep("btn: 'padding:12px 16px;border-radius:14px;border:1px solid rgba(140,190,165,.55);background:rgba(255,255,255,.85);color:#3d5a4c;font-size:15px;white-space:nowrap;',",
    "btn: 'padding:12px 16px;border-radius:var(--g-btn-radius,14px);border:1px solid var(--g-btn-border,rgba(140,190,165,.55));background:var(--g-btn-bg,rgba(255,255,255,.85));color:var(--g-btn-color,#3d5a4c);font-size:15px;',",1,'S.btn theme')
rep("btnPrimary: 'padding:14px 16px;border-radius:14px;border:none;background:var(--g-primary,linear-gradient(135deg,#ffab7a,#ff7e8a));color:var(--g-primary-color,#fff);font-size:16px;font-weight:800;white-space:nowrap;box-shadow:0 3px 10px rgba(255,140,120,.35);',",
    "btnPrimary: 'padding:14px 16px;border-radius:var(--g-btn-radius,14px);border:none;background:var(--g-primary,linear-gradient(135deg,#ffab7a,#ff7e8a));color:var(--g-primary-color,#fff);font-size:16px;font-weight:800;',",1,'S.btnPrimary nowrap/shadow')
rep("btnViolet: 'padding:14px 16px;border-radius:14px;border:none;background:linear-gradient(135deg,#3fae87,#6fc7a8);color:#fff;font-size:16px;font-weight:800;white-space:nowrap;box-shadow:0 3px 10px rgba(63,174,135,.32);',",
    "btnViolet: 'padding:14px 16px;border-radius:var(--g-btn-radius,14px);border:none;background:var(--g-primary,linear-gradient(135deg,#3fae87,#6fc7a8));color:var(--g-primary-color,#fff);font-size:16px;font-weight:800;',",1,'S.btnViolet theme')
rep("input: 'width:100%;box-sizing:border-box;padding:11px 12px;border-radius:12px;border:1px solid rgba(140,190,165,.55);background:#fff;color:#222;font-size:15px;margin:5px 0 12px;',",
    "input: 'width:100%;max-width:100%;box-sizing:border-box;padding:11px 12px;border-radius:var(--g-input-radius,12px);border:1px solid var(--g-input-border,rgba(140,190,165,.55));background:var(--g-input-bg,#fff);color:var(--g-input-color,#222);font-size:15px;margin:5px 0 12px;',",1,'S.input theme')

# ---- 2 玩后感池: 换行不挤压重叠 ----
rep("return '<button data-review-pool78=\"' + p[0] + '\" style=\"' + (on ? S.btnPrimary : S.btn) + 'padding:8px 13px;font-size:13.5px;white-space:nowrap;\"",
    "return '<button data-review-pool78=\"' + p[0] + '\" style=\"' + (on ? S.btnPrimary : S.btn) + 'flex:1 1 30%;min-width:0;padding:9px 8px;font-size:13.5px;line-height:1.4;\"",
    1,'rvpool btn wrap')
rep("? '<button style=\"' + S.btn + 'padding:8px 13px;font-size:13.5px;white-space:nowrap;\" onclick=\"window.__gachaReviewPool78(\\'\\',\\'' + (mode || 'draw') + '\\')\">不用玩后感池</button>' : '';",
    "? '<button style=\"' + S.btn + 'flex:1 1 30%;min-width:0;padding:9px 8px;font-size:13.5px;line-height:1.4;\" onclick=\"window.__gachaReviewPool78(\\'\\',\\'' + (mode || 'draw') + '\\')\">不用玩后感池</button>' : '';",
    1,'rvpool clear wrap')
rep("return '<div class=\"g78-rvpool\" data-review-pools78=\"1\" style=\"display:flex;gap:7px;flex-wrap:nowrap;overflow-x:auto;padding:2px 0 8px;margin-bottom:4px;-webkit-overflow-scrolling:touch;\">' + btns + clear + '</div>';",
    "return '<div class=\"g78-rvpool\" data-review-pools78=\"1\" style=\"display:flex;gap:7px;flex-wrap:wrap;padding:2px 0 8px;margin-bottom:4px;\">' + btns + clear + '</div>';",
    1,'rvpool container wrap')

# ---- 3 收藏筛选: 换行 + 跟主题 ----
rep("var ownedBar = '<div style=\"display:flex;flex-wrap:nowrap;overflow-x:auto;gap:7px;margin-bottom:12px;padding-bottom:4px;-webkit-overflow-scrolling:touch;\">'",
    "var ownedBar = '<div style=\"display:flex;flex-wrap:wrap;gap:7px;margin-bottom:12px;padding-bottom:4px;\">'",1,'ownedBar wrap')
rep("return '<button style=\"flex:none;padding:8px 15px;border-radius:999px;font-size:14px;font-weight:700;white-space:nowrap;border:1px solid rgba(140,190,165,.55);' + (on ? 'background:linear-gradient(135deg,#3fae87,#7cc7a5);color:#fff;' : 'background:#fff;color:#3d5a4c;')",
    "return '<button style=\"flex:1 1 30%;min-width:0;padding:8px 10px;border-radius:999px;font-size:14px;font-weight:700;line-height:1.4;border:1px solid var(--g-chip-border,rgba(140,190,165,.55));' + (on ? 'background:var(--g-primary,#3fae87);color:var(--g-primary-color,#fff);' : 'background:var(--g-chip-bg,#fff);color:var(--g-chip-color,#3d5a4c);')",
    1,'owned filter theme/wrap')
rep("'<button style=\"flex:none;padding:8px 15px;border-radius:999px;font-size:14px;font-weight:700;white-space:nowrap;border:1px solid rgba(255,140,120,.55);' + (ownedSortRating ? 'background:linear-gradient(135deg,#ffab7a,#ff7e8a);color:#fff;' : 'background:#fff;color:#8a5a4a;')",
    "'<button style=\"flex:1 1 30%;min-width:0;padding:8px 10px;border-radius:999px;font-size:14px;font-weight:700;line-height:1.4;border:1px solid var(--g-chip-border,rgba(255,140,120,.55));' + (ownedSortRating ? 'background:var(--g-primary,#ffab7a);color:var(--g-primary-color,#fff);' : 'background:var(--g-chip-bg,#fff);color:var(--g-chip-color,#8a5a4a);')",
    1,'owned sort theme/wrap')

# ---- 4 占卜模式按钮等宽不挤 + 宜忌签跟占卜配色 ----
repall("return '<button style=\"flex:1;padding:11px 6px;",
       "return '<button style=\"flex:1 1 0;min-width:0;white-space:normal;line-height:1.4;padding:11px 6px;",'modeBtn min-width')
repall("tf.yi.map(function (x) { return chip(x, '#e2f3e9', '#1f6b4a', '#a9dcc2'); })",
       "tf.yi.map(function (x) { return chip(x, c.bg, c.ink, c.line); })",'yi chip theme')
repall("tf.ji.map(function (x) { return chip(x, '#fbe9e4', '#a03d2c', '#f0c0b2'); })",
       "tf.ji.map(function (x) { return chip(x, c.card, c.sub, c.line); })",'ji chip theme')
rep("color:#2e8b6e;font-weight:900;margin-right:6px;","color:' + c.gold + ';font-weight:900;margin-right:6px;",1,'yi label theme')
rep("color:#c05a4a;font-weight:900;margin-right:6px;","color:' + c.sub + ';font-weight:900;margin-right:6px;",1,'ji label theme')

# ---- 5 分类补救横幅 + 版本徽章跟主题 ----
rep("'<div class=\"gacha-banner-primary\" style=\"background:linear-gradient(135deg,#57b98d,#2f8f6e);color:#fff;",
    "'<div class=\"gacha-banner-primary\" style=\"background:var(--g-primary,#57b98d);color:var(--g-primary-color,#fff);",1,'classify banner theme')
rep("background:#fff;color:#1d6b52;","background:var(--g-btn-bg,#fff);color:var(--g-accent,#1d6b52);",1,'classify banner btn theme')
for old,new in [
 ("background:#dff3e8;color:#1e6b4a;","background:var(--g-chip-bg,#dff3e8);color:var(--g-chip-color,#1e6b4a);border:1px solid var(--g-chip-border,transparent);"),
 ("background:#ffe4ef;color:#a12c5c;","background:var(--g-chip-bg,#ffe4ef);color:var(--g-chip-color,#a12c5c);border:1px solid var(--g-chip-border,transparent);"),
 ("background:#fdf0d8;color:#8a5a10;","background:var(--g-chip-bg,#fdf0d8);color:var(--g-chip-color,#8a5a10);border:1px solid var(--g-chip-border,transparent);"),
 ("background:#f3e8f7;color:#6b3a7a;","background:var(--g-chip-bg,#f3e8f7);color:var(--g-chip-color,#6b3a7a);border:1px solid var(--g-chip-border,transparent);"),
]:
    rep(old,new,1,'tier badge theme '+old[:20])

# ---- 6 v82 压轴样式: 按钮长字换行/折叠不挤/芯片不裁/流畅 ----
v82_css = """
    // ================= v8.3.82 美化不杂交/字体显示全/按钮不挤压 =================
    function ensureV82Style(){
    try{
    var el=hostDoc.getElementById('gacha-v82-style');
    if(el&&el.dataset&&el.dataset.v===VERSION)return el;
    if(!el){el=hostDoc.createElement('style');el.id='gacha-v82-style';}
    if(el.dataset)el.dataset.v=VERSION;
    el.textContent=[
    /*长按钮字换行完整显示, 不再右边被裁; 盒模型锁死不溢出*/
    'html body #gacha-modal button{white-space:normal!important;overflow-wrap:break-word;max-width:100%;box-sizing:border-box;line-height:1.45;}',
    'html body #gacha-modal .gacha-tabbar .gacha-tab{white-space:normal!important;min-width:0!important;}',
    'html body #gacha-modal input,html body #gacha-modal textarea,html body #gacha-modal select{max-width:100%!important;box-sizing:border-box!important;}',
    /*玩后感池换行排整齐, 不挤一行重叠*/
    'html body #gacha-modal .g78-rvpool{display:flex!important;flex-wrap:wrap!important;overflow:visible!important;}',
    'html body #gacha-modal .g78-rvpool button{flex:1 1 30%!important;min-width:0!important;}',
    /*折叠抽屉标题/副标题不挤压: 副标题不够宽就换到下一行*/
    'html body #gacha-modal .g78-fold>summary{flex-wrap:wrap!important;}',
    'html body #gacha-modal .g78-fold-t{flex:0 1 auto!important;min-width:0!important;overflow-wrap:break-word;}',
    'html body #gacha-modal .g78-fold-s{flex:1 1 150px!important;min-width:0!important;overflow-wrap:break-word;}',
    /*头部 chips 长字换行不裁*/
    'html body #gacha-modal .gacha-chips span{white-space:normal!important;overflow-wrap:break-word;max-width:100%;box-sizing:border-box;}',
    /*流畅: 行容器不建横向滚动层, 图片不拖拽重绘*/
    'html body #gacha-modal img{-webkit-user-drag:none;user-select:none;}'
    ].join('');
    (hostDoc.head||hostDoc.documentElement).appendChild(el);
    return el;
    }catch(e){return null;}}
    ensureV82Style();
    hostWindow.__gachaV82Internals={ensureV82Style:ensureV82Style,state:state};
"""
anchor82="    // ================= v8.3.81"
assert anchor82 in src
src=src.replace(anchor82, v82_css+"\n"+anchor82,1)

write('gacha-v3.js',src)
write('gacha-main.js',src); write('index.js',src)
man=json.loads(read('manifest.json')); man['version']='8.3.82'
write('manifest.json',json.dumps(man,ensure_ascii=False,indent=2)+'\n')
vj=json.loads(read('versions.json'))
assert vj['stable']=='8.3.77' and vj['beta']=='8.3.81'
vj['beta']='8.3.82'
vj['history'].insert(0,{"version":"8.3.82","date":"2026-12-16","ref":"main","feature":FEATURE,"notes":"尝鲜版："+CL.split('：',1)[1]})
write('versions.json',json.dumps(vj,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
write('README.md',"## v8.3.82 更新\n\n"+CL+"\n\n"+readme)
bk=os.path.join(ROOT,'backups','v8.3.82'); os.makedirs(bk,exist_ok=True)
for f in ['gacha-main.js','index.js','manifest.json','versions.json','README.md']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(bk,f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.81.json'))
def swap_code(o):
    if isinstance(o,dict): return {k:swap_code(v) for k,v in o.items()}
    if isinstance(o,list): return [swap_code(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.81'" in o: return src
    if isinstance(o,str): return o.replace('8.3.81','8.3.82')
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.82.json',json.dumps(swap_code(sj),ensure_ascii=False,indent=2))

# ---- mock ----
mock=read('test-env/mock-test.js')
pairs=[
 ("当前版本 v8.3.81","当前版本 v8.3.82"),
 ("当前版本 <b>v8.3.81</b>","当前版本 <b>v8.3.82</b>"),
 ('"var VERSION=\'8.3.81\'"','"var VERSION=\'8.3.82\'"'),
 ("cl53[0].version === '8.3.81' && cl53[1].version === '8.3.80'","cl53[0].version === '8.3.82' && cl53[1].version === '8.3.81'"),
 ("bk60.version === '8.3.81'","bk60.version === '8.3.82'"),
 ("setItem('gacha_version_lock','8.3.81')","setItem('gacha_version_lock','8.3.82')"),
 ("V72.versionLock() === '8.3.81'","V72.versionLock() === '8.3.82'"),
 ("FI.FALLBACK_VERSIONS.beta === '8.3.81'","FI.FALLBACK_VERSIONS.beta === '8.3.82'"),
 ("vjson.beta === '8.3.81'","vjson.beta === '8.3.82'"),
 ("ord53.top[1].version === '8.3.81'","ord53.top[1].version === '8.3.82'"),
 ("!ord53.rest.some(h => h.version === '8.3.77' || h.version === '8.3.81')","!ord53.rest.some(h => h.version === '8.3.77' || h.version === '8.3.82')"),
 ("const iStable53 = vc53.indexOf('data-version-row=\"8.3.77\"'), iBeta53 = vc53.indexOf('data-version-row=\"8.3.81\"');",
  "const iStable53 = vc53.indexOf('data-version-row=\"8.3.77\"'), iBeta53 = vc53.indexOf('data-version-row=\"8.3.82\"');"),
 ("!vc53.includes('data-gacha-arg=\"8.3.81\"')","!vc53.includes('data-gacha-arg=\"8.3.82\"')"),
 ("notice78.includes('尝鲜版 v8.3.81')","notice78.includes('尝鲜版 v8.3.82')"),
]
for a,b in pairs:
    assert a in mock,'mock pair '+a
    mock=mock.replace(a,b,1)
anchor_mock=" // ---- v8.3.63b"; assert anchor_mock in mock
v82_test=r"""
// ---- v8.3.82 美化不杂交/字体显示全/按钮不挤压 ----
const V82 = host.__gachaV82Internals;
assert(!!V82 && typeof V82.ensureV82Style === 'function', 'v82内部接口在');
const css82 = host.document.getElementById('gacha-v82-style').textContent;
assert(css82.includes('#gacha-modal button{white-space:normal!important'), 'v82长按钮字换行不裁');
assert(css82.includes('.g78-rvpool{display:flex!important;flex-wrap:wrap!important'), 'v82玩后感池换行不重叠');
assert(css82.includes('.g78-fold-s{flex:1 1 150px!important'), 'v82折叠副标题不挤压');
assert(!src46.includes("btnViolet: 'padding:14px 16px;border-radius:14px;border:none;background:linear-gradient(135deg,#3fae87"), 'v82主按钮不写死绿');
assert(src46.includes("background:var(--g-primary,linear-gradient(135deg,#3fae87,#6fc7a8))"), 'v82btnViolet跟主题');
assert(!src46.includes("chip(x, '#e2f3e9'"), 'v82宜签不写死绿');
assert(!src46.includes('flex-wrap:nowrap;overflow-x:auto;gap:7px;margin-bottom:12px'), 'v82收藏筛选换行不藏右边');
host.__gachaTab('draw'); await sleep(40);
const rv82 = host.document.querySelector('[data-review-pools78]');
assert(!!rv82 && rv82.textContent.includes('五星池') && rv82.textContent.includes('还没写玩后感池'), 'v82玩后感池名完整');
host.__gachaTab('fortune'); await sleep(40);
const fort82 = host.document.getElementById('gacha-modal').textContent;
assert(fort82.includes('古代算卦') && fort82.includes('让副 API 解今日运势'), 'v82占卜按钮字完整');
host.__gachaTab('draw'); await sleep(40);

 // ---- v8.3.63b"""
mock=mock.replace(anchor_mock,v82_test,1)
write('test-env/mock-test.js',mock)
print('v82 done')
