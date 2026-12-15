#!/usr/bin/env python3
# v8.3.73: 去臃肿流畅/发热优化 (界面样子不动, 虚线方案未定不碰)
# 根因(常驻开销叠加): ①watchdog每8s全套扫描, mountQuickReviewButton每次全文档扫
#   button/div/span找脚本按钮网格(findScriptButtonGrid), cleanup深扫每96s扫全页div量尺寸;
#   ②团子5条无限动画+面板流光动画没人看也一直合成, 聊天/闲置也发热;
#   ③巡逻定时器叠一堆: 样式15s x3+解锁条15s+patrol65 6s+守卫800ms+分类1200ms+日志500ms;
#   ④QR观察器盯全页subtree, 聊天刷屏每次回调读added节点textContent;
#   ⑤ensureMascotStyle每次把样式挪head末尾逼重算; backdrop-filter/will-change图层常驻。
# 修: 按钮在就不扫网格(观察器管新弹窗); 深扫降频; 闲置25s/切后台暂停无限动画
#   (摸一下立刻恢复, 样子不变); 定时器全面降频合并; 观察器跳过大子树/面板开时;
#   样式不挪位; 面板内关backdrop-filter/列表行will-change收回+contain隔离。
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.72';" in src and 'ensureV72Style' in src
FEATURE='去臃肿流畅/发热优化/闲置暂停动画/常驻扫描降频'
CL=("v8.3.73（加强版）：去臃肿、流畅和发热一起治，界面样子不变——查清是后台常驻开销一层层叠出来的："
"每8秒一轮全套扫描（其中找「写玩后感」按钮每次把全页面元素扫一遍）、团子五条动画和面板流光没人看也一直转、"
"十来个巡逻定时器各跑各的、聊天刷屏时观察器跟着忙。这版：①按钮已经在就不重复扫全页，新弹窗出现时观察器照常补挂；"
"②闲置25秒或切到后台，团子和面板的循环动画自动暂停省电，摸一下立刻恢复，样子和动效都不变；"
"③巡逻定时器全面降频合并（样式/解锁条/慢巡逻/宽度守卫/日志秒数都放慢到够用为止，坏了该救还是立刻救）；"
"④聊天刷屏时观察器跳过大块内容不再白忙；⑤面板里关掉费电的背景模糊、列表行不再常驻占图层，滑动更轻。"
"小窗还是删的，下版补回只放复核/可疑。")
src=src.replace("var VERSION='8.3.72';","var VERSION='8.3.73';",1)
src=src.replace("var CHANGELOG = 'v8.3.72（加强版）：","var CHANGELOG = '"+CL+"v8.3.72（加强版）：",1)
old_fb=re.search(r"(\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: ')([^']*)(', notes: ')([^']*)(' \},)",src)
assert old_fb, 'fallback'
new_fb="{ version: VERSION, date: '2026-12-15', ref: 'main', feature: '"+FEATURE+"', notes: '加强版："+CL.split('：',1)[1]+"' },\n            { version: '8.3.72', date: '2026-12-15', ref: 'v8.3.72', feature: '"+old_fb.group(2)+"', notes: '"+old_fb.group(4)+"' },"
src=src[:old_fb.start()]+new_fb+src[old_fb.end():]
anchor_feat="    var CHANGELOG_FEATURES = {\n"
assert anchor_feat in src
src=src.replace(anchor_feat,anchor_feat+"        '8.3.73': '"+FEATURE+"',\n",1)

def rep(old,new,cnt=1,label=''):
    global src
    assert old in src, label or old[:80]
    src=src.replace(old,new,cnt)

# ---- 1 watchdog 8s->12s, 闲置暂停不被watchdog解除, 深扫96s->约8min ----
rep("    }, 8000);","    }, 12000); /*v73去臃肿: watchdog降频*/",1,'watchdog interval')
rep("var paused = panelOpen || !!hostDoc.hidden;",
    "var paused = panelOpen || !!hostDoc.hidden || !!hostWindow.__gachaIdle73; /*v73闲置暂停*/",1,'watchdog paused')
rep("var doDeep = deep === true || cleanupTick % 12 === 1;",
    "var doDeep = deep === true || cleanupTick % 40 === 1; /*v73深扫降频防发热*/",1,'deep tick')

# ---- 2 写玩后感按钮已在就不全页扫网格 ----
rep("""            var existing = hostDoc.querySelectorAll('#gacha-quick-review-btn');
            // 优先注入酒馆助手脚本按钮网格（用户看的那个两列弹窗）""",
"""            var existing = hostDoc.querySelectorAll('#gacha-quick-review-btn');
            if (existing.length === 1) return true; /*v73去臃肿: 按钮在就不全页扫网格, 新弹窗由观察器补挂*/
            // 优先注入酒馆助手脚本按钮网格（用户看的那个两列弹窗）""",1,'mountQuick early')

# ---- 3 QR观察器: 面板开时跳过, 大子树不读textContent ----
rep("if (grid && grid.box && !(cur && grid.box.contains(cur))) mountQuickReviewButton();",
    "if (grid && grid.box && !(cur && grid.box.contains(cur))) mountQuickReviewButton(true); /*v73新弹窗强制补挂*/",1,'qr obs force')
rep('''    function mountQuickReviewButton() {
    try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return false;}catch(e){}/*genGuard63e*/
    try {
        if (!quickReviewEnabled()) { state.quickReviewBtn = false; unmountQuickReviewButton(); var q60 = hostDoc.getElementById('gacha-quick-open-btn'); if (q60) q60.remove(); return false; }
        state.quickReviewBtn = true;
        applyQuickReviewHideCss();
        var grid = findButtonGrid60();''',
'''    function mountQuickReviewButton(force73) {
    try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return false;}catch(e){}/*genGuard63e*/
    try {
        if (!quickReviewEnabled()) { state.quickReviewBtn = false; unmountQuickReviewButton(); var q60 = hostDoc.getElementById('gacha-quick-open-btn'); if (q60) q60.remove(); return false; }
        state.quickReviewBtn = true;
        if (!force73 && hostDoc.querySelectorAll('#gacha-quick-review-btn').length === 1 && hostDoc.querySelectorAll('#gacha-quick-open-btn').length === 1) return true; /*v73去臃肿: 两按钮都在就不全页扫网格*/
        applyQuickReviewHideCss();
        var grid = findButtonGrid60();''',1,'mountQuick60 early')
rep("                        var t = added[j] && added[j].textContent;",
    "                        if (added[j] && added[j].childElementCount > 60) continue; /*v73大子树(聊天消息)不读全文*/\n                        var t = added[j] && added[j].textContent;",1,'qr obs big')

# ---- 4 定时器降频 ----
assert src.count("setInterval(ensureOverlayClose56, 15000)") == 1
src=src.replace("setInterval(ensureOverlayClose56, 15000)","setInterval(ensureOverlayClose56, 60000) /*v73降频*/")
for v in ['58','59','60']:
    old="setInterval(function () { try { if(!hostDoc.getElementById('gacha-v%s-style'))ensureV%sStyle(); } catch (e) {} }, 15000);" % (v,v)
    assert old in src, v
    src=src.replace(old, old.replace("15000","60000")+" /*v73降频,patrol65兜底*/")
rep("setInterval(patrol65,6000);","setInterval(patrol65,10000); /*v73慢巡逻降频*/",1,'patrol65')
# 宽度守卫800->1200 (观察器即时救援不动)
old_guard="""    if(!hostDoc.getElementById('gacha-overlay'))return;
    checkPanel70();
    }catch(e){}
    },800);"""
assert old_guard in src
src=src.replace(old_guard, old_guard.replace("},800);","},1200); /*v73守卫降频,观察器即时救援不动*/"),1)
# 日志秒数500->1000 (5处apiLogStart重定义)
n=0
for pat in ["        }, 500);","    }, 500);"]:
    n+=src.count(pat)
src=src.replace("        }, 500);","        }, 1000); /*v73日志秒数降频*/")
src=src.replace("    }, 500);","    }, 1000); /*v73日志秒数降频*/")
assert n>=4, n
# 分类按钮1200ms: 空闲时只每25轮查一次样式, 跑着/排队照常每轮
old_cls="""    setInterval(function(){
    try{ensureV63bStyle();"""
assert old_cls in src
src=src.replace(old_cls,"""    var __clsTick73=0;
    setInterval(function(){
    try{if(hostWindow.__gachaClassifying||pendingClassify63||(++__clsTick73%25===0))ensureV63bStyle(); /*v73空闲降频*/""",1)

# ---- 5 团子样式不挪head ----
rep("            try { if (hostDoc.head && hostDoc.head.lastElementChild !== old) hostDoc.head.appendChild(old); } catch (e) {}",
    "            /*v73: 不挪head顺序防全页重算*/",1,'mascot style move')

rep("            try { if (hostDoc.head && hostDoc.head.lastElementChild !== oldFx) hostDoc.head.appendChild(oldFx); } catch (e) {}",
    "            /*v73: fx样式不挪head防全页重算*/",1,'fx style move')

BLOCK=r'''
    // ================= v8.3.73 去臃肿流畅/发热优化 =================
    /* 闲置25s/切后台: 团子+面板循环动画暂停省电, 摸一下立刻恢复, 样子不变。
       面板内关backdrop-filter, 列表行will-change收回+contain隔离, 滑动更轻。 */
    function ensureV73Style(){
    try{
    var el=hostDoc.getElementById('gacha-v73-style');
    if(el&&el.dataset&&el.dataset.v===VERSION)return el;
    if(!el){el=hostDoc.createElement('style');el.id='gacha-v73-style';}
    if(el.dataset)el.dataset.v=VERSION;
    el.textContent=[
    'html body #gacha-modal *,html body #gacha-overlay{backdrop-filter:none!important;-webkit-backdrop-filter:none!important;}',
    'html body #gacha-modal .gacha-row,html body #gacha-modal .gacha-pick-card,html body #gacha-modal .gacha-wall-card{will-change:auto!important;contain:layout paint;}',
    'html body #gacha-modal img{will-change:auto!important;}',
    'html body #gacha-overlay.gacha-idle73 #gacha-modal *{animation-play-state:paused!important;}',
    '@media (prefers-reduced-motion: reduce){html body #gacha-modal *{animation-duration:.01s!important;}}'
    ].join('');
    (hostDoc.head||hostDoc.documentElement).appendChild(el);
    return el;
    }catch(e){return null;}}
    var idleTimer73=null,lastWake73=0;
    function setIdle73(on){
    try{
    hostWindow.__gachaIdle73=!!on;
    var bub=hostDoc.getElementById('gacha-mascot-v3');
    if(bub&&bub.classList){
      var panelOpen=!!hostDoc.getElementById('gacha-overlay');
      bub.classList.toggle('gacha-mascot-paused',!!on||panelOpen||!!hostDoc.hidden);
    }
    var ov=hostDoc.getElementById('gacha-overlay');
    if(ov&&ov.classList)ov.classList.toggle('gacha-idle73',!!on);
    }catch(e){}}
    function wake73(){
    try{
    var now=Date.now();
    if(hostWindow.__gachaIdle73)setIdle73(false);
    else if(now-lastWake73<2000)return;
    lastWake73=now;
    if(idleTimer73)clearTimeout(idleTimer73);
    idleTimer73=setTimeout(function(){idleTimer73=null;setIdle73(true);},25000);
    }catch(e){}}
    try{
    ['pointerdown','touchstart','touchmove','keydown','wheel'].forEach(function(ev){
      hostDoc.addEventListener(ev,wake73,{passive:true,capture:true});
    });
    hostDoc.addEventListener('visibilitychange',function(){
      if(hostDoc.hidden)setIdle73(true);else wake73();
    });
    }catch(e){}
    wake73();
    var origOpenPanel73=openPanel;
    openPanel=function(){
    var r=origOpenPanel73.apply(null,arguments);
    try{ensureV73Style();wake73();}catch(e){}
    return r;};
    ensureV73Style();
    hostWindow.__gachaV73Internals={ensureV73Style:ensureV73Style,wake73:wake73,setIdle73:setIdle73,state:state};

'''
anchor="\n console.log('[角色卡抽卡] v' + VERSION"
assert anchor in src
src=src.replace(anchor,"\n"+BLOCK+anchor,1)
assert 'mufy' not in src.lower() and 'localhost' not in src
write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
man=json.loads(read('manifest.json'));man['version']='8.3.73';write('manifest.json',json.dumps(man,ensure_ascii=False,indent=2)+'\n')
ver=json.loads(read('versions.json'));ver['beta']='8.3.73';assert ver['stable']=='8.3.41'
ver['history']=[h for h in ver['history'] if h['version']!='8.3.73']
for h in ver['history']:
    if h['version']=='8.3.72':h['ref']='v8.3.72'
ver['history'].insert(0,{'version':'8.3.73','date':'2026-12-15','ref':'main','feature':FEATURE,'notes':'加强版：'+CL.split('：',1)[1]})
write('versions.json',json.dumps(ver,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
if '## v8.3.73 更新' not in readme:
    readme=readme.replace('## v8.3.72 更新','## v8.3.73 更新\n\n'+CL+'\n\n## v8.3.72 更新',1)
    write('README.md',readme)
os.makedirs(os.path.join(ROOT,'backups/v8.3.73'),exist_ok=True)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.73',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.72.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.72'" in o:return src
    return o
sj=swap(sj)
if isinstance(sj,dict) and 'name' in sj:sj['name']='角色卡抽卡 v8.3.73'
write('酒馆助手脚本-角色卡抽卡v8.3.73.json',json.dumps(sj,ensure_ascii=False,indent=2))
print('v73 done')
