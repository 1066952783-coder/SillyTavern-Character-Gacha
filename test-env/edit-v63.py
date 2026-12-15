#!/usr/bin/env python3
# v8.3.63: 小窗闪回根因修——防悬浮收纳插件捕获/克隆 + 小窗时不重建大窗 + 分类原地更新 + 日志不挤小窗
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.62';" in src and 'enforceMini63' not in src
FEATURE='小窗闪回根因修/防收纳盒捕获克隆/小窗不重建大窗/分类原地更新/日志不挤小窗'
CL=("v8.3.63（加强版）：小窗闪回大bug根因修好——仔细检测发现三处打架：①悬浮窗收纳插件（玻璃收纳盒那种）会把小窗/大窗抓进它的盒子或克隆一份，旧版只有团子有防收纳看守、小窗没有，被抓走后位置按盒子算就乱跳闪回，现在小窗和大窗都带防收纳标记+看守，刚被抓走立刻移回页面顶层，克隆出来的假小窗直接清掉只留真的一份；"
"②小窗开着时后台还在反复把整个大窗（1325张卡的面板）重建一遍，藏着的大窗一重建就闪、还卡，现在小窗开着绝不重建大窗，点团子/写玩后感会先展开大窗再打开，不再点了没反应或闪一下；"
"③分类时小窗每批都整块重绘、整块副API日志还被塞进小窗按钮那一行里挤成竖条（就是截图里停止分类变竖排、日志挤右边那样），现在分类进度只改数字和进度条原地更新不重绘，整块日志不再进小窗（小窗里本来就有逐条日志），日志贴按钮时如果按钮在一行里就贴在整行正下方，不再挤进一行。")
src=src.replace("var VERSION='8.3.62';","var VERSION='8.3.63';",1)
src=src.replace("var CHANGELOG = 'v8.3.62（加强版）：","var CHANGELOG = '"+CL+"v8.3.62（加强版）：",1)
old_fb=re.search(r"(\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: ')([^']*)(', notes: ')([^']*)(' \},)",src)
assert old_fb
new_fb="{ version: VERSION, date: '2026-12-15', ref: 'main', feature: '"+FEATURE+"', notes: '加强版："+CL.split('：',1)[1]+"' },\n            { version: '8.3.62', date: '2026-12-15', ref: 'v8.3.62', feature: '"+old_fb.group(2)+"', notes: '"+old_fb.group(4)+"' },"
src=src[:old_fb.start()]+new_fb+src[old_fb.end():]

BLOCK=r'''
    // ================= v8.3.63 小窗闪回根因修 =================
    /* 根因(仔细检测结论):
       1) 悬浮收纳插件(玻璃收纳盒)会抓走/克隆 position:fixed 的小窗与大窗 overlay;
          旧版只有团子有防收纳 watchdog(ensureMascotHome), 小窗/大窗没有,
          被抓进盒子后 left/top 按盒子(常带 transform/缩放)算 => 乱跳/闪回/大小调不了;
          克隆出同 id 假小窗时 getElementById 还可能拿到克隆体, 更新全打在假的身上。
       2) 小窗开着时 openPanel 仍反复整块重建藏着的大窗(1325张卡面板 innerHTML),
          重建+visibility 切换 => 闪一下大窗/卡顿; 点团子也只是重建藏着的大窗, 看着像回弹。
       3) 分类时小窗 sig 每批变化 => body 整块重绘(闪+滚动重置+日志元素被销毁再插入);
          且整块副API日志锚点命中小窗「停止分类」按钮, 被 insertBefore 进 flex 行里,
          把停止按钮挤成竖排、日志挤在右边(截图原样)。 */
    function miniOn63(){return state.miniEnabled!==false&&!!state.miniWindow;}
    function ensureV63Style(){
    var id='gacha-v63-style',el=hostDoc.getElementById(id);
    if(!el){el=hostDoc.createElement('style');el.id=id;}
    /* 高特异性, 不靠样式表顺序打架(v61 height:auto 与 v62 高度变量同特异性靠顺序, 收纳/重注入会翻盘) */
    el.textContent=
    'html body #gacha-mini60{position:fixed!important;z-index:2147483644!important;height:var(--gacha-mini-h62,auto)!important;max-height:min(92dvh,900px)!important;display:flex!important;flex-direction:column!important;overflow:hidden!important;pointer-events:auto!important;visibility:visible!important;opacity:1!important;transform:none!important}'+
    'html body #gacha-overlay.g63-mini-on{background:transparent!important;pointer-events:none!important}'+
    'html body #gacha-overlay.g63-mini-on #gacha-modal{display:none!important}'+
    'html body #gacha-mini60 #gacha-api-log{width:100%!important;flex:none!important;box-sizing:border-box!important}';
    if(hostDoc.head&&el.parentNode!==hostDoc.head)hostDoc.head.appendChild(el);
    return el;}
    try{ensureV63Style();}catch(e){}
    var rescueGuard63=false;
    function dedupeRescue63(id){
    /* 同 id 只留一份: 优先页面顶层(body 直接子级)的真身, 其余克隆体清掉;
       真身被收纳盒抓走(不在 body 顶层)就立刻移回顶层, 位置恢复按视口算 */
    var all=hostDoc.querySelectorAll('[id="'+id+'"]'),keep=null,i;
    for(i=0;i<all.length;i++){if(all[i].parentNode===hostDoc.body){keep=all[i];break;}}
    if(!keep&&all.length)keep=all[0];
    for(i=0;i<all.length;i++)if(all[i]!==keep)all[i].remove();
    if(keep){
    var v=keep.dataset&&keep.dataset.gachaVersion;
    if(v&&v!==VERSION){keep.remove();return null;} /* 旧副本/旧克隆不抢界面 */
    keep.setAttribute('data-no-capture','1');
    if(keep.dataset){keep.dataset.noCapture='1';keep.dataset.gachaVersion=VERSION;}
    if(hostDoc.body&&keep.parentNode!==hostDoc.body&&!rescueGuard63){
    rescueGuard63=true;
    try{hostDoc.body.appendChild(keep);}catch(e){}
    rescueGuard63=false;
    }}
    return keep;}
    function enforceMini63(){
    try{ensureV63Style();
    var on=miniOn63();
    var ov=dedupeRescue63('gacha-overlay');
    var el=dedupeRescue63('gacha-mini60');
    if(on){
    if(ov){ov.classList.add('gacha-mini60-on');ov.classList.add('g62-mini-on');ov.classList.add('g63-mini-on');
    ov.classList.remove('gacha-mini59');ov.setAttribute('data-mini60','mini');ov.style.visibility='';}
    if(!el&&(ov||hostDoc.getElementById('gacha-modal'))){renderMini60();el=hostDoc.getElementById('gacha-mini60');}
    if(el){miniEdges62(el);bindMiniDrag61(el);
    if(el.style.position!=='fixed')el.style.position='fixed';
    if(!miniDragging61&&el.dataset.pos62!==JSON.stringify(state.miniPos60||{}))miniApplyPos62(el);}
    }else{
    if(el)el.remove();
    if(ov){ov.classList.remove('gacha-mini60-on');ov.classList.remove('g62-mini-on');ov.classList.remove('g63-mini-on');
    ov.setAttribute('data-mini60','big');ov.style.visibility='';}
    }}catch(e){}}
    /* 收纳插件一抓走(body 顶层少了节点)立刻移回, 不等定时器; 只看 body 直接子级, 不盯全页防卡 */
    try{
    if(hostWindow.__gachaMiniObs63){try{hostWindow.__gachaMiniObs63.disconnect();}catch(e){}}
    if(typeof MutationObserver!=='undefined'&&hostDoc.body){
    var obs63=new MutationObserver(function(){
    if(rescueGuard63)return;
    var mini=hostDoc.getElementById('gacha-mini60'),ov=hostDoc.getElementById('gacha-overlay');
    if((mini&&mini.parentNode!==hostDoc.body)||(ov&&ov.parentNode!==hostDoc.body))enforceMini63();
    });
    obs63.observe(hostDoc.body,{childList:true});
    hostWindow.__gachaMiniObs63=obs63;
    }}catch(e){}
    setInterval(enforceMini63,400);
    /* 分类中: 小窗原地更新数字/进度条/逐条日志, 绝不整块重绘(不闪/不重置滚动/不销毁日志) */
    var origRenderMini63=renderMini60;
    renderMini60=function(){
    try{
    if(miniOn63()&&hostWindow.__gachaClassifying){
    var el=hostDoc.getElementById('gacha-mini60');
    var prog=el&&el.querySelector('[data-mini-prog61]');
    if(el&&prog){
    if(el.parentNode!==hostDoc.body)enforceMini63();
    var done=hostWindow.__gachaClassifyDone||0,total=hostWindow.__gachaClassifyTotal||0;
    var pct=total?Math.round(done/total*100):0;
    prog.textContent=done+'/'+total+'（'+pct+'%）';
    var bar=el.querySelector('[data-mini-clsbar61]');if(bar)bar.style.width=pct+'%';
    var info=miniCards61();
    var headB=el.querySelector('.gacha-mini60-body b');
    if(headB)headB.textContent=info.done+'/'+info.total;
    var allBar=el.querySelector('[data-mini-bar61]');
    if(allBar)allBar.style.width=(info.total?Math.round(info.done/info.total*100):0)+'%';
    var rowsSig=apiLog54.slice(0,3).map(function(e){return e.t0+e.status;}).join('|');
    if(el.dataset.rows63!==rowsSig){
    el.dataset.rows63=rowsSig;
    var sec=el.querySelector('[data-api-sec]');
    var box=sec?sec.parentNode.parentNode:null;
    if(box)box.innerHTML=apiLog54.slice(0,3).map(function(e){
    var ic=e.status==='sending'?'⏳ 发送中':e.status==='ok'?'✓ 成功':'✕ 失败';
    return '<div style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">['+apiLogClock59(e.t0)+'] '+ic+' '+esc(e.label)+' · 累计 <b data-api-sec>'+apiLogSec56(e)+'</b> 秒</div>';
    }).join('');
    }else{
    var secs=el.querySelectorAll('[data-api-sec]');
    apiLog54.slice(0,3).forEach(function(e,i){if(secs[i])secs[i].textContent=apiLogSec56(e);});
    }
    return;
    }}}
    catch(e){}
    var r=origRenderMini63.apply(null,arguments);
    enforceMini63();
    return r;};
    if(hostWindow.__gachaV61Internals)hostWindow.__gachaV61Internals.renderMini60=renderMini60;
    if(hostWindow.__gachaV60Internals)hostWindow.__gachaV60Internals.renderMini60=renderMini60;
    /* 日志锚点: 小窗分类中整块日志不进小窗(小窗已有逐条); 按钮在 flex/grid 行里时贴整行正下方不挤行 */
    var origFindAnchor63=findApiAnchor61;
    findApiAnchor61=function(){
    if(miniOn63()&&hostWindow.__gachaClassifying)return null;
    var a=origFindAnchor63();
    try{
    if(a&&a.parentNode&&a.parentNode!==hostDoc.body&&a.id!=='gacha-modal'){
    var p=a.parentNode;
    var disp='';
    try{disp=hostWindow.getComputedStyle?hostWindow.getComputedStyle(p).display:'';}catch(e){}
    if((disp==='flex'||disp==='grid'||/display\s*:\s*(flex|grid)/.test(p.getAttribute&&p.getAttribute('style')||''))&&p.children&&p.children.length<=4&&p.id!=='gacha-modal')return p;
    }}catch(e){}
    return a;};
    /* 小窗开着: openPanel 不重建藏着的大窗(闪回/卡顿根源), 只刷新小窗; 展开时才重建 */
    var origOpenPanel63=openPanel;
    openPanel=function(){
    if(miniOn63()&&hostDoc.getElementById('gacha-overlay')&&hostDoc.getElementById('gacha-mini60')){
    enforceMini63();
    try{renderMini60();}catch(e){}
    return;
    }
    var r=origOpenPanel63.apply(null,arguments);
    enforceMini63();
    return r;};
    /* 点团子/写玩后感: 先展开大窗再打开, 不再对着藏着的大窗重建(看着像闪回/没反应) */
    function expandMini63(){
    if(!miniOn63())return;
    state.miniWindow=false;saveState();miniSig61='';enforceMini63();}
    var origGachaOpen63=hostWindow.__gachaOpen;
    hostWindow.__gachaOpen=function(){expandMini63();return origGachaOpen63.apply(null,arguments);};
    var origQuickReview63=hostWindow.__gachaQuickReview;
    if(origQuickReview63)hostWindow.__gachaQuickReview=function(){expandMini63();return origQuickReview63.apply(null,arguments);};
    var origToggleMini63=hostWindow.__gachaToggleMini;
    hostWindow.__gachaToggleMini=function(){var r=origToggleMini63.apply(null,arguments);enforceMini63();return r;};
    var origMiniClose63=hostWindow.__gachaMiniClose60;
    hostWindow.__gachaMiniClose60=function(){var r=origMiniClose63.apply(null,arguments);enforceMini63();return r;};
    hostWindow.__gachaV63Internals={enforceMini63:enforceMini63,dedupeRescue63:dedupeRescue63,
    miniOn63:miniOn63,findApiAnchor61:findApiAnchor61,state:state};

'''
anchor="\n console.log('[角色卡抽卡] v' + VERSION"
assert anchor in src
src=src.replace(anchor,BLOCK+anchor,1)
write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
mf=json.loads(read('manifest.json'));mf['version']='8.3.63'
write('manifest.json',json.dumps(mf,ensure_ascii=False,indent=2)+'\n')
vj=json.loads(read('versions.json'));vj['beta']='8.3.63';vj['stable']='8.3.41'
for h in vj['history']:
    if h.get('version')=='8.3.62':h['ref']='v8.3.62'
vj['history']=[h for h in vj['history'] if h.get('version')!='8.3.63']
vj['history'].insert(0,{'version':'8.3.63','date':'2026-12-15','ref':'main','feature':FEATURE,'notes':'加强版：'+CL.split('：',1)[1]})
write('versions.json',json.dumps(vj,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
readme=readme.replace('## v8.3.62 更新','## v8.3.63 更新\n\n'+CL.split('：',1)[1]+'\n\n## v8.3.62 更新',1)
write('README.md',readme)
os.makedirs(os.path.join(ROOT,'backups/v8.3.63'),exist_ok=True)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.63',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.62.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.62'" in o:return src
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.63.json',json.dumps(swap(sj),ensure_ascii=False,indent=2))
mk=read('test-env/mock-test.js')
for a,b in [("当前版本 v8.3.62","当前版本 v8.3.63"),("当前版本 <b>v8.3.62</b>","当前版本 <b>v8.3.63</b>"),
("加强版 v8.3.62","加强版 v8.3.63"),("channelTarget(FI.FALLBACK_VERSIONS) === '8.3.62'","channelTarget(FI.FALLBACK_VERSIONS) === '8.3.63'"),
("vjson.beta === '8.3.62'","vjson.beta === '8.3.63'"),("var VERSION='8.3.62'","var VERSION='8.3.63'"),
("cl53[0].version === '8.3.62' && cl53[1].version === '8.3.61'","cl53[0].version === '8.3.63' && cl53[1].version === '8.3.62'"),
('data-changelog-ver="8.3.62"','data-changelog-ver="8.3.63"'),
("ord53.top[1].version === '8.3.62'","ord53.top[1].version === '8.3.63'"),
("ord53.rest[0].version === '8.3.61' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.62')",
 "ord53.rest[0].version === '8.3.62' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.63')"),
('data-version-row="8.3.62"','data-version-row="8.3.63"'),('data-gacha-arg="8.3.62"','data-gacha-arg="8.3.63"'),
("bk60.version === '8.3.62'","bk60.version === '8.3.63'")]:
    assert a in mk,a
    mk=mk.replace(a,b)
tests=r'''
 // ---- v8.3.63 小窗闪回根因 ----
const V63 = host.__gachaV63Internals;
assert(!!V63 && src61.includes('enforceMini63') && src61.includes('data-no-capture'), 'v63 internals+防收纳源码');
// 打开小窗
host.__gachaTab('settings'); await sleep(40);
if (!V63.state.miniWindow) host.__gachaToggleMini();
await sleep(60);
let mini63 = host.document.getElementById('gacha-mini60');
let ov63 = host.document.getElementById('gacha-overlay');
assert(!!mini63 && mini63.parentNode === host.document.body && ov63.classList.contains('g63-mini-on'), 'v63小窗正常打开在顶层');
// 模拟悬浮收纳盒抓走小窗+大窗
const glass63 = host.document.createElement('div'); glass63.id = 'fake-glass-box63';
host.document.body.appendChild(glass63);
glass63.appendChild(mini63); glass63.appendChild(ov63);
await sleep(80); // MutationObserver 应立刻移回
mini63 = host.document.getElementById('gacha-mini60'); ov63 = host.document.getElementById('gacha-overlay');
assert(mini63.parentNode === host.document.body && ov63.parentNode === host.document.body, 'v63收纳盒抓走立刻移回顶层');
// 模拟收纳盒克隆假小窗
const clone63 = mini63.cloneNode(true); glass63.appendChild(clone63);
V63.enforceMini63(); await sleep(20);
assert(host.document.querySelectorAll('[id="gacha-mini60"]').length === 1 &&
  host.document.getElementById('gacha-mini60').parentNode === host.document.body, 'v63克隆假小窗清掉只留真身');
glass63.remove();
// 小窗开着 openPanel 不重建大窗(modal 节点不变=不闪回)
const modal63 = host.document.getElementById('gacha-modal');
host.__gachaTab('owned'); await sleep(40);
assert(host.document.getElementById('gacha-modal') === modal63 && !!host.document.getElementById('gacha-mini60'), 'v63小窗时不重建大窗');
// 分类中原地更新: 先整绘一次进分类态, 再改进度不重绘(body 节点不变)
host.__gachaClassifying = true; host.__gachaClassifyDone = 5; host.__gachaClassifyTotal = 100;
host.__gachaApiLogOpen57();
V62.apiLogStart54('分类', 'test63'); await sleep(30);
assert(!host.document.querySelector('#gacha-mini60 #gacha-api-log'), 'v63整块日志不进小窗挤按钮行');
host.__gachaTab('classify'); await sleep(60); // mini 开着走 renderMini 整绘进分类态
mini63 = host.document.getElementById('gacha-mini60');
const body63 = mini63.querySelector('[data-mini-body61]');
const prog63 = mini63.querySelector('[data-mini-prog61]');
assert(!!prog63 && prog63.textContent.includes('5/100'), 'v63小窗分类进度显示');
host.__gachaClassifyDone = 20;
host.__gachaTab('classify'); await sleep(60);
assert(mini63.querySelector('[data-mini-body61]') === body63 &&
  mini63.querySelector('[data-mini-prog61]').textContent.includes('20/100'), 'v63分类原地更新不重绘不闪');
host.__gachaClassifying = false; host.__gachaClassifyDone = 0; host.__gachaClassifyTotal = 0;
// 点团子打开 = 先展开大窗
host.__gachaOpen(); await sleep(60);
assert(!host.document.getElementById('gacha-mini60') &&
  !host.document.getElementById('gacha-overlay').classList.contains('g63-mini-on') &&
  !!host.document.getElementById('gacha-modal'), 'v63点开先展开大窗不闪回');
'''
anchor2=" // ---- v8.3.28 回退修复"
assert anchor2 in mk and 'v63 internals' not in mk
mk=mk.replace(anchor2,tests+anchor2,1)
write('test-env/mock-test.js',mk)
print('v63 done')
