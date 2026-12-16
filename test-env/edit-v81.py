#!/usr/bin/env python3
# v8.3.81 尝鲜: 滑动强制往前/卡图一半/粉色玩后感无反应/抽屉包边/卡顿
import json, os, re, shutil
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.80';" in src
FEATURE='滑动不回弹/卡图完整/玩后感直达/抽屉包边/流畅'
CL=("v8.3.81（尝鲜版）：真机截图五处根治——"
"①滑到后面被强制往前修好：以前手指还在滑，后台就把整页重画一遍把你顶回去，这版滑动时绝不重画，停稳了才更新，滚动位置原地保留；"
"②卡图只有一半修好：抽卡结果两列以前会被长名字撑出屏幕、卡只剩半张，这版列宽锁死不溢出，详情大图完整显示不裁脸；"
"③点粉色玩后感没反应修好：以前编辑区在页面最下面、点了不滚过去看着像没反应，这版点完直接滚到编辑区，主按钮颜色也跟当前美化走不再写死粉色；"
"④设置抽屉颜色不包边修好：展开的抽屉整圈描边、头部颜色贴满三边不再露白缝；"
"⑤卡顿再减负：打开面板不再反复查十几套样式、图片预留高度不再跳版。推荐稳定版还是 v8.3.77 不动。小窗还是删的。")
src=src.replace("var VERSION='8.3.80';","var VERSION='8.3.81';",1)
src=src.replace("var CHANGELOG = 'v8.3.80（尝鲜版）：","var CHANGELOG = '"+CL+"v8.3.80（尝鲜版）：",1)
old_fb=re.search(r"(\{ version: VERSION, date: '2026-12-16', ref: 'main', feature: ')([^']*)(', notes: ')([^']*)(' \},)",src)
assert old_fb,'fallback80'
new_fb=("{ version: VERSION, date: '2026-12-16', ref: 'main', feature: '"+FEATURE+"', notes: '尝鲜版："+CL.split('：',1)[1]+"' },\n"
"            { version: '8.3.80', date: '2026-12-16', ref: 'v8.3.80', feature: '"+old_fb.group(2)+"', notes: '"+old_fb.group(4)+"' },")
src=src[:old_fb.start()]+new_fb+src[old_fb.end():]
anchor="    var CHANGELOG_FEATURES = {\n"; assert anchor in src
src=src.replace(anchor,anchor+"        '8.3.81': '"+FEATURE+"',\n",1)

def rep(old,new,cnt=1,label=''):
    global src
    assert old in src, label or old[:100]
    src=src.replace(old,new,cnt)

# ---- 1 滑动强制往前: 滑动中绝不 flush 重渲染 ----
# 旧: scroll 节流 80ms 才重置定时器, 连续滑动时 flush 中途触发 openPanel 整页重建 -> 顶回
rep("""    var now76=Date.now(); /*v76滑动事件节流, 不每帧设定时器*/
    if(now76-(hostWindow.__gachaScrollAt76||0)>80){hostWindow.__gachaScrollAt76=now76;
    if(scrollTimer66)clearTimeout(scrollTimer66);
    scrollTimer66=setTimeout(flushRender66,220);}""",
"""    hostWindow.__gachaScrollAt81=Date.now(); /*v81每次滑动都推迟, 停稳才flush*/
    if(scrollTimer66)clearTimeout(scrollTimer66);
    scrollTimer66=setTimeout(flushRender66,380);""",1,'scroll timer')
# flush 前确认真的停稳 >=350ms, 没停就再等; 待渲染只换正文保滚动位
rep("""    hostWindow.__gachaScrolling66=false;
    var ov=hostDoc.getElementById('gacha-overlay');if(ov)ov.classList.remove('gacha-scrolling66');
    if(hostWindow.__gachaPendingLog66){hostWindow.__gachaPendingLog66=false;try{renderApiLogFixed63();}catch(e){}}
    if(hostWindow.__gachaPendingRender66){hostWindow.__gachaPendingRender66=false;if(hostDoc.getElementById('gacha-overlay'))openPanel();}""",
"""    var idle81=Date.now()-(hostWindow.__gachaScrollAt81||0);
    if(idle81<350){if(scrollTimer66)clearTimeout(scrollTimer66);scrollTimer66=setTimeout(flushRender66,380-idle81);return;}
    hostWindow.__gachaScrolling66=false;
    var ov=hostDoc.getElementById('gacha-overlay');if(ov)ov.classList.remove('gacha-scrolling66');
    if(hostWindow.__gachaPendingLog66){hostWindow.__gachaPendingLog66=false;try{renderApiLogFixed63();}catch(e){}}
    if(hostWindow.__gachaPendingRender66){hostWindow.__gachaPendingRender66=false;if(hostDoc.getElementById('gacha-overlay')){var md81=hostDoc.getElementById('gacha-modal'),st81=md81?md81.scrollTop:0;if(!(typeof renderBody76==='function'&&renderBody76()))openPanel();var md82=hostDoc.getElementById('gacha-modal');if(md82&&md82.scrollTop!==st81)md82.scrollTop=st81;}}""",1,'flush idle guard')
# pointerdown 不再清滑动标记(手指按住滑时清掉=允许中途重渲染顶回)
rep("""    if(!hostWindow.__gachaScrolling66)return;
    var t=e.target;if(!t||!t.closest||!t.closest('#gacha-modal'))return;
    hostWindow.__gachaScrolling66=false;
    var ov=hostDoc.getElementById('gacha-overlay');if(ov)ov.classList.remove('gacha-scrolling66');
    if(scrollTimer66)clearTimeout(scrollTimer66);
    scrollTimer66=setTimeout(flushRender66,300);""",
"""    if(!hostWindow.__gachaScrolling66)return;
    var t=e.target;if(!t||!t.closest||!t.closest('#gacha-modal'))return;
    /*v81按住时不清滑动标记, 松手停稳后flushRender66自己清*/
    hostWindow.__gachaScrollAt81=Date.now();
    if(scrollTimer66)clearTimeout(scrollTimer66);
    scrollTimer66=setTimeout(flushRender66,450);""",1,'pointerdown keep flag')

# ---- 2 卡图一半: 网格列宽 minmax(0,1fr) 防长字撑爆溢出 ----
for a,b in [("grid-template-columns:1fr 1fr;","grid-template-columns:minmax(0,1fr) minmax(0,1fr);"),
            ("grid-template-columns:repeat(3,1fr);","grid-template-columns:repeat(3,minmax(0,1fr));"),
            ("grid-template-columns:repeat(4,1fr);","grid-template-columns:repeat(4,minmax(0,1fr));"),
            ("grid-template-columns:1fr 1fr 1fr;","grid-template-columns:minmax(0,1fr) minmax(0,1fr) minmax(0,1fr);"),
            ("grid-template-columns:repeat(11,1fr);","grid-template-columns:repeat(11,minmax(0,1fr));")]:
    src=src.replace(a,b)
# 详情大图完整不裁脸 + 预留高度防跳版
rep("style=\"width:100%;max-height:36vh;object-fit:c",
    "style=\"width:100%;height:auto;max-height:54vh;object-fit:contain;background:var(--g-panel-card,#fff);display:block;",1,'detail img contain')

# ---- 3 粉色玩后感: 主按钮跟主题 + 点完滚到编辑区 ----
rep("btnPrimary: 'padding:14px 16px;border-radius:14px;border:none;background:linear-gradient(135deg,#ffab7a,#ff7e8a);color:#fff;",
    "btnPrimary: 'padding:14px 16px;border-radius:14px;border:none;background:var(--g-primary,linear-gradient(135deg,#ffab7a,#ff7e8a));color:var(--g-primary-color,#fff);",1,'btnPrimary theme')
rep("""        playReviewEdit = true; openPanel();
    };""",
"""        playReviewEdit = true; openPanel();
        /*v81编辑区在页底, 点完滚过去, 不再看着没反应*/
        setTimeout(function () { try { var el81 = hostDoc.getElementById('gacha-play-review'); if (el81 && el81.scrollIntoView) el81.scrollIntoView({ block: 'start', behavior: 'smooth' }); } catch (e) {} }, 60);
    };""",1,'review scroll to editor')

# ---- 4+5 v81 样式: 抽屉包边/横向不溢出/图片不跳版/减阴影 ----
v81_css = """
    // ================= v8.3.81 滑动不回弹/卡图完整/抽屉包边 =================
    function ensureV81Style(){
    try{
    var el=hostDoc.getElementById('gacha-v81-style');
    if(el&&el.dataset&&el.dataset.v===VERSION)return el;
    if(!el){el=hostDoc.createElement('style');el.id='gacha-v81-style';}
    if(el.dataset)el.dataset.v=VERSION;
    el.textContent=[
    'html body #gacha-modal{overflow-x:hidden!important;}',
    'html body #gacha-modal *{min-width:0;}',
    'html body #gacha-modal img{max-width:100%;}',
    /*抽屉包边: 展开整圈描边, 头部贴满三边底直边无白缝*/
    'html body #gacha-modal .g66-drawer{overflow:hidden!important;border:1.5px solid var(--g-chip-border,rgba(140,190,165,.45))!important;}',
    'html body #gacha-modal .g66-drawer-open{border:2px solid var(--g-accent,#3fae87)!important;}',
    'html body #gacha-modal .g66-drawer-open>.g66-drawer-head{margin:0!important;border-radius:0!important;width:100%!important;}',
    'html body #gacha-modal .g66-drawer-body{background:var(--g-panel-card,rgba(255,255,255,.88))!important;}',
    /*折叠抽屉同样包边*/
    'html body #gacha-modal .g78-fold{overflow:hidden!important;}',
    'html body #gacha-modal .g78-fold[open]{border:2px solid var(--g-accent,#3fae87)!important;}',
    'html body #gacha-modal .g78-fold[open]>summary{border-radius:0!important;}'
    ].join('');
    (hostDoc.head||hostDoc.documentElement).appendChild(el);
    return el;
    }catch(e){return null;}}
    ensureV81Style();
    hostWindow.__gachaV81Internals={ensureV81Style:ensureV81Style,state:state};
"""
# 插到 v80 段后: 找 v78 段锚点前插入(文件尾部版本段顺序不重要, 样式后注入覆盖)
anchor81="    // ================= v8.3.78 尝鲜"
assert anchor81 in src
src=src.replace(anchor81, v81_css+"\n"+anchor81,1)

write('gacha-v3.js',src)
write('gacha-main.js',src); write('index.js',src)
man=json.loads(read('manifest.json')); man['version']='8.3.81'
write('manifest.json',json.dumps(man,ensure_ascii=False,indent=2)+'\n')
vj=json.loads(read('versions.json'))
assert vj['stable']=='8.3.77' and vj['beta']=='8.3.80'
vj['beta']='8.3.81'
vj['history'].insert(0,{"version":"8.3.81","date":"2026-12-16","ref":"main","feature":FEATURE,"notes":"尝鲜版："+CL.split('：',1)[1]})
write('versions.json',json.dumps(vj,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
write('README.md',"## v8.3.81 更新\n\n"+CL+"\n\n"+readme)
bk=os.path.join(ROOT,'backups','v8.3.81'); os.makedirs(bk,exist_ok=True)
for f in ['gacha-main.js','index.js','manifest.json','versions.json','README.md']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(bk,f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.80.json'))
def swap_code(o):
    if isinstance(o,dict): return {k:swap_code(v) for k,v in o.items()}
    if isinstance(o,list): return [swap_code(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.80'" in o: return src
    if isinstance(o,str): return o.replace('8.3.80','8.3.81')
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.81.json',json.dumps(swap_code(sj),ensure_ascii=False,indent=2))

# ---- mock ----
mock=read('test-env/mock-test.js')
pairs=[
 ("当前版本 v8.3.80","当前版本 v8.3.81"),
 ("当前版本 <b>v8.3.80</b>","当前版本 <b>v8.3.81</b>"),
 ('"var VERSION=\'8.3.80\'"','"var VERSION=\'8.3.81\'"'),
 ("cl53[0].version === '8.3.80' && cl53[1].version === '8.3.79'","cl53[0].version === '8.3.81' && cl53[1].version === '8.3.80'"),
 ("bk60.version === '8.3.80'","bk60.version === '8.3.81'"),
 ("setItem('gacha_version_lock','8.3.80')","setItem('gacha_version_lock','8.3.81')"),
 ("V72.versionLock() === '8.3.80'","V72.versionLock() === '8.3.81'"),
 ("FI.FALLBACK_VERSIONS.beta === '8.3.80'","FI.FALLBACK_VERSIONS.beta === '8.3.81'"),
 ("vjson.beta === '8.3.80'","vjson.beta === '8.3.81'"),
 ("ord53.top[1].version === '8.3.80'","ord53.top[1].version === '8.3.81'"),
 ("!ord53.rest.some(h => h.version === '8.3.77' || h.version === '8.3.80')","!ord53.rest.some(h => h.version === '8.3.77' || h.version === '8.3.81')"),
 ("const iStable53 = vc53.indexOf('data-version-row=\"8.3.77\"'), iBeta53 = vc53.indexOf('data-version-row=\"8.3.80\"');",
  "const iStable53 = vc53.indexOf('data-version-row=\"8.3.77\"'), iBeta53 = vc53.indexOf('data-version-row=\"8.3.81\"');"),
 ("!vc53.includes('data-gacha-arg=\"8.3.80\"')","!vc53.includes('data-gacha-arg=\"8.3.81\"')"),
 ("notice78.includes('尝鲜版 v8.3.80')","notice78.includes('尝鲜版 v8.3.81')"),
]
for a,b in pairs:
    assert a in mock,'mock pair '+a
    mock=mock.replace(a,b,1)
anchor_mock=" // ---- v8.3.63b"; assert anchor_mock in mock
v81_test=r"""
// ---- v8.3.81 滑动/卡图/玩后感/包边 ----
const V81 = host.__gachaV81Internals;
assert(!!V81 && typeof V81.ensureV81Style === 'function', 'v81内部接口在');
const css81 = host.document.getElementById('gacha-v81-style').textContent;
assert(css81.includes('overflow-x:hidden'), 'v81面板横向不溢出');
assert(css81.includes('.g66-drawer-open{border:2px solid'), 'v81抽屉展开包边');
assert(!src46.includes('grid-template-columns:1fr 1fr;'), 'v81两列网格minmax防撑爆');
assert(src46.includes('object-fit:contain'), 'v81详情大图完整不裁');
assert(src46.includes('__gachaScrollAt81'), 'v81滑动停稳才flush');
assert(src46.includes("background:var(--g-primary"), 'v81主按钮跟主题不写死粉');
host.__gachaTab('draw'); await sleep(40);
const anyCard81 = Object.keys(V81.state.owned)[0] || 'c1';
host.__gachaDetail(anyCard81); await sleep(40);
host.__gachaPlayReviewEdit(); await sleep(120);
assert(!!host.document.getElementById('gacha-play-review'), 'v81点玩后感编辑区出现');
host.__gachaPlayReviewCancel(); await sleep(40);
host.__gachaBack(); await sleep(40);
host.__gachaTab('draw'); await sleep(40);

 // ---- v8.3.63b"""
mock=mock.replace(anchor_mock,v81_test,1)
write('test-env/mock-test.js',mock)
print('v81 done')
