#!/usr/bin/env python3
# v8.3.76: 切页/换卡闪屏 + 滑动一卡一卡底层修
# 根因: ①翻命运签/塔罗/切占卜模式/换一张全走 openPanel 整面板 innerHTML 重建,
#       头部/公告/图片/动画全销毁重来 = 闪屏; 切页签先 scrollTop=0 再换内容也闪。
#     ②滑动: scroll 事件每帧 clear/setTimeout; 面板 transform:translateZ(0) 整块大图层
#       + 大阴影滚动重绘; openPanel 每次全量 cleanup 扫描 + 60ms 后量宽算样式。
# 修: 占卜/换卡只换正文区保留头部与滚动位; 切页先换内容再回顶; 滑动事件节流;
#     去大图层/阴影减负/惯性滚动; cleanup 节流; 内容没变不跑量宽自检。
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.75';" in src
FEATURE='切页换卡不闪屏/只换正文不重建整面板/滑动节流去大图层'
CL=("v8.3.76（加强版）：切页面、翻命运签、换卡时闪屏，滑动一卡一卡，底层一起修——查清是以前翻签/切占卜模式/换一张"
"都把整个面板拆了重建一遍，头部、公告、图片、动画全销毁重来，眼睛就看到一闪；滑动时每个滑动事件都在反复设定时器，"
"面板还挂着整块大图层和大阴影跟着重绘，所以一卡一卡。这版：①翻命运签、塔罗翻牌、切占卜模式、换一张、看详情只换正文区，"
"头部和滚动位置原地不动，不再整页闪；②切页签先换内容再回顶部，不再先跳顶再换内容闪一下；③滑动事件节流、去掉面板大图层、"
"阴影减负、开惯性滚动，滑动更跟手；④打开面板的重复扫描和量宽自检节流，内容没变就不白忙。样子和功能不变，"
"面板满宽守卫照旧，小窗还是删的，下版补回只放复核/可疑。")
src=src.replace("var VERSION='8.3.75';","var VERSION='8.3.76';",1)
src=src.replace("var CHANGELOG = 'v8.3.75（加强版）：","var CHANGELOG = '"+CL+"v8.3.75（加强版）：",1)
old_fb=re.search(r"(\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: ')([^']*)(', notes: ')([^']*)(' \},)",src)
assert old_fb, 'fallback'
new_fb="{ version: VERSION, date: '2026-12-15', ref: 'main', feature: '"+FEATURE+"', notes: '加强版："+CL.split('：',1)[1]+"' },\n            { version: '8.3.75', date: '2026-12-15', ref: 'v8.3.75', feature: '"+old_fb.group(2)+"', notes: '"+old_fb.group(4)+"' },"
src=src[:old_fb.start()]+new_fb+src[old_fb.end():]
anchor_feat="    var CHANGELOG_FEATURES = {\n"
assert anchor_feat in src
src=src.replace(anchor_feat,anchor_feat+"        '8.3.76': '"+FEATURE+"',\n",1)

def rep(old,new,cnt=1,label=''):
    global src
    assert old in src, label or old[:80]
    src=src.replace(old,new,cnt)

# ---- 1 切页签先换内容再回顶, 不闪 ----
rep("""                var _cards71 = readCards();
                _md71.scrollTop = 0;
                _bw71.innerHTML = bodyHtml(_cards71);""",
"""                var _cards71 = readCards();
                _bw71.innerHTML = bodyHtml(_cards71); /*v76先换内容再回顶防闪屏*/
                _md71.scrollTop = 0;""",1,'tab order')

# ---- 2 滑动事件节流: 80ms内不反复 clear/setTimeout ----
rep("""    hostWindow.__gachaScrolling66=true;
    /* v67: 滑动不再切背景/阴影(灰闪根因), 只冻结非必要更新 */
    if(scrollTimer66)clearTimeout(scrollTimer66);
    scrollTimer66=setTimeout(flushRender66,220);""",
"""    hostWindow.__gachaScrolling66=true;
    /* v67: 滑动不再切背景/阴影(灰闪根因), 只冻结非必要更新 */
    var now76=Date.now(); /*v76滑动事件节流, 不每帧设定时器*/
    if(now76-(hostWindow.__gachaScrollAt76||0)>80){hostWindow.__gachaScrollAt76=now76;
    if(scrollTimer66)clearTimeout(scrollTimer66);
    scrollTimer66=setTimeout(flushRender66,220);}""",1,'scroll throttle')

# ---- 3 去整面板大图层 + 阴影减负 ----
rep("margin:0 auto!important;transform:translateZ(0)!important;max-height:calc(100vh - 24px)",
    "margin:0 auto!important;max-height:calc(100vh - 24px)",1,'modal layer')
rep("box-shadow:0 22px 55px rgba(60,90,75,.35);","box-shadow:0 10px 28px rgba(60,90,75,.28);",1,'modal shadow')
rep("'#gacha-modal{transform:translateZ(0);}',","'#gacha-modal{transform:none;}', /*v76去大图层*/",1,'v66 layer')
rep("flex:'0 0 auto',margin:'0 auto',transform:'translateZ(0)',",
    "flex:'0 0 auto',margin:'0 auto',transform:'none', /*v76去大图层*/",1,'geometry layer')

# ---- 4 cleanup 节流: 4秒内不重复全量扫描(深扫/强制除外) ----
rep("    var cleanupTick = 0;","    var cleanupTick = 0, cleanupAt76 = 0;",1,'cleanup var')
rep("""            cleanupLegacyCopies();
            ensureFxStyle();""",
"""            if (Date.now() - cleanupAt76 > 4000) { cleanupAt76 = Date.now(); cleanupLegacyCopies(); } /*v76打开面板重复清理节流*/
            ensureFxStyle();""",1,'cleanup throttle')

# ---- 5 内容没变不跑 60ms 量宽/算样式自检 ----
rep("            if (overlay.__gachaLastHtml !== __panelHtml) {",
    "            var _changed76 = overlay.__gachaLastHtml !== __panelHtml;\n            if (_changed76) {",1,'changed flag')
rep("            setTimeout(function () { try {\n                var m = hostDoc.getElementById('gacha-modal'); if (!m) return;",
    "            if (_changed76) setTimeout(function () { try { /*v76没变不量宽*/\n                var m = hostDoc.getElementById('gacha-modal'); if (!m) return;",1,'watchdog gate')

# ---- 6 v76 局部渲染: 占卜/换卡只换正文区 ----
anchor=" console.log('[角色卡抽卡] v' + VERSION + ' 已加载，读到 ' + cardsAtLoad.length + ' 张角色卡');"
assert anchor in src
block = r'''
    // ================= v8.3.76 切页换卡不闪屏 + 滑动流畅 =================
    /* 翻签/塔罗/切模式/换一张以前整面板重建=闪屏; 这版只换 #gacha-body71,
       头部/公告/页签 DOM 原地保留, 滚动位保留。 */
    function ensureV76Style(){
    try{
    var el=hostDoc.getElementById('gacha-v76-style');
    if(el&&el.dataset&&el.dataset.v===VERSION)return el;
    if(!el){el=hostDoc.createElement('style');el.id='gacha-v76-style';}
    if(el.dataset)el.dataset.v=VERSION;
    el.textContent=[
    'html body #gacha-modal{-webkit-overflow-scrolling:touch!important;overscroll-behavior:contain!important;touch-action:pan-y!important;scroll-behavior:auto!important;transform:none!important;}',
    'html body #gacha-modal img{image-rendering:auto;}',
    'html body #gacha-overlay{touch-action:pan-y;}'
    ].join('');
    (hostDoc.head||hostDoc.documentElement).appendChild(el);
    return el;
    }catch(e){return null;}}
    function renderBody76(){
    try{
    var ov=hostDoc.getElementById('gacha-overlay'),bw=hostDoc.getElementById('gacha-body71'),md=hostDoc.getElementById('gacha-modal');
    if(!ov||!bw||!md||!ov.contains(md))return false;
    if(md.getAttribute('data-gacha-theme')!==(state.uiTheme||'fresh'))return false;
    var st=md.scrollTop;
    bw.innerHTML=bodyHtml(readCards());
    ov.__gachaLastHtml=null;
    if(md.scrollTop!==st)md.scrollTop=st;
    return true;
    }catch(e){return false;}}
    var origOpenPanel76=openPanel;
    openPanel=function(){
    if(hostWindow.__gachaLocal76&&hostDoc.getElementById('gacha-overlay')&&renderBody76())return;
    var r=origOpenPanel76.apply(null,arguments);
    try{ensureV76Style();}catch(e){}
    return r;};
    function local76(name){
    var orig=hostWindow[name];
    if(!orig||orig.__v76)return;
    var wrapped=function(){
    var prev=hostWindow.__gachaLocal76;
    hostWindow.__gachaLocal76=true;
    try{return orig.apply(null,arguments);}
    finally{hostWindow.__gachaLocal76=prev;}};
    wrapped.__v76=true;
    hostWindow[name]=wrapped;}
    ['__gachaFateFlip60','__gachaFateDraw60','__gachaTarotFlip','__gachaTarotDraw',
     '__gachaFortuneMode','__gachaAskDraw','__gachaCastGua','__gachaShakeStick',
     '__gachaSwap','__gachaPrev','__gachaDetail'].forEach(local76);
    ensureV76Style();
    hostWindow.__gachaV76Internals={ensureV76Style:ensureV76Style,renderBody76:renderBody76,state:state};

'''
src=src.replace(anchor,block+anchor,1)
assert 'mufy' not in src.lower() and 'localhost' not in src
write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
man=json.loads(read('manifest.json'));man['version']='8.3.76';write('manifest.json',json.dumps(man,ensure_ascii=False,indent=2)+'\n')
ver=json.loads(read('versions.json'));ver['beta']='8.3.76';assert ver['stable']=='8.3.41'
ver['history']=[h for h in ver['history'] if h['version']!='8.3.76']
for h in ver['history']:
    if h['version']=='8.3.75':h['ref']='v8.3.75'
ver['history'].insert(0,{'version':'8.3.76','date':'2026-12-15','ref':'main','feature':FEATURE,'notes':'加强版：'+CL.split('：',1)[1]})
write('versions.json',json.dumps(ver,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
if '## v8.3.76 更新' not in readme:
    readme=readme.replace('## v8.3.75 更新','## v8.3.76 更新\n\n'+CL+'\n\n## v8.3.75 更新',1)
    write('README.md',readme)
os.makedirs(os.path.join(ROOT,'backups/v8.3.76'),exist_ok=True)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.76',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.75.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.75'" in o:return src
    return o
sj=swap(sj)
if isinstance(sj,dict) and 'name' in sj:sj['name']='角色卡抽卡 v8.3.76'
write('酒馆助手脚本-角色卡抽卡v8.3.76.json',json.dumps(sj,ensure_ascii=False,indent=2))

# ---- mock 断言升版 + v76 专项 ----
mock=read('test-env/mock-test.js')
pairs=[
 ("当前版本 v8.3.75","当前版本 v8.3.76"),
 ("当前版本 <b>v8.3.75</b>","当前版本 <b>v8.3.76</b>"),
 ("加强版 v8.3.75","加强版 v8.3.76"),
 ("channelTarget(FI.FALLBACK_VERSIONS) === '8.3.75'","channelTarget(FI.FALLBACK_VERSIONS) === '8.3.76'"),
 ("vjson.beta === '8.3.75'","vjson.beta === '8.3.76'"),
 ('"var VERSION=\'8.3.75\'"','"var VERSION=\'8.3.76\'"'),
 ("cl53[0].version === '8.3.75' && cl53[1].version === '8.3.74'","cl53[0].version === '8.3.76' && cl53[1].version === '8.3.75'"),
 ("ord53.top[1].version === '8.3.75'","ord53.top[1].version === '8.3.76'"),
 ("ord53.rest[0].version === '8.3.74' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.75')",
  "ord53.rest[0].version === '8.3.75' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.76')"),
 ('data-version-row="8.3.75"','data-version-row="8.3.76"'),
 ('data-gacha-arg="8.3.75"','data-gacha-arg="8.3.76"'),
 ("bk60.version === '8.3.75'","bk60.version === '8.3.76'"),
 ("setItem('gacha_version_lock','8.3.75')","setItem('gacha_version_lock','8.3.76')"),
 ("V72.versionLock() === '8.3.75'","V72.versionLock() === '8.3.76'"),
 ("cl53[0].feature.includes('刷新版本清单不挤窄')","cl53[0].feature.includes('切页换卡不闪屏')"),
]
for a,b in pairs:
    assert a in mock, 'mock pair '+a
    mock=mock.replace(a,b,1)
anchor_mock="host.__gachaTab('draw'); await sleep(40);\n\n // ---- v8.3.63b"
assert anchor_mock in mock
v76_test = r"""host.__gachaTab('draw'); await sleep(40);

// ---- v8.3.76 切页换卡不闪屏+滑动流畅 ----
host.__gachaTab('fortune'); await sleep(60);
host.__gachaFateDraw60(); await sleep(40);
const head76 = host.document.querySelector('.gacha-head');
const modal76 = host.document.getElementById('gacha-modal');
const tabbar76 = host.document.querySelector('.gacha-tabbar');
modal76.scrollTop = 200;
host.__gachaFateFlip60(1); await sleep(60);
assert(host.document.querySelector('.gacha-head') === head76 && host.document.getElementById('gacha-modal') === modal76 && host.document.querySelector('.gacha-tabbar') === tabbar76, 'v76翻命运签只换正文头部页签不动不闪屏');
assert(host.document.getElementById('gacha-modal').textContent.includes('你的签'), 'v76翻签结果出来');
assert(modal76.scrollTop === 200, 'v76翻签保留滚动位不跳: ' + modal76.scrollTop);
host.__gachaFortuneMode('tarot'); await sleep(60);
assert(host.document.querySelector('.gacha-head') === head76, 'v76切占卜模式只换正文不闪屏');
host.__gachaTarotDraw(); await sleep(40);
host.__gachaTarotFlip(0); await sleep(40);
assert(host.document.querySelector('.gacha-head') === head76, 'v76塔罗翻牌只换正文不闪屏');
const css76 = host.document.getElementById('gacha-v76-style');
assert(!!css76 && css76.textContent.includes('-webkit-overflow-scrolling:touch') && css76.textContent.includes('touch-action:pan-y'), 'v76惯性滚动样式在');
assert(src61.includes('renderBody76') && src61.includes('__gachaScrollAt76') && !src61.includes("transform:translateZ(0)!important;max-height"), 'v76局部渲染+滑动节流+去大图层源码在');
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px', 'v76面板仍像素满宽');
assert(!host.document.getElementById('gacha-mini60'), 'v76小窗仍删');
host.__gachaTab('draw'); await sleep(40);

 // ---- v8.3.63b"""
mock=mock.replace(anchor_mock, v76_test, 1)
write('test-env/mock-test.js',mock)
print('v76 done')
