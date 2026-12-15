#!/usr/bin/env python3
# v8.3.70: 点设置面板变窄仍在根治(守卫升级)
# v69守卫在真机没救回: 可能可见的是收纳盒克隆面板(id被改/原面板被藏),
# 或守卫被双开代次守卫停掉, 或100vw/100%被半宽容器按比例算。
# 修: 像素锁宽(按真实视口算px)、克隆面板按data-gacha-version/类名清掉、
# 几何救援不吃代次守卫(双开也救, 只让更新版本)、祖先链变形检测(body坏挂documentElement)、
# 点按/切页/旋转后复查、800ms巡逻、修完还窄就销毁重建面板(限次防循环)。
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.69';" in src and 'fixPanelGeometry69' in src
FEATURE='点设置变窄根治/像素锁宽/克隆面板清理/点按复查/还窄自动重建'
CL=("v8.3.70（加强版）：点设置面板还是压在左半边，这版把守卫再升级根治——上一版守卫在真机没救回来，查下来可能是悬浮收纳把面板克隆了一份塞进它的盒子（克隆的那份改了名字，守卫盯着原面板没盯它），也可能是插件版和脚本版双开时守卫被停掉。这版：①面板宽度按真实屏幕像素锁死，不再用百分比让半宽盒子按比例算；②克隆出来的假面板不管改没改名字都认得出来清掉，只留真的一份；③几何救援双开也不停（只让比它更新的版本）；④每次点按、切到设置页、转屏之后都立刻复查宽度；⑤巡逻加快到不到1秒查一次；⑥修完量着还是窄，就把面板销毁重建一份新的（限次数防循环，滚动位置和当前页保留）。排版功能不变，小窗还是删的，下版补回只放复核/可疑。")
src=src.replace("var VERSION='8.3.69';","var VERSION='8.3.70';",1)
src=src.replace("var CHANGELOG = 'v8.3.69（加强版）：","var CHANGELOG = '"+CL+"v8.3.69（加强版）：",1)
old_fb=re.search(r"(\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: ')([^']*)(', notes: ')([^']*)(' \},)",src)
assert old_fb
new_fb="{ version: VERSION, date: '2026-12-15', ref: 'main', feature: '"+FEATURE+"', notes: '加强版："+CL.split('：',1)[1]+"' },\n            { version: '8.3.69', date: '2026-12-15', ref: 'v8.3.69', feature: '"+old_fb.group(2)+"', notes: '"+old_fb.group(4)+"' },"
src=src[:old_fb.start()]+new_fb+src[old_fb.end():]
anchor_feat="    var CHANGELOG_FEATURES = {\n"
assert anchor_feat in src
src=src.replace(anchor_feat,anchor_feat+"        '8.3.70': '"+FEATURE+"',\n",1)

BLOCK = r'''
    // ================= v8.3.70 点设置变窄仍在根治(守卫升级) =================
    /* v69真机没救回: 可见的可能是收纳克隆面板(id被改, 守卫盯错对象),
       或双开时代次守卫把救援停了, 或100vw/100%被半宽容器按比例算。
       修: 像素锁宽+克隆按data-gacha-version/类名清理+救援不吃代次守卫+
       祖先变形检测+点按/旋转复查+800ms巡逻+还窄销毁重建(限次)。 */
    function vw70(){try{var w=hostWindow.innerWidth||0;var vv=hostWindow.visualViewport&&hostWindow.visualViewport.width;if(vv&&vv>w)w=vv;var cw=hostDoc.documentElement&&hostDoc.documentElement.clientWidth;if(cw&&cw>w)w=cw;return Math.round(w||390);}catch(e){return 390;}}
    function vh70(){try{var h=hostWindow.innerHeight||0;var vv=hostWindow.visualViewport&&hostWindow.visualViewport.height;if(vv&&vv>h)h=vv;return Math.round(h||700);}catch(e){return 700;}}
    function modalW70(){return Math.min(540,Math.max(240,vw70()-24));}
    function ensureV70Style(){
    try{
    var el=hostDoc.getElementById('gacha-v70-style');
    if(el&&el.dataset&&el.dataset.v===VERSION){
      try{var hd=hostDoc.head;if(hd&&hd.lastElementChild!==el)hd.appendChild(el);}catch(e){}
      return el;
    }
    if(!el){el=hostDoc.createElement('style');el.id='gacha-v70-style';}
    if(el.dataset)el.dataset.v=VERSION;
    el.textContent=[
    'html body #gacha-overlay,html>#gacha-overlay{position:fixed!important;left:0!important;top:0!important;right:auto!important;bottom:auto!important;width:100vw!important;max-width:none!important;height:100vh!important;max-height:none!important;margin:0!important;transform:none!important;translate:none!important;scale:none!important;rotate:none!important;zoom:1!important;display:flex!important;align-items:flex-start!important;justify-content:center!important;padding:12px!important;box-sizing:border-box!important;}',
    'html body #gacha-overlay>#gacha-modal,html>#gacha-overlay>#gacha-modal{position:relative!important;left:auto!important;right:auto!important;width:min(540px,calc(100vw - 24px))!important;min-width:min(540px,calc(100vw - 24px))!important;max-width:540px!important;flex:0 0 auto!important;margin:0 auto!important;transform:translateZ(0)!important;translate:none!important;scale:none!important;rotate:none!important;zoom:1!important;box-sizing:border-box!important;}'
    ].join('');
    (hostDoc.head||hostDoc.documentElement).appendChild(el);
    return el;
    }catch(e){return null;}}
    function ancestorBad70(el){
    try{
    var n=el&&el.parentNode;
    while(n&&n!==hostDoc){
    if(n===hostDoc.body||n===hostDoc.documentElement){
    var cs=hostWindow.getComputedStyle?hostWindow.getComputedStyle(n):null;
    if(cs&&((cs.transform&&cs.transform!=='none')||(cs.filter&&cs.filter!=='none')||(cs.backdropFilter&&cs.backdropFilter!=='none')||/paint|layout|strict|content/.test(cs.contain||'')||/transform|filter/.test(cs.willChange||'')))return n;
    }else return n;
    n=n.parentNode;
    }
    return null;
    }catch(e){return null;}}
    function strayPanels70(keep){
    var out=[];
    try{
    hostDoc.querySelectorAll('[data-gacha-version],.gacha-panel-stable,[id="gacha-modal"]').forEach(function(el){
    if(!el||el===keep)return;
    if(keep&&keep.contains&&keep.contains(el))return;
    if(el.id==='gacha-mascot-v3'||el.id==='gacha-magic-entry')return;
    if(el.closest&&el.closest('#extensionsMenu'))return;
    out.push(el);
    });
    }catch(e){}
    return out;}
    var panelGuard70=false,rebuilds70=[],verifyTimer70=null;
    function panelBad70(){
    try{
    var all=hostDoc.querySelectorAll('[id="gacha-overlay"]');
    if(!all.length)return strayPanels70(null).length>0;
    if(all.length>1)return true;
    var ov=all[0];
    var v=ov.dataset&&ov.dataset.gachaVersion;
    if(v&&verCmp(v,VERSION)>0)return false;
    if(ov.parentNode!==hostDoc.body&&ov.parentNode!==hostDoc.documentElement)return true;
    if(ancestorBad70(ov))return true;
    if((ov.style.getPropertyValue('width')||'')!==vw70()+'px')return true;
    var modal=ov.querySelector?ov.querySelector('#gacha-modal'):null;
    if(!modal)return true;
    if((modal.style.getPropertyValue('width')||'')!==modalW70()+'px')return true;
    if(strayPanels70(ov).length)return true;
    if(ov.getBoundingClientRect){
    var r=ov.getBoundingClientRect();
    if(r.width>0&&r.width<vw70()*0.92)return true;
    var mr=modal.getBoundingClientRect?modal.getBoundingClientRect():null;
    if(mr&&mr.width>0&&mr.width<modalW70()*0.9)return true;
    }
    if(!hostDoc.getElementById('gacha-v70-style'))return true;
    return false;
    }catch(e){return false;}}
    function fixPanelGeometry70(reason){
    if(panelGuard70)return false;
    panelGuard70=true;
    try{
    ensureV70Style();
    var all=[].slice.call(hostDoc.querySelectorAll('[id="gacha-overlay"]'));
    var keep=null,i;
    for(i=0;i<all.length;i++){var vv=all[i].dataset&&all[i].dataset.gachaVersion;if(vv&&verCmp(vv,VERSION)>0)return false;}
    for(i=0;i<all.length;i++){if((all[i].parentNode===hostDoc.body||all[i].parentNode===hostDoc.documentElement)&&all[i].querySelector&&all[i].querySelector('#gacha-modal')){keep=all[i];break;}}
    if(!keep)for(i=0;i<all.length;i++){if(all[i].querySelector&&all[i].querySelector('#gacha-modal')){keep=all[i];break;}}
    if(!keep)keep=all[0]||null;
    all.forEach(function(el){if(el!==keep)el.remove();});
    strayPanels70(keep).forEach(function(el){try{el.remove();}catch(e){}});
    if(!keep)return false;
    var modal=keep.querySelector?keep.querySelector('#gacha-modal'):null;
    if(!modal)return false;
    keep.id='gacha-overlay';
    keep.setAttribute('data-no-capture','1');
    if(keep.dataset){keep.dataset.noCapture='1';keep.dataset.gachaVersion=VERSION;}
    if(keep.classList){keep.classList.remove('gacha-mini60-on');keep.classList.remove('g62-mini-on');keep.classList.remove('g63-mini-on');keep.classList.remove('gacha-mini59');}
    keep.setAttribute('data-mini60','big');
    var bodyBad=ancestorBad70(hostDoc.body?{parentNode:hostDoc.body}:keep);
    var home=(bodyBad===hostDoc.body&&hostDoc.documentElement)?hostDoc.documentElement:hostDoc.body;
    if(home&&keep.parentNode!==home)home.appendChild(keep);
    if(modal.parentNode!==keep)keep.appendChild(modal);
    var setP=function(el,props){Object.keys(props).forEach(function(k){try{
    if((el.style.getPropertyValue(k)||'')!==String(props[k])||el.style.getPropertyPriority(k)!=='important')el.style.setProperty(k,props[k],'important');
    }catch(e){}});};
    setP(keep,{position:'fixed',left:'0px',top:'0px',right:'auto',bottom:'auto',width:vw70()+'px','max-width':'none',height:vh70()+'px','max-height':'none',margin:'0px',transform:'none',translate:'none',scale:'none',rotate:'none',zoom:'1',display:'flex','align-items':'flex-start','justify-content':'center',padding:'12px','box-sizing':'border-box',visibility:'visible','pointer-events':'auto'});
    setP(modal,{position:'relative',left:'auto',right:'auto',width:modalW70()+'px','min-width':modalW70()+'px','max-width':'540px',flex:'0 0 auto',margin:'0 auto',transform:'translateZ(0)',translate:'none',scale:'none',rotate:'none',zoom:'1','box-sizing':'border-box'});
    bindPanelAttr69(keep);
    return true;
    }catch(e){return false;}
    finally{panelGuard70=false;}}
    function verify70(){
    try{
    var ov=hostDoc.getElementById('gacha-overlay');if(!ov)return;
    var modal=ov.querySelector?ov.querySelector('#gacha-modal'):null;
    var r=ov.getBoundingClientRect?ov.getBoundingClientRect():null;
    var mr=modal&&modal.getBoundingClientRect?modal.getBoundingClientRect():null;
    var narrow=(r&&r.width>0&&r.width<vw70()*0.92)||(mr&&mr.width>0&&mr.width<modalW70()*0.9);
    if(!narrow)return;
    var now=Date.now();
    rebuilds70=rebuilds70.filter(function(t){return now-t<10000;});
    if(rebuilds70.length>=3){
    try{if(hostDoc.documentElement&&ov.parentNode!==hostDoc.documentElement)hostDoc.documentElement.appendChild(ov);fixPanelGeometry70('lastresort');}catch(e){}
    return;
    }
    rebuilds70.push(now);
    var st=modal?modal.scrollTop:0;
    try{ov.remove();}catch(e){}
    try{openPanel();}catch(e){}
    var nm=hostDoc.getElementById('gacha-modal');if(nm&&st)nm.scrollTop=st;
    }catch(e){}}
    function scheduleVerify70(){
    if(verifyTimer70)clearTimeout(verifyTimer70);
    verifyTimer70=setTimeout(verify70,90);
    }
    function checkPanel70(){var did=false;if(panelBad70())did=fixPanelGeometry70('check');scheduleVerify70();return did;}
    /* 旧巡逻/观察器改走新守卫 */
    panelBad69=panelBad70;fixPanelGeometry69=fixPanelGeometry70;checkPanel69=checkPanel70;
    var origOpenPanel70=openPanel;
    openPanel=function(){
    var r=origOpenPanel70.apply(null,arguments);
    try{fixPanelGeometry70('open');[0,80,350,900].forEach(function(d){setTimeout(checkPanel70,d);});}catch(e){}
    return r;};
    /* 点按(含点设置页签)后复查: 收纳常在点按后抓走/克隆 */
    try{
    if(hostWindow.__gachaTapFix70)hostDoc.removeEventListener('click',hostWindow.__gachaTapFix70,true);
    var tapFix70=function(){if(!hostDoc.getElementById('gacha-overlay'))return;[0,120,400].forEach(function(d){setTimeout(checkPanel70,d);});};
    hostWindow.__gachaTapFix70=tapFix70;
    hostDoc.addEventListener('click',tapFix70,true);
    hostWindow.addEventListener('resize',function(){setTimeout(checkPanel70,60);});
    hostWindow.addEventListener('orientationchange',function(){setTimeout(checkPanel70,120);});
    }catch(e){}
    /* 巡逻800ms: 只在面板开着时查, 坏了才动手 */
    setInterval(function(){
    try{
    if(hostDoc.hidden)return;
    if(!hostDoc.getElementById('gacha-overlay'))return;
    checkPanel70();
    }catch(e){}
    },800);
    ensureV70Style();
    hostWindow.__gachaV70Internals={ensureV70Style:ensureV70Style,fixPanelGeometry70:fixPanelGeometry70,checkPanel70:checkPanel70,panelBad70:panelBad70,verify70:verify70,vw70:vw70,modalW70:modalW70,strayPanels70:strayPanels70,state:state};

'''
anchor="\n console.log('[角色卡抽卡] v' + VERSION + ' 已加载"
assert anchor in src
src=src.replace(anchor,BLOCK+anchor,1)

write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
mf=json.loads(read('manifest.json'));mf['version']='8.3.70'
write('manifest.json',json.dumps(mf,ensure_ascii=False,indent=2)+'\n')
vj=json.loads(read('versions.json'));vj['beta']='8.3.70';vj['stable']='8.3.41'
for h in vj['history']:
    if h.get('version')=='8.3.69':h['ref']='v8.3.69'
vj['history']=[h for h in vj['history'] if h.get('version')!='8.3.70']
vj['history'].insert(0,{'version':'8.3.70','date':'2026-12-15','ref':'main','feature':FEATURE,'notes':'加强版：'+CL.split('：',1)[1]})
write('versions.json',json.dumps(vj,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
readme=readme.replace('## v8.3.69 更新','## v8.3.70 更新\n\n'+CL.split('：',1)[1]+'\n\n## v8.3.69 更新',1)
write('README.md',readme)
os.makedirs(os.path.join(ROOT,'backups/v8.3.70'),exist_ok=True)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.70',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.69.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.69'" in o:return src
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.70.json',json.dumps(swap(sj),ensure_ascii=False,indent=2))

# ---- mock 更新 ----
mk=read('test-env/mock-test.js')
for a,b in [("当前版本 v8.3.69","当前版本 v8.3.70"),("当前版本 <b>v8.3.69</b>","当前版本 <b>v8.3.70</b>"),
("加强版 v8.3.69","加强版 v8.3.70"),("channelTarget(FI.FALLBACK_VERSIONS) === '8.3.69'","channelTarget(FI.FALLBACK_VERSIONS) === '8.3.70'"),
("vjson.beta === '8.3.69'","vjson.beta === '8.3.70'"),("var VERSION='8.3.69'","var VERSION='8.3.70'"),
("cl53[0].version === '8.3.69' && cl53[1].version === '8.3.68'","cl53[0].version === '8.3.70' && cl53[1].version === '8.3.69'"),
('data-changelog-ver="8.3.69"','data-changelog-ver="8.3.70"'),
("ord53.top[1].version === '8.3.69'","ord53.top[1].version === '8.3.70'"),
("ord53.rest[0].version === '8.3.68' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.69')",
 "ord53.rest[0].version === '8.3.69' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.70')"),
('data-version-row="8.3.69"','data-version-row="8.3.70"'),('data-gacha-arg="8.3.69"','data-gacha-arg="8.3.70"'),
("bk60.version === '8.3.69'","bk60.version === '8.3.70'"),
("cl53[0].feature.includes('面板变窄')","cl53[0].feature.includes('点设置变窄')"),
("host.document.head.lastElementChild.id === 'gacha-v69-style'","host.document.head.lastElementChild.id === 'gacha-v70-style'"),
("ov69.parentNode === host.document.body && ov69.style.getPropertyValue('width') === '100vw'","ov69.parentNode === host.document.body && ov69.style.getPropertyValue('width') === host.innerWidth + 'px'"),
("ov69.style.getPropertyValue('width') === '100vw' && !/scale|matrix/","ov69.style.getPropertyValue('width') === host.innerWidth + 'px' && !/scale|matrix/"),
("modal69.style.getPropertyValue('width') === '100%' && modal69.style.getPropertyValue('max-width') === '540px'","modal69.style.getPropertyValue('width') === '540px' && modal69.style.getPropertyValue('max-width') === '540px'"),
("host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === '100vw'","host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px'")]:
    assert a in mk,a
    mk=mk.replace(a,b)
anchor_mk=" // ---- v8.3.63b 分类按钮+占卜锚点 ----"
assert anchor_mk in mk
v70_mk = r''' // ---- v8.3.70 点设置变窄根治(守卫升级) ----
const V70 = host.__gachaV70Internals;
assert(!!V70 && typeof V70.fixPanelGeometry70 === 'function' && typeof V70.verify70 === 'function', 'v70 internals');
const css70 = host.document.getElementById('gacha-v70-style');
assert(!!css70 && css70.textContent.includes('#gacha-overlay') && css70.textContent.includes('min(540px,calc(100vw - 24px))'), 'v70像素锁宽样式');
host.__gachaTab('settings'); await sleep(60);
let ov70 = host.document.getElementById('gacha-overlay');
assert(!!ov70 && ov70.parentNode === host.document.body && ov70.style.getPropertyValue('width') === host.innerWidth + 'px', 'v70点设置面板像素满宽');
assert(host.document.getElementById('gacha-modal').style.getPropertyValue('width') === '540px', 'v70内层像素锁宽');
// 克隆面板(id被改, 靠data-gacha-version认) + 原面板被抓进半宽盒子且inline被剥
const box70 = host.document.createElement('div');
box70.id = 'fake-capture-box70'; box70.style.cssText = 'position:fixed;left:0;top:0;width:50%;overflow:hidden;';
host.document.body.appendChild(box70);
const clone70 = ov70.cloneNode(true); clone70.id = 'captured-clone70';
clone70.querySelector('#gacha-modal').id = 'captured-modal70';
box70.appendChild(clone70);
box70.appendChild(ov70); ov70.removeAttribute('style');
V70.checkPanel70(); await sleep(30);
ov70 = host.document.getElementById('gacha-overlay');
assert(!host.document.getElementById('captured-clone70') && !host.document.getElementById('captured-modal70'), 'v70克隆面板清掉');
assert(ov70.parentNode === host.document.body && ov70.style.getPropertyValue('width') === host.innerWidth + 'px', 'v70原面板移回顶层像素满宽');
// 双开代次被别的副本占了, 救援不停
const genSave70 = host.__gachaGen; host.__gachaGen = 99999;
ov70.style.setProperty('width', '48%', 'important');
V70.checkPanel70(); await sleep(30);
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px', 'v70双开救援不停');
host.__gachaGen = genSave70;
// 点按后被抓窄, 点按复查自动救回
host.document.dispatchEvent(new host.MouseEvent('click', { bubbles: true }));
ov70.style.setProperty('width', '50%', 'important');
await sleep(560);
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px', 'v70点按后复查救回');
// body被变形: 面板挂documentElement逃逸, body恢复后挂回body
host.document.body.style.transform = 'translateX(0)';
V70.checkPanel70(); await sleep(30);
assert(host.document.getElementById('gacha-overlay').parentNode === host.document.documentElement, 'v70 body变形挂顶层逃逸');
host.document.body.style.transform = '';
V70.checkPanel70(); await sleep(30);
assert(host.document.getElementById('gacha-overlay').parentNode === host.document.body, 'v70 body恢复挂回body');
// 量着还窄: 销毁重建一份新面板
const rectSave70 = host.Element.prototype.getBoundingClientRect;
host.Element.prototype.getBoundingClientRect = function () {
    if (this.id === 'gacha-overlay' || this.id === 'gacha-modal') return { left: 0, right: 200, top: 0, bottom: 600, width: 200, height: 600 };
    if (this.id === 'gacha-mascot-v3') return { left: 900, right: 966, top: 300, bottom: 380, width: 66, height: 80 };
    return rectSave70.call(this);
};
const ovBefore70 = host.document.getElementById('gacha-overlay');
V70.verify70(); await sleep(60);
const ovAfter70 = host.document.getElementById('gacha-overlay');
assert(!!ovAfter70 && ovAfter70 !== ovBefore70 && !!host.document.getElementById('gacha-modal'), 'v70还窄自动重建面板');
host.Element.prototype.getBoundingClientRect = rectSave70;
box70.remove();
host.__gachaTab('draw'); await sleep(60);
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px', 'v70重建后仍像素满宽');
assert(!host.document.getElementById('gacha-mini60'), 'v70小窗仍删');

'''
mk=mk.replace(anchor_mk, v70_mk+anchor_mk,1)
write('test-env/mock-test.js',mk)
print('v70 done')
