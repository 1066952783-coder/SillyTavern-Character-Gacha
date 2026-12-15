#!/usr/bin/env python3
# v8.3.64: 先删小窗(下版补回, 只放复核/可疑人工分类, 不混自动分类)
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.63';" in src and 'cleanupMini64' not in src
FEATURE='先删小窗/自动分类回大窗+左下日志/复核可疑在大窗分类页'
CL=("v8.3.64（加强版）：小窗先删掉——上一版小窗把自动分类和人工分类混在一起了，不对，这版直接删：面板头部没有「小窗」按钮了，设置里也没有小窗开关，之前开着小窗的更新后自动恢复大窗、残留小窗会被清掉，不再闪回不再乱跳。"
"自动分类照常跑，进度在大窗分类页看，逐条日志固定在左下角；人工复核和可疑分类在大窗分类页里一张张改，功能都在。"
"下个版本小窗补回来时只放复核/可疑的人工分类，不再混自动分类。")
src=src.replace("var VERSION='8.3.63';","var VERSION='8.3.64';",1)
src=src.replace("var CHANGELOG = 'v8.3.63（加强版）：","var CHANGELOG = '"+CL+"v8.3.63（加强版）：",1)
# FALLBACK_VERSIONS 首条换新版, 旧首条降为 8.3.63 历史
old_fb=re.search(r"(\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: ')([^']*)(', notes: ')([^']*)(' \},)",src)
assert old_fb
new_fb="{ version: VERSION, date: '2026-12-15', ref: 'main', feature: '"+FEATURE+"', notes: '加强版："+CL.split('：',1)[1]+"' },\n            { version: '8.3.63', date: '2026-12-15', ref: 'v8.3.63', feature: '"+old_fb.group(2)+"', notes: '"+old_fb.group(4)+"' },"
src=src[:old_fb.start()]+new_fb+src[old_fb.end():]
# 更新日志特色表补两版
anchor_feat="    var CHANGELOG_FEATURES = {\n"
assert anchor_feat in src
src=src.replace(anchor_feat,anchor_feat+"        '8.3.64': '"+FEATURE+"',\n        '8.3.63': '小窗闪回根因修/防收纳盒捕获克隆/日志固定左下/分类按钮排队',\n",1)
# 删头部小窗按钮
i=src.find("(state.miniEnabled !== false ? '<button id=\"gacha-mini-btn\"")
assert i>0
j=src.find(" : '') +",i)
assert j>i
src=src[:i]+"'' +"+src[j+len(" : '') +"):]
# 删设置页小窗区
assert "return reviewSection + mascotSection + miniSection +" in src
src=src.replace("return reviewSection + mascotSection + miniSection +","return reviewSection + mascotSection +",1)

BLOCK=r'''
    // ================= v8.3.64 先删小窗 =================
    /* 用户定: 这版先删小窗, 下版补回且只放复核/可疑人工分类, 不混自动分类。
       自动分类进度回大窗分类页 + 左下固定日志; 人工复核/可疑在大窗分类页一张张改。
       头部按钮与设置开关已从界面删除; 这里兜底: 状态强制关、残留/克隆小窗清掉、
       旧入口(热更新残留 onclick)点了只提示不打开, 巡逻清旧副本塞回来的小窗。 */
    function cleanupMini64(){
    try{
    if(state.miniWindow||state.miniEnabled!==false){state.miniWindow=false;state.miniEnabled=false;try{saveState();}catch(e){}}
    var els=hostDoc.querySelectorAll('#gacha-mini60,#gacha-mini-btn,#gacha-settings-mini');
    for(var i=0;i<els.length;i++)els[i].remove();
    var ov=hostDoc.getElementById('gacha-overlay');
    if(ov){ov.classList.remove('gacha-mini60-on');ov.classList.remove('g62-mini-on');ov.classList.remove('g63-mini-on');ov.classList.remove('gacha-mini59');ov.setAttribute('data-mini60','big');ov.style.visibility='';ov.style.pointerEvents='';}
    }catch(e){}}
    try{var st64=hostDoc.createElement('style');st64.id='gacha-v64-style';
    st64.textContent='html body #gacha-mini60,html body #gacha-mini-btn,html body #gacha-settings-mini{display:none!important}';
    if(hostDoc.head)hostDoc.head.appendChild(st64);}catch(e){}
    miniOn63=function(){return false;};
    renderMini60=function(){cleanupMini64();};
    ['__gachaV60Internals','__gachaV61Internals','__gachaV62Internals','__gachaV63Internals'].forEach(function(k){if(hostWindow[k]){hostWindow[k].renderMini60=renderMini60;if(hostWindow[k].miniOn63)hostWindow[k].miniOn63=miniOn63;}});
    hostWindow.__gachaToggleMini=function(){cleanupMini64();toast('小窗这版先删了，下个版本补回来（只放复核和可疑的人工分类）');};
    hostWindow.__gachaToggleMiniEnabled=function(){cleanupMini64();toast('小窗这版先删了，下个版本补回来（只放复核和可疑的人工分类）');};
    hostWindow.__gachaMiniClose60=function(){cleanupMini64();};
    cleanupMini64();
    setInterval(function(){if(hostDoc.getElementById('gacha-mini60')||state.miniWindow)cleanupMini64();},800);
    hostWindow.__gachaV64Internals={cleanupMini64:cleanupMini64,state:state};

'''
anchor="\n console.log('[角色卡抽卡] v' + VERSION"
assert anchor in src
src=src.replace(anchor,BLOCK+anchor,1)
write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
mf=json.loads(read('manifest.json'));mf['version']='8.3.64'
write('manifest.json',json.dumps(mf,ensure_ascii=False,indent=2)+'\n')
vj=json.loads(read('versions.json'));vj['beta']='8.3.64';vj['stable']='8.3.41'
for h in vj['history']:
    if h.get('version')=='8.3.63':h['ref']='v8.3.63'
vj['history']=[h for h in vj['history'] if h.get('version')!='8.3.64']
vj['history'].insert(0,{'version':'8.3.64','date':'2026-12-15','ref':'main','feature':FEATURE,'notes':'加强版：'+CL.split('：',1)[1]})
write('versions.json',json.dumps(vj,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
readme=readme.replace('## v8.3.63 更新','## v8.3.64 更新\n\n'+CL.split('：',1)[1]+'\n\n## v8.3.63 更新',1)
write('README.md',readme)
os.makedirs(os.path.join(ROOT,'backups/v8.3.64'),exist_ok=True)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.64',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.63.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.63'" in o:return src
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.64.json',json.dumps(swap(sj),ensure_ascii=False,indent=2))

# ---- mock 更新 ----
mk=read('test-env/mock-test.js')
for a,b in [("当前版本 v8.3.63","当前版本 v8.3.64"),("当前版本 <b>v8.3.63</b>","当前版本 <b>v8.3.64</b>"),
("加强版 v8.3.63","加强版 v8.3.64"),("channelTarget(FI.FALLBACK_VERSIONS) === '8.3.63'","channelTarget(FI.FALLBACK_VERSIONS) === '8.3.64'"),
("vjson.beta === '8.3.63'","vjson.beta === '8.3.64'"),("var VERSION='8.3.63'","var VERSION='8.3.64'"),
("cl53[0].version === '8.3.63' && cl53[1].version === '8.3.62'","cl53[0].version === '8.3.64' && cl53[1].version === '8.3.63'"),
("cl53[0].feature.includes('小窗闪回')","cl53[0].feature.includes('先删小窗')"),
('data-changelog-ver="8.3.63"','data-changelog-ver="8.3.64"'),
("ord53.top[1].version === '8.3.63'","ord53.top[1].version === '8.3.64'"),
("ord53.rest[0].version === '8.3.62' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.63')",
 "ord53.rest[0].version === '8.3.63' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.64')"),
('data-version-row="8.3.63"','data-version-row="8.3.64"'),('data-gacha-arg="8.3.63"','data-gacha-arg="8.3.64"'),
("bk60.version === '8.3.63'","bk60.version === '8.3.64'")]:
    assert a in mk,a
    mk=mk.replace(a,b)

def replace_block(mk,start,end,new):
    i=mk.find(start); assert i>=0,start
    j=mk.find(end,i); assert j>i,end
    return mk[:i]+new+mk[j:]

# A v59 小窗块 -> 删小窗断言
mk=replace_block(mk,"// 小窗边分类边玩 + 可关防bug"," // ---- v8.3.60 ----",r'''// v8.3.64 先删小窗: 头部按钮/设置开关都没了, 旧入口点了也不打开
host.__gachaTab('settings'); await sleep(50);
assert(!host.document.getElementById('gacha-mini-toggle') && !host.document.getElementById('gacha-mini-btn') && !host.document.getElementById('gacha-settings-mini'), 'v64小窗按钮和设置区已删');
host.__gachaToggleMini(); await sleep(40);
host.__gachaToggleMiniEnabled(); await sleep(40);
assert(V59.state.miniWindow === false && V59.state.miniEnabled === false && !host.document.getElementById('gacha-mini60'), 'v64旧小窗入口点了不打开');
''')
# B v60 真小窗块 -> 残留清理
mk=replace_block(mk,"// 真小窗：分类进度","// 备份往返",r'''// v8.3.64 残留/克隆小窗被清掉, 大窗正常
const fakeMini64 = host.document.createElement('div'); fakeMini64.id = 'gacha-mini60'; fakeMini64.textContent = '分类小窗';
host.document.body.appendChild(fakeMini64);
host.__gachaV64Internals.cleanupMini64(); await sleep(30);
assert(!host.document.getElementById('gacha-mini60') && !!host.document.getElementById('gacha-modal'), 'v64残留小窗清掉大窗在');
host.__gachaTab('classify'); await sleep(50);
assert(/可疑|复核/.test(host.document.getElementById('gacha-overlay').textContent), 'v64复核可疑在大窗分类页');
''')
# C v61 小窗块
mk=replace_block(mk,"// 小窗不乱跳"," // ---- v8.3.61b",r'''// v8.3.64 小窗已删, 切页不冒小窗
host.__gachaTab('settings'); await sleep(40);
host.__gachaTab('classify'); await sleep(40);
assert(!host.document.getElementById('gacha-mini60') && !host.document.getElementById('gacha-overlay').classList.contains('gacha-mini59'), 'v64切页不冒小窗');
const src61 = require('fs').readFileSync('gacha-v3.js', 'utf8');
assert(src61.includes('cleanupMini64') && src61.includes('先删小窗'), 'v64删小窗源码在');
''')
# D v61b 可编辑小窗块
mk=replace_block(mk," // ---- v8.3.61b"," // ---- v8.3.62 ----",r''' // ---- v8.3.64 人工复核仍在大窗(小窗下版只放复核/可疑) ----
host.__gachaTab('classify'); await sleep(50);
assert(!host.document.getElementById('gacha-mini60') && /可疑|复核|人工/.test(host.document.getElementById('gacha-overlay').textContent), 'v64人工复核入口在大窗分类页');
''')
# E v62 大小窗互斥块
mk=replace_block(mk,"// 大小窗互斥","// 守护牌小牌面",r'''// v8.3.64 无大小窗互斥问题: 只有大窗
host.__gachaTab('settings'); await sleep(40);
host.__gachaToggleMini(); await sleep(40);
assert(!host.document.getElementById('gacha-mini60') && !host.document.getElementById('gacha-overlay').classList.contains('g62-mini-on') && !!host.document.getElementById('gacha-modal'), 'v64只有大窗不闪回');
''')
# F v63 小窗闪回块
mk=replace_block(mk," // ---- v8.3.63 小窗闪回根因 ----"," // ---- v8.3.63b",r''' // ---- v8.3.64 删小窗后收纳盒也抓不到小窗 ----
const V63 = host.__gachaV63Internals;
assert(!!V63 && src61.includes('enforceMini63') && src61.includes('cleanupMini64'), 'v64 internals+删小窗源码');
const glass64 = host.document.createElement('div'); glass64.id = 'fake-glass-box64';
host.document.body.appendChild(glass64);
const clone64 = host.document.createElement('div'); clone64.id = 'gacha-mini60'; glass64.appendChild(clone64);
await sleep(900); // 巡逻清掉克隆小窗
assert(!host.document.getElementById('gacha-mini60'), 'v64克隆小窗巡逻清掉');
glass64.remove();
host.__gachaOpen(); await sleep(60);
assert(!host.document.getElementById('gacha-mini60') && !!host.document.getElementById('gacha-modal'), 'v64点开大窗正常');
''')
write('test-env/mock-test.js',mk)
print('v64 done')
