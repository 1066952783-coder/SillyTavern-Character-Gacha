#!/usr/bin/env python3
# v8.3.72: 看不清/卡顿/已锁定bug根治/设置点开挤窄
# 锁定根因: 回退稳定版写 gacha_version_lock=8.3.41; 之后经扩展更新/切加强版到v71,
#   锁没人清 -> 版本中心显示"加强版·已锁定v8.3.41"矛盾, 单独更新还被锁挡。
#   修: 当前版>锁定版=过期锁自动清; 点用稳定/用加强(明确选通道)清锁; 真回退锁(当前=锁)保留。
# 卡顿根因: ①几何守卫800ms+点按3连查+2s巡逻, 每次全文档扫克隆+getComputedStyle+量宽强制布局;
#   ②ensureV55~63b样式每次调用整段重写textContent(openPanel链/1.2s定时器), 逼全页重算样式;
#   ③ensureV67/69/70/71每次把样式挪到head末尾, 互相顶来顶去反复失效。
#   修: 守卫便宜预检+节流(滑动跳过, 全量6s一次, 坏了立刻修, 打开仍立刻修);
#   样式同版只写一次; 不再挪head顺序(v72样式最后注入高特异性压轴)。
# 看不清: 深色主题选中心情签深底深字/评分签浅底浅字/评价标准小字淡 -> v72高对比层。
# 设置挤窄: 抽屉体/分区宽度锁满, 内边距收窄, flex子项min-width:0防挤成窄列。
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.71';" in src and 'ensureV71Style' in src
FEATURE='流畅大修/看不清修/已锁定矛盾根治/设置点开不挤窄'
CL=("v8.3.72（加强版）：流畅最重要+看不清+已锁定矛盾一起根治——①卡顿：查清是守卫和样式在后台打架，"
"面板宽度守卫每0.8秒全页面扫一遍还量宽逼手机重排版，十几套样式每次打开面板整段重写、还互相挪位置逼全页重算。"
"这版守卫改便宜预检（没坏就不扫不动，滑动时跳过，坏了立刻修，打开面板仍立刻锁满宽），样式同版本只写一次不再反复重写挪位，滑动点按都轻。"
"②已锁定矛盾根治：以前回退过稳定版会留个锁定标记，之后更新到加强版标记没清，版本中心就显示「加强版·已锁定 v8.3.41」自相矛盾、单独更新还被挡。"
"这版当前版比锁定版新就自动清掉过期锁，点「用稳定版/用加强版」选通道也清锁；真回退锁定（当前就是锁定版）照常保留不被自动更新冲掉。"
"③看不清：深色主题选中的心情签深底深字、还没打分签浅底浅字、评价标准小字太淡，全改高对比深底浅字浅底深字。"
"④设置点开挤窄：抽屉和分区宽度锁满、内边距收窄、文字列不再被挤成窄条。小窗还是删的，下版补回只放复核/可疑。")
src=src.replace("var VERSION='8.3.71';","var VERSION='8.3.72';",1)
src=src.replace("var CHANGELOG = 'v8.3.71（加强版）：","var CHANGELOG = '"+CL+"v8.3.71（加强版）：",1)
old_fb=re.search(r"(\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: ')([^']*)(', notes: ')([^']*)(' \},)",src)
assert old_fb, 'fallback'
new_fb="{ version: VERSION, date: '2026-12-15', ref: 'main', feature: '"+FEATURE+"', notes: '加强版："+CL.split('：',1)[1]+"' },\n            { version: '8.3.71', date: '2026-12-15', ref: 'v8.3.71', feature: '"+old_fb.group(2)+"', notes: '"+old_fb.group(4)+"' },"
src=src[:old_fb.start()]+new_fb+src[old_fb.end():]
anchor_feat="    var CHANGELOG_FEATURES = {\n"
assert anchor_feat in src
src=src.replace(anchor_feat,anchor_feat+"        '8.3.72': '"+FEATURE+"',\n",1)

# ---- 卡顿1: 样式同版只写一次 (v55~v63b ensure 不再整段重写) ----
for name in ['ensureV55Style','ensureV56Style','ensureV57Style','ensureV58Style','ensureV59Style','ensureV60Style','ensureV61Style','ensureV61bStyle','ensureV62Style','ensureV63Style','ensureV63bStyle']:
    i=src.find('function '+name); assert i>=0,name
    j=src.find('el.textContent',i); assert j>i,name
    guard="if(el.dataset&&el.dataset.v===VERSION)return el;if(el.dataset)el.dataset.v=VERSION;"
    src=src[:j]+guard+src[j:]
# ---- 卡顿2: 不再把样式挪到 head 末尾互相顶 ----
assert src.count("hd.lastElementChild!==el")==4
src=src.replace("try{var hd=hostDoc.head;if(hd&&hd.lastElementChild!==el)hd.appendChild(el);}catch(e){}","/*v72:不挪head顺序防全页重算*/")
assert "hd.lastElementChild!==el" not in src
# ---- 看不清: 评价标准小字加类, 星星标 on/off ----
old_note="'<div style=\"font-size:11px;opacity:.65;margin:0 0 11px;line-height:1.6;\">评价标准："
assert old_note in src
src=src.replace(old_note,"'<div class=\"gacha-rate-note72\" style=\"font-size:12px;margin:0 0 11px;line-height:1.65;\">评价标准：",1)
old_star="return '<button aria-label=\"' + n + '星\" class=\"gacha-pr-star'"
assert old_star in src
src=src.replace(old_star,"return '<button data-star-on=\"' + (on ? '1' : '0') + '\" aria-label=\"' + n + '星\" class=\"gacha-pr-star'",1)

BLOCK=r'''
    // ================= v8.3.72 流畅/看不清/已锁定根治/设置不挤窄 =================
    /* 已锁定根因: 回退写锁8.3.41, 后经扩展更新/切通道到新版锁没清 -> 显示矛盾+更新被挡。
       当前版>锁定版=过期锁自动清; 明确选通道清锁; 当前=锁定版的真回退锁保留。 */
    var origVersionLock72=versionLock;
    function clearStaleLock72(){
    try{
    var lock=origVersionLock72();
    if(lock&&verCmp(VERSION,lock)>0){
    lsDel('gacha_version_lock');
    var b=hostDoc.getElementById('gacha-unlock-btn');if(b)b.remove();
    var x=hostDoc.getElementById('gacha-unlock-close');if(x)x.remove();
    return true;
    }}catch(e){}
    return false;}
    versionLock=function(){clearStaleLock72();return origVersionLock72();};
    clearStaleLock72();
    var origChannel72=hostWindow.__gachaChannel;
    hostWindow.__gachaChannel=function(ch){
    try{
    if(origVersionLock72()){lsDel('gacha_version_lock');
    var b=hostDoc.getElementById('gacha-unlock-btn');if(b)b.remove();
    var x=hostDoc.getElementById('gacha-unlock-close');if(x)x.remove();}
    }catch(e){}
    return origChannel72(ch);};
    /* 流畅: 守卫便宜预检+节流。没坏只读id/父节点/内联宽(不量宽不扫全文档不算样式);
       全量检查6s一次; 滑动/隐藏跳过; 坏了立刻修; 打开面板的立刻修复不动。 */
    var lastFullCheck72=0,lastCheck72=0,lastFix72=0;
    function cheapBad72(){
    try{
    var ov=hostDoc.getElementById('gacha-overlay');
    if(!ov)return false;
    if(ov.parentNode!==hostDoc.body&&ov.parentNode!==hostDoc.documentElement)return true;
    if((ov.style.getPropertyValue('width')||'')!==vw70()+'px')return true;
    var modal=ov.querySelector?ov.querySelector('#gacha-modal'):null;
    if(!modal)return true;
    if((modal.style.getPropertyValue('width')||'')!==modalW70()+'px')return true;
    return false;
    }catch(e){return false;}}
    function checkPanel72(){
    try{
    if(hostDoc.hidden||hostWindow.__gachaScrolling66)return false;
    var now=Date.now();
    if(cheapBad72()){
    if(now-lastFix72<250){setTimeout(checkPanel72,260);return false;}
    lastFix72=now;lastCheck72=now;lastFullCheck72=now;
    var did=fixPanelGeometry70('check72');scheduleVerify70();return did;}
    if(now-lastCheck72<700)return false;
    lastCheck72=now;
    if(now-lastFullCheck72>=6000){
    lastFullCheck72=now;
    if(panelBad70()){var did2=fixPanelGeometry70('full72');scheduleVerify70();return did2;}
    }
    return false;
    }catch(e){return false;}}
    checkPanel70=checkPanel72;
    checkPanel69=checkPanel72;
    panelBad69=cheapBad72;
    /* body观察器换便宜版: 酒馆聊天刷屏增删节点时只查面板父节点, 不再全文档扫克隆 */
    try{
    if(hostWindow.__gachaPanelObs69){try{hostWindow.__gachaPanelObs69.disconnect();}catch(e){}}
    if(typeof MutationObserver!=='undefined'&&hostDoc.body){
    var obs72=new MutationObserver(function(){
    if(panelGuard70)return;
    var ov=hostDoc.getElementById('gacha-overlay');
    if(ov&&ov.parentNode!==hostDoc.body&&ov.parentNode!==hostDoc.documentElement)fixPanelGeometry70('capture72');
    });
    obs72.observe(hostDoc.body,{childList:true});
    hostWindow.__gachaPanelObs69=obs72;
    }}catch(e){}
    /* 看不清+设置挤窄: v72样式最后注入, 高特异性压轴, 同版只写一次 */
    function ensureV72Style(){
    try{
    var el=hostDoc.getElementById('gacha-v72-style');
    if(el&&el.dataset&&el.dataset.v===VERSION)return el;
    if(!el){el=hostDoc.createElement('style');el.id='gacha-v72-style';}
    if(el.dataset)el.dataset.v=VERSION;
    var D='html body #gacha-modal[data-gacha-theme="night"],html body #gacha-modal[data-gacha-theme="tarotnight"],html body #gacha-modal[data-gacha-theme="pwall"],html body #gacha-modal[data-gacha-theme="twitterdark"]';
    el.textContent=[
    'html body #gacha-modal[data-gacha-theme] button.gacha-mood-chip60[data-mood-on="1"]{background:linear-gradient(135deg,#d94f70,#e86a9a)!important;color:#ffffff!important;border:1.5px solid #c94a5e!important;opacity:1!important;}',
    'html body #gacha-modal[data-gacha-theme] button.gacha-mood-chip60[data-mood-on="0"]{background:#fff0f4!important;color:#6b2438!important;border:1.5px solid #e8a8bc!important;opacity:1!important;}',
    'html body #gacha-modal .gacha-pr-stars>span{background:#fff0f4!important;color:#8a1c44!important;border:1.5px solid #e8a8bc!important;opacity:1!important;}',
    'html body #gacha-modal .gacha-rate-note72{color:var(--g-ink,#243044)!important;opacity:.92!important;font-weight:600!important;}',
    'html body #gacha-modal button.gacha-pr-star[data-star-on="1"]{color:#f0a51f!important;background:transparent!important;}',
    'html body #gacha-modal button.gacha-pr-star[data-star-on="0"]{color:#b9a88f!important;background:transparent!important;}',
    D.split(',').map(function(s){return s+' button.gacha-pr-star[data-star-on="0"]';}).join(',')+'{color:#d8cbb2!important;}',
    'html body #gacha-modal #gacha-review-text{background:var(--g-input-bg,#ffffff)!important;color:var(--g-input-color,var(--g-ink,#243044))!important;-webkit-text-fill-color:var(--g-input-color,var(--g-ink,#243044))!important;}',
    'html body #gacha-modal .gacha-review-mood{color:#6b2438!important;}',
    D.split(',').map(function(s){return s+' .gacha-review-mood';}).join(',')+'{color:#ffd9e6!important;}',
    /* 设置点开不挤窄: 抽屉/分区锁满宽, 内边距收窄, flex子项可缩不挤文字列 */
    'html body #gacha-modal .g66-drawer{width:100%!important;max-width:100%!important;box-sizing:border-box!important;}',
    'html body #gacha-modal .g66-drawer-body{width:100%!important;max-width:100%!important;box-sizing:border-box!important;padding:12px 10px 6px!important;}',
    'html body #gacha-modal .g66-drawer-body .gacha-section{width:100%!important;max-width:100%!important;box-sizing:border-box!important;padding:12px 12px!important;margin-bottom:10px!important;}',
    'html body #gacha-modal .g66-drawer-body div{min-width:0!important;}',
    'html body #gacha-modal .g66-drawer-body button{max-width:100%!important;white-space:normal!important;word-break:break-word!important;}',
    'html body #gacha-modal .g66-drawer-head{width:100%!important;box-sizing:border-box!important;}'
    ].join('');
    (hostDoc.head||hostDoc.documentElement).appendChild(el);
    return el;
    }catch(e){return null;}}
    var origOpenPanel72=openPanel;
    openPanel=function(){
    var r=origOpenPanel72.apply(null,arguments);
    try{ensureV72Style();clearStaleLock72();}catch(e){}
    return r;};
    ensureV72Style();
    hostWindow.__gachaV72Internals={ensureV72Style:ensureV72Style,clearStaleLock72:clearStaleLock72,checkPanel72:checkPanel72,cheapBad72:cheapBad72,versionLock:versionLock,state:state};

'''
anchor="\n console.log('[角色卡抽卡] v' + VERSION"
assert anchor in src
src=src.replace(anchor,"\n"+BLOCK+anchor,1)
assert 'mufy' not in src.lower() and 'localhost' not in src
write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
man=json.loads(read('manifest.json'));man['version']='8.3.72';write('manifest.json',json.dumps(man,ensure_ascii=False,indent=2)+'\n')
ver=json.loads(read('versions.json'));ver['beta']='8.3.72';assert ver['stable']=='8.3.41'
ver['history']=[h for h in ver['history'] if h['version']!='8.3.72']
for h in ver['history']:
    if h['version']=='8.3.71':h['ref']='v8.3.71'
ver['history'].insert(0,{'version':'8.3.72','date':'2026-12-15','ref':'main','feature':FEATURE,'notes':'加强版：'+CL.split('：',1)[1]})
write('versions.json',json.dumps(ver,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
if '## v8.3.72 更新' not in readme:
    readme=readme.replace('## v8.3.71 更新','## v8.3.72 更新\n\n'+CL+'\n\n## v8.3.71 更新',1)
    write('README.md',readme)
os.makedirs(os.path.join(ROOT,'backups/v8.3.72'),exist_ok=True)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.72',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.71.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.71'" in o:return src
    return o
sj=swap(sj)
if isinstance(sj,dict) and 'name' in sj:sj['name']='角色卡抽卡 v8.3.72'
write('酒馆助手脚本-角色卡抽卡v8.3.72.json',json.dumps(sj,ensure_ascii=False,indent=2))
print('v72 done')
