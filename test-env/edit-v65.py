#!/usr/bin/env python3
# v8.3.65: 安装后卡顿根因修(巡逻叠加/死小窗定时器/样式反复重写/存档全量写/启动抢跑)
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.64';" in src and 'patrol65' not in src
FEATURE='卡顿根因修/死巡逻全停/样式不反复重写/存档合并写/启动不抢跑'
CL=("v8.3.65（加强版）：安装后卡顿根因修——查清是以前一版版叠上去的后台巡逻在打架：小窗明明上一版删了，它的400毫秒巡逻、900毫秒巡逻、1.5秒重绘还在后台空跑；好几套样式每4秒把整段样式重写一遍，逼手机把整个酒馆页面重新算样式；日志按钮每1秒被删一次；分类按钮每400毫秒全面板扫一遍；存档每次都把全部数据重新打包写一遍。这版把死巡逻全停、样式只在丢了的时候才补、剩下的巡逻合并成一条6秒慢巡逻（页面隐藏/打字时跳过）、存档改成短时间合并写（关页面前自动刷盘不丢）、打开酒馆的自动更新延后到空闲时再查不再和酒馆启动抢。功能和样子都不变，小窗还是删的，下版补回只放复核/可疑。")
src=src.replace("var VERSION='8.3.64';","var VERSION='8.3.65';",1)
src=src.replace("var CHANGELOG = 'v8.3.64（加强版）：","var CHANGELOG = '"+CL+"v8.3.64（加强版）：",1)
old_fb=re.search(r"(\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: ')([^']*)(', notes: ')([^']*)(' \},)",src)
assert old_fb
new_fb="{ version: VERSION, date: '2026-12-15', ref: 'main', feature: '"+FEATURE+"', notes: '加强版："+CL.split('：',1)[1]+"' },\n            { version: '8.3.64', date: '2026-12-15', ref: 'v8.3.64', feature: '"+old_fb.group(2)+"', notes: '"+old_fb.group(4)+"' },"
src=src[:old_fb.start()]+new_fb+src[old_fb.end():]
anchor_feat="    var CHANGELOG_FEATURES = {\n"
assert anchor_feat in src
src=src.replace(anchor_feat,anchor_feat+"        '8.3.65': '"+FEATURE+"',\n        '8.3.64': '先删小窗/自动分类回大窗+左下日志/复核可疑在大窗分类页',\n",1)

def rep(a,b,n=1):
    global src
    assert a in src, a[:90]
    src=src.replace(a,b,n)

# 1 死小窗巡逻全停(v64删了界面, 定时器还在空跑)
rep("setInterval(enforceMini63,400);","/*v65:小窗已删,400ms巡逻停*/")
rep("setInterval(enforceMini62,900);","/*v65:小窗已删,900ms巡逻停*/")
rep("setInterval(applyMini59,900);","/*v65:小窗已删,applyMini巡逻停*/")
rep("setInterval(function () { try { if (state.miniWindow) renderMini60(); } catch (e) {} }, 1500);","/*v65:小窗已删,1.5s重绘停*/")
rep("setInterval(function(){if(hostDoc.getElementById('gacha-mini60')||state.miniWindow)cleanupMini64();},800);","/*v65:小窗清理并入6s慢巡逻*/")
# 2 日志按钮巡逻停(固定日志是事件驱动, 不需要每秒删按钮)
rep("setInterval(ensureApiLogBtn58, 1000);","/*v65:日志按钮1s巡逻停*/")
rep("setInterval(ensureApiLogBtn58, 3000);","/*v65:日志按钮3s巡逻停*/")
rep("setInterval(ensureApiLogBtn57, 3000);","/*v65:日志按钮旧巡逻停*/")
# 3 样式只在丢了才补, 不每4秒重写整段(重写=全页样式重算)
rep("setInterval(function () { try { ensureV58Style(); } catch (e) {} }, 4000);",
    "setInterval(function () { try { if(!hostDoc.getElementById('gacha-v58-style'))ensureV58Style(); } catch (e) {} }, 15000);")
rep("setInterval(function () { try { ensureV59Style(); } catch (e) {} }, 4000);",
    "setInterval(function () { try { if(!hostDoc.getElementById('gacha-v59-style'))ensureV59Style(); } catch (e) {} }, 15000);")
rep("setInterval(function () { try { ensureV60Style(); } catch (e) {} }, 4000);",
    "setInterval(function () { try { if(!hostDoc.getElementById('gacha-v60-style'))ensureV60Style(); } catch (e) {} }, 15000);")
rep("setInterval(ensureOverlayClose56, 4000);","setInterval(ensureOverlayClose56, 15000);")
# 4 分类按钮400ms全面板扫描 -> 1.2s且只在分类/排队时扫, 样式缺失才补
rep("try{ensureV63bStyle();","try{if(!hostDoc.getElementById('gacha-v63b-style'))ensureV63bStyle();")
rep("var modal=hostDoc.getElementById('gacha-modal');\n    if(modal&&!miniOn63())",
    "var modal=(hostWindow.__gachaClassifying||pendingClassify63)?hostDoc.getElementById('gacha-modal'):null;\n    if(modal&&!miniOn63())")
rep("}}catch(e){}},400);","}}catch(e){}},1200);")
# 5 存档合并写: 30ms内多次save只打包写一次; 读回校验前先刷盘
rep("""    function save() {
        try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;}catch(e){}/*genGuard63e*/
        try { hostWindow.localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {}
    }""",
"""    var saveTimer65=null,saveDirty65=false;
    function flushSave65(){try{if(saveTimer65){clearTimeout(saveTimer65);saveTimer65=null;}saveDirty65=false;hostWindow.localStorage.setItem(KEY, JSON.stringify(state));}catch(e){}}
    function save() {
        try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;}catch(e){}/*genGuard63e*/
        saveDirty65=true;if(saveTimer65)return;
        saveTimer65=setTimeout(function(){saveTimer65=null;flushSave65();},30);
    }""")
rep("try { var _back56 = JSON.parse(hostWindow.localStorage.getItem(KEY)",
    "try { flushSave65(); var _back56 = JSON.parse(hostWindow.localStorage.getItem(KEY)")
rep("try { back = JSON.parse(hostWindow.localStorage.getItem(KEY)",
    "try { flushSave65(); back = JSON.parse(hostWindow.localStorage.getItem(KEY)")
# 6 自动更新延后空闲, 不和酒馆启动抢(300ms->9s)
rep("""            if (hostWindow.__gachaSelfUpdate) hostWindow.__gachaSelfUpdate(null, true);
        } catch (e) {}
    }, 300);""",
"""            if (hostWindow.__gachaSelfUpdate) hostWindow.__gachaSelfUpdate(null, true);
        } catch (e) {}
    }, 9000);""")

BLOCK=r'''
    // ================= v8.3.65 卡顿根因修 =================
    /* 根因: v56-v64 每版叠一条巡逻, 小窗删了定时器还在跑; 样式每4秒整段重写逼全页重算;
       日志按钮每1秒删; 分类按钮每400ms全面板扫; 存档每次全量打包; 自动更新启动300ms抢跑。
       修: 死巡逻全停(见各处v65标记), 这里只留一条6s慢巡逻做兜底, 隐藏/打字跳过。 */
    try{if(hostWindow.__gachaMiniObs63){hostWindow.__gachaMiniObs63.disconnect();hostWindow.__gachaMiniObs63=null;}}catch(e){}
    function patrol65(){
    try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;}catch(e){}
    try{
    if(hostDoc.hidden)return;
    var ae=hostDoc.activeElement;
    if(ae&&(ae.tagName==='INPUT'||ae.tagName==='TEXTAREA'))return;
    if(hostDoc.getElementById('gacha-mini60')||state.miniWindow)cleanupMini64();
    var ov=hostDoc.getElementById('gacha-overlay');
    if(ov&&ov.parentNode!==hostDoc.body){ov.setAttribute('data-no-capture','1');hostDoc.body.appendChild(ov);}
    var lb=hostDoc.getElementById('gacha-api-log-btn');if(lb)lb.remove();
    if(!hostDoc.getElementById('gacha-v58-style'))ensureV58Style();
    if(!hostDoc.getElementById('gacha-v59-style'))ensureV59Style();
    if(!hostDoc.getElementById('gacha-v60-style'))ensureV60Style();
    }catch(e){}}
    setInterval(patrol65,6000);
    try{hostWindow.addEventListener('pagehide',flushSave65);hostDoc.addEventListener('visibilitychange',function(){if(hostDoc.hidden)flushSave65();});}catch(e){}
    hostWindow.__gachaV65Internals={patrol65:patrol65,flushSave65:flushSave65,state:state};

'''
anchor="\n console.log('[角色卡抽卡] v' + VERSION"
assert anchor in src
src=src.replace(anchor,BLOCK+anchor,1)
write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
mf=json.loads(read('manifest.json'));mf['version']='8.3.65'
write('manifest.json',json.dumps(mf,ensure_ascii=False,indent=2)+'\n')
vj=json.loads(read('versions.json'));vj['beta']='8.3.65';vj['stable']='8.3.41'
for h in vj['history']:
    if h.get('version')=='8.3.64':h['ref']='v8.3.64'
vj['history']=[h for h in vj['history'] if h.get('version')!='8.3.65']
vj['history'].insert(0,{'version':'8.3.65','date':'2026-12-15','ref':'main','feature':FEATURE,'notes':'加强版：'+CL.split('：',1)[1]})
write('versions.json',json.dumps(vj,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
readme=readme.replace('## v8.3.64 更新','## v8.3.65 更新\n\n'+CL.split('：',1)[1]+'\n\n## v8.3.64 更新',1)
write('README.md',readme)
os.makedirs(os.path.join(ROOT,'backups/v8.3.65'),exist_ok=True)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.65',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.64.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.64'" in o:return src
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.65.json',json.dumps(swap(sj),ensure_ascii=False,indent=2))

# ---- mock 更新 ----
mk=read('test-env/mock-test.js')
for a,b in [("当前版本 v8.3.64","当前版本 v8.3.65"),("当前版本 <b>v8.3.64</b>","当前版本 <b>v8.3.65</b>"),
("加强版 v8.3.64","加强版 v8.3.65"),("channelTarget(FI.FALLBACK_VERSIONS) === '8.3.64'","channelTarget(FI.FALLBACK_VERSIONS) === '8.3.65'"),
("vjson.beta === '8.3.64'","vjson.beta === '8.3.65'"),("var VERSION='8.3.64'","var VERSION='8.3.65'"),
("cl53[0].version === '8.3.64' && cl53[1].version === '8.3.63'","cl53[0].version === '8.3.65' && cl53[1].version === '8.3.64'"),
("cl53[0].feature.includes('先删小窗')","cl53[0].feature.includes('卡顿根因修')"),
('data-changelog-ver="8.3.64"','data-changelog-ver="8.3.65"'),
("ord53.top[1].version === '8.3.64'","ord53.top[1].version === '8.3.65'"),
("ord53.rest[0].version === '8.3.63' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.64')",
 "ord53.rest[0].version === '8.3.64' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.65')"),
('data-version-row="8.3.64"','data-version-row="8.3.65"'),('data-gacha-arg="8.3.64"','data-gacha-arg="8.3.65"'),
("bk60.version === '8.3.64'","bk60.version === '8.3.65'")]:
    assert a in mk,a
    mk=mk.replace(a,b)
# 克隆小窗清理改走慢巡逻手动触发(不再800ms空跑)
a="await sleep(900); // 巡逻清掉克隆小窗"
assert a in mk
mk=mk.replace(a,"host.__gachaV65Internals.patrol65(); await sleep(30); // v65慢巡逻清克隆小窗",1)
# v65 断言块
anchor2=" // ---- v8.3.63b 分类按钮+占卜锚点 ----"
assert anchor2 in mk
mk=mk.replace(anchor2,r''' // ---- v8.3.65 卡顿根因修 ----
assert(!src61.includes('setInterval(enforceMini63,400)') && !src61.includes('setInterval(enforceMini62,900)') && !src61.includes('setInterval(applyMini59,900)'), 'v65死小窗巡逻全停');
assert(!src61.includes('setInterval(ensureApiLogBtn58, 1000)') && src61.includes('setInterval(patrol65,6000)'), 'v65日志巡逻停+合并慢巡逻');
assert(src61.includes("if(!hostDoc.getElementById('gacha-v58-style'))ensureV58Style()"), 'v65样式缺失才补不反复重写');
assert(!!host.__gachaV65Internals && typeof host.__gachaV65Internals.flushSave65 === 'function', 'v65存档刷盘在');
host.__gachaV65Internals.state.__perf65 = 1; host.__gachaV65Internals.flushSave65();
assert(JSON.parse(host.localStorage.getItem('char_gacha_v3') || '{}').__perf65 === 1, 'v65刷盘写进存档');
delete host.__gachaV65Internals.state.__perf65; host.__gachaV65Internals.flushSave65();
assert(!host.document.getElementById('gacha-mini60') && !!host.document.getElementById('gacha-modal'), 'v65小窗仍删大窗正常');
'''+"\n"+anchor2,1)
write('test-env/mock-test.js',mk)
print('v65 done')
