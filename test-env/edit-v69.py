#!/usr/bin/env python3
# v8.3.69: 面板变窄左半边根治
# 根因: v65为治卡顿断开立即救援MutationObserver, 只剩6s巡逻且只查parentNode;
# 悬浮收纳在openPanel之后抓走overlay(进带transform的盒子)或改inline width/transform,
# 面板就按半宽盒子算压在左半边, 巡逻还跳过滑动/打字, 长时间没人救。
# 修: 几何守卫(满宽100vw+modal锁min(540,100vw-24)+transform清零, inline!important),
# 打开后0/80/350/900ms复查, body观察器一抓走立刻移回, style被改立刻纠回,
# 克隆overlay/modal清掉只留真身, 2s轻巡逻只在几何坏时才动手(不伤流畅)。
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.68';" in src and 'ensureV67Style' in src
FEATURE='面板变窄左半边根治/几何守卫满宽/收纳抓走立刻移回/克隆面板清理'
CL=("v8.3.69（加强版）：面板变窄压在左半边的 bug 根治——查清是悬浮收纳插件在面板打开之后把整个面板抓进它的盒子（或改小面板宽度/加缩放），面板就按半宽的盒子算、压在左半边，之前的巡逻要等好几秒、还只看位置不看宽度，所以一直救不回来。这版加几何守卫：面板宽度锁满整个屏幕宽、内层锁满宽不许缩、缩放变形清零；打开后立刻和稍后几次复查，被抓走马上移回页面顶层，宽度被改马上纠回，克隆出来的假面板清掉只留真的一份。排版和功能不变，小窗还是删的，下版补回只放复核/可疑。")
src=src.replace("var VERSION='8.3.68';","var VERSION='8.3.69';",1)
src=src.replace("var CHANGELOG = 'v8.3.68（加强版）：","var CHANGELOG = '"+CL+"v8.3.68（加强版）：",1)
old_fb=re.search(r"(\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: ')([^']*)(', notes: ')([^']*)(' \},)",src)
assert old_fb
new_fb="{ version: VERSION, date: '2026-12-15', ref: 'main', feature: '"+FEATURE+"', notes: '加强版："+CL.split('：',1)[1]+"' },\n            { version: '8.3.68', date: '2026-12-15', ref: 'v8.3.68', feature: '"+old_fb.group(2)+"', notes: '"+old_fb.group(4)+"' },"
src=src[:old_fb.start()]+new_fb+src[old_fb.end():]
anchor_feat="    var CHANGELOG_FEATURES = {\n"
assert anchor_feat in src
src=src.replace(anchor_feat,anchor_feat+"        '8.3.69': '"+FEATURE+"',\n",1)

def rep(a,b,n=1):
    global src
    assert a in src, a[:160]
    src=src.replace(a,b,n)

# ---- 1 首帧就满宽: S.overlay/S.modal 内联几何锁死 ----
rep("overlay: 'position:fixed!important;inset:0!important;width:100%!important;height:100%!important;",
    "overlay: 'position:fixed!important;left:0!important;top:0!important;right:0!important;bottom:0!important;inset:0!important;width:100vw!important;max-width:100vw!important;height:100vh!important;max-height:100vh!important;margin:0!important;transform:none!important;translate:none!important;scale:none!important;rotate:none!important;zoom:1!important;")
rep("modal: 'position:relative!important;width:100%!important;max-width:540px!important;",
    "modal: 'position:relative!important;width:100%!important;min-width:0!important;max-width:540px!important;margin:0 auto!important;transform:translateZ(0)!important;")
rep("background-color:#fffdf6!important;flex:0 1 auto!important;",
    "background-color:#fffdf6!important;flex:1 1 auto!important;")

# ---- 2 openPanel 自检阈值: 半宽也算坏(旧阈值<200px, 半宽约200px漏检) ----
rep("if (badBg || (r.width > 0 && r.width < 200) || (r.height > 0 && r.height < 80)) {",
    "if (badBg || (r.width > 0 && hostWindow.innerWidth && r.width < Math.min(540, hostWindow.innerWidth - 24) * 0.9) || (r.height > 0 && r.height < 80)) {")
rep("m.style.setProperty('width', '100%', 'important');\n                    m.style.setProperty('max-width', '540px', 'important');",
    "m.style.setProperty('width', '100%', 'important');\n                    m.style.setProperty('min-width', '0', 'important');\n                    m.style.setProperty('max-width', '540px', 'important');\n                    m.style.setProperty('flex', '1 1 auto', 'important');")

# ---- 3 v69 几何守卫块: 插在加载完成日志之前 ----
BLOCK = r'''
    // ================= v8.3.69 面板变窄左半边根治 =================
    /* 根因: v65断开立即救援观察器后只剩6s巡逻且只查parentNode(还跳过滑动/打字);
       悬浮收纳在openPanel之后抓走overlay进带transform的半宽盒子, 或改inline
       width/transform缩放, 面板就压左半边长时间没人救(截图原样)。
       修: 几何守卫锁满宽+清变形; 打开后多次复查; body观察器一抓走立刻移回;
       overlay的style被改立刻纠回; 克隆overlay/modal清掉; 轻巡逻只在几何坏时动手。 */
    function ensureV69Style(){
    try{
    var el=hostDoc.getElementById('gacha-v69-style');
    if(el&&el.dataset&&el.dataset.v===VERSION){
      try{var hd=hostDoc.head;if(hd&&hd.lastElementChild!==el)hd.appendChild(el);}catch(e){}
      return el;
    }
    if(!el){el=hostDoc.createElement('style');el.id='gacha-v69-style';}
    if(el.dataset)el.dataset.v=VERSION;
    el.textContent=[
    'html body #gacha-overlay{position:fixed!important;left:0!important;top:0!important;right:0!important;bottom:0!important;inset:0!important;width:100vw!important;max-width:100vw!important;height:100vh!important;max-height:100vh!important;margin:0!important;transform:none!important;translate:none!important;scale:none!important;rotate:none!important;zoom:1!important;display:flex!important;align-items:flex-start!important;justify-content:center!important;padding:12px!important;box-sizing:border-box!important;}',
    'html body #gacha-overlay>#gacha-modal{position:relative!important;left:auto!important;right:auto!important;width:100%!important;min-width:0!important;max-width:540px!important;flex:1 1 auto!important;margin:0 auto!important;transform:translateZ(0)!important;translate:none!important;scale:none!important;rotate:none!important;zoom:1!important;box-sizing:border-box!important;}'
    ].join('');
    (hostDoc.head||hostDoc.documentElement).appendChild(el);
    return el;
    }catch(e){return null;}}
    var panelGuard69=false,panelTimers69=[],panelAttrObs69=null,panelAttrTarget69=null;
    function panelInlineBad69(el,isModal){
    try{
    if(!el||!el.style)return false;
    var w=el.style.getPropertyValue('width')||'';
    var tr=el.style.getPropertyValue('transform')||'';
    if(/scale|matrix/.test(tr))return true;
    if(isModal)return w!=='100%';
    return w!=='100vw';
    }catch(e){return false;}}
    function panelBad69(){
    try{
    var all=hostDoc.querySelectorAll('[id="gacha-overlay"]');
    if(!all.length)return false;
    if(all.length>1)return true;
    var ov=all[0];
    if(ov.parentNode!==hostDoc.body)return true;
    if(panelInlineBad69(ov,false))return true;
    var modal=ov.querySelector?ov.querySelector('#gacha-modal'):null;
    var modals=hostDoc.querySelectorAll('[id="gacha-modal"]');
    if(modals.length>1||(modals.length&&!modal))return true;
    if(modal&&panelInlineBad69(modal,true))return true;
    var vw=hostWindow.innerWidth||0;
    if(vw>0&&ov.getBoundingClientRect){
    var r=ov.getBoundingClientRect();
    if(r.width>0&&r.width<vw*0.92)return true;
    if(modal&&modal.getBoundingClientRect){
    var mr=modal.getBoundingClientRect(),exp=Math.min(540,vw-24);
    if(mr.width>0&&mr.width<exp*0.9)return true;
    }}
    if(!hostDoc.getElementById('gacha-v69-style'))return true;
    return false;
    }catch(e){return false;}}
    function bindPanelAttr69(ov){
    try{
    if(typeof MutationObserver==='undefined'||!ov)return;
    if(panelAttrTarget69===ov&&panelAttrObs69)return;
    if(panelAttrObs69){try{panelAttrObs69.disconnect();}catch(e){}}
    panelAttrTarget69=ov;
    panelAttrObs69=new MutationObserver(function(){
    if(panelGuard69)return;
    if(panelBad69())fixPanelGeometry69('attr');
    });
    panelAttrObs69.observe(ov,{attributes:true,attributeFilter:['style','class']});
    }catch(e){}}
    function fixPanelGeometry69(reason){
    try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return false;}catch(e){}
    if(panelGuard69)return false;
    var needGeo69=panelBad69();
    panelGuard69=true;
    try{
    ensureV69Style();
    var all=[].slice.call(hostDoc.querySelectorAll('[id="gacha-overlay"]'));
    if(!all.length)return false;
    var keep=null,i;
    for(i=0;i<all.length;i++){if(all[i].parentNode===hostDoc.body&&all[i].querySelector&&all[i].querySelector('#gacha-modal')&&(!all[i].dataset||all[i].dataset.gachaVersion===VERSION)){keep=all[i];break;}}
    if(!keep)for(i=0;i<all.length;i++){if(all[i].querySelector&&all[i].querySelector('#gacha-modal')){keep=all[i];break;}}
    if(!keep)keep=all[0];
    all.forEach(function(el){if(el!==keep)el.remove();});
    var modal=keep.querySelector?keep.querySelector('#gacha-modal'):null;
    [].slice.call(hostDoc.querySelectorAll('[id="gacha-modal"]')).forEach(function(m){
    if(m!==modal)m.remove();
    });
    if(!modal){var stray=hostDoc.getElementById('gacha-modal');if(stray){keep.appendChild(stray);modal=stray;}}
    keep.id='gacha-overlay';
    keep.setAttribute('data-no-capture','1');
    if(keep.dataset){keep.dataset.noCapture='1';keep.dataset.gachaVersion=VERSION;}
    if(keep.classList){keep.classList.remove('gacha-mini60-on');keep.classList.remove('g62-mini-on');keep.classList.remove('g63-mini-on');keep.classList.remove('gacha-mini59');}
    keep.setAttribute('data-mini60','big');
    if(hostDoc.body&&keep.parentNode!==hostDoc.body)hostDoc.body.appendChild(keep);
    var setIfDiff69=function(el,props){Object.keys(props).forEach(function(k){try{
    var cur=(el.style.getPropertyValue(k)||'').replace(/\s+/g,'').replace(/0px/g,'0');
    var want=String(props[k]).replace(/\s+/g,'').replace(/0px/g,'0');
    if(cur!==want||el.style.getPropertyPriority(k)!=='important')el.style.setProperty(k,props[k],'important');
    }catch(e){}});};
    var op={position:'fixed',left:'0',top:'0',right:'0',bottom:'0',width:'100vw','max-width':'100vw',height:'100vh','max-height':'100vh',margin:'0',transform:'none',translate:'none',scale:'none',rotate:'none',zoom:'1',display:'flex','align-items':'flex-start','justify-content':'center',padding:'12px','box-sizing':'border-box',visibility:'visible','pointer-events':'auto'};
    if(needGeo69)setIfDiff69(keep,op);
    if(modal){
    if(modal.parentNode!==keep)keep.appendChild(modal);
    var mp={position:'relative',left:'auto',right:'auto',width:'100%','min-width':'0','max-width':'540px',flex:'1 1 auto',margin:'0 auto',transform:'translateZ(0)',translate:'none',scale:'none',rotate:'none',zoom:'1','box-sizing':'border-box'};
    if(needGeo69)setIfDiff69(modal,mp);
    }
    bindPanelAttr69(keep);
    return true;
    }catch(e){return false;}
    finally{panelGuard69=false;}}
    function checkPanel69(){if(panelBad69())return fixPanelGeometry69('check');return false;}
    function schedulePanelFix69(){
    panelTimers69.forEach(function(t){clearTimeout(t);});
    panelTimers69=[0,80,350,900].map(function(d){return setTimeout(checkPanel69,d);});
    }
    var origOpenPanel69=openPanel;
    openPanel=function(){
    var r=origOpenPanel69.apply(null,arguments);
    try{fixPanelGeometry69('open');schedulePanelFix69();}catch(e){}
    return r;};
    /* 一抓走立刻移回: 只看body直接子级增删, 回调只做便宜检查, 不伤流畅 */
    try{
    if(hostWindow.__gachaPanelObs69){try{hostWindow.__gachaPanelObs69.disconnect();}catch(e){}}
    if(typeof MutationObserver!=='undefined'&&hostDoc.body){
    var obs69=new MutationObserver(function(){
    if(panelGuard69)return;
    var ov=hostDoc.getElementById('gacha-overlay');
    if(ov&&(ov.parentNode!==hostDoc.body||hostDoc.querySelectorAll('[id="gacha-overlay"]').length>1))fixPanelGeometry69('capture');
    });
    obs69.observe(hostDoc.body,{childList:true});
    hostWindow.__gachaPanelObs69=obs69;
    }}catch(e){}
    /* 轻巡逻: 2s查一次几何, 坏了才动手; 滑动/打字也救(只改几何不重建面板) */
    setInterval(function(){
    try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;}catch(e){}
    if(hostDoc.hidden)return;
    checkPanel69();
    },2000);
    ensureV69Style();
    hostWindow.__gachaV69Internals={ensureV69Style:ensureV69Style,fixPanelGeometry69:fixPanelGeometry69,checkPanel69:checkPanel69,panelBad69:panelBad69,schedulePanelFix69:schedulePanelFix69,state:state};

'''
anchor="\n console.log('[角色卡抽卡] v' + VERSION + ' 已加载"
assert anchor in src
src=src.replace(anchor,BLOCK+anchor,1)

write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
mf=json.loads(read('manifest.json'));mf['version']='8.3.69'
write('manifest.json',json.dumps(mf,ensure_ascii=False,indent=2)+'\n')
vj=json.loads(read('versions.json'));vj['beta']='8.3.69';vj['stable']='8.3.41'
for h in vj['history']:
    if h.get('version')=='8.3.68':h['ref']='v8.3.68'
vj['history']=[h for h in vj['history'] if h.get('version')!='8.3.69']
vj['history'].insert(0,{'version':'8.3.69','date':'2026-12-15','ref':'main','feature':FEATURE,'notes':'加强版：'+CL.split('：',1)[1]})
write('versions.json',json.dumps(vj,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
readme=readme.replace('## v8.3.68 更新','## v8.3.69 更新\n\n'+CL.split('：',1)[1]+'\n\n## v8.3.68 更新',1)
write('README.md',readme)
os.makedirs(os.path.join(ROOT,'backups/v8.3.69'),exist_ok=True)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.69',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.68.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.68'" in o:return src
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.69.json',json.dumps(swap(sj),ensure_ascii=False,indent=2))

# ---- mock 更新 ----
mk=read('test-env/mock-test.js')
for a,b in [("当前版本 v8.3.68","当前版本 v8.3.69"),("当前版本 <b>v8.3.68</b>","当前版本 <b>v8.3.69</b>"),
("加强版 v8.3.68","加强版 v8.3.69"),("channelTarget(FI.FALLBACK_VERSIONS) === '8.3.68'","channelTarget(FI.FALLBACK_VERSIONS) === '8.3.69'"),
("vjson.beta === '8.3.68'","vjson.beta === '8.3.69'"),("var VERSION='8.3.68'","var VERSION='8.3.69'"),
("cl53[0].version === '8.3.68' && cl53[1].version === '8.3.67'","cl53[0].version === '8.3.69' && cl53[1].version === '8.3.68'"),
('data-changelog-ver="8.3.68"','data-changelog-ver="8.3.69"'),
("ord53.top[1].version === '8.3.68'","ord53.top[1].version === '8.3.69'"),
("ord53.rest[0].version === '8.3.67' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.68')",
 "ord53.rest[0].version === '8.3.68' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.69')"),
('data-version-row="8.3.68"','data-version-row="8.3.69"'),('data-gacha-arg="8.3.68"','data-gacha-arg="8.3.69"'),
("bk60.version === '8.3.68'","bk60.version === '8.3.69'")]:
    assert a in mk,a
    mk=mk.replace(a,b)
if "cl53[0].feature.includes('排版改回v66')" in mk:
    mk=mk.replace("cl53[0].feature.includes('排版改回v66')","cl53[0].feature.includes('面板变窄')")
# v69 专项断言: 插在 v63b 段之前
anchor_mk=" // ---- v8.3.63b 分类按钮+占卜锚点 ----"
assert anchor_mk in mk
v69_mk = r''' // ---- v8.3.69 面板变窄左半边根治 ----
const V69 = host.__gachaV69Internals;
assert(!!V69 && typeof V69.fixPanelGeometry69 === 'function' && typeof V69.checkPanel69 === 'function', 'v69 internals');
const css69 = host.document.getElementById('gacha-v69-style');
assert(!!css69 && css69.textContent.includes('#gacha-overlay{position:fixed!important') && css69.textContent.includes('width:100vw!important') && css69.textContent.includes('#gacha-overlay>#gacha-modal') && css69.textContent.includes('max-width:540px!important'), 'v69满宽几何样式');
host.__gachaTab('draw'); await sleep(40);
let ov69 = host.document.getElementById('gacha-overlay');
assert(!!ov69 && ov69.parentNode === host.document.body && ov69.style.getPropertyValue('width') === '100vw', 'v69打开面板满宽在顶层');
// 模拟悬浮收纳: 抓进半宽盒子 + 改inline宽度/缩放 + 克隆一份
const box69 = host.document.createElement('div');
box69.id = 'fake-capture-box69'; box69.style.cssText = 'position:fixed;left:0;top:0;width:50%;transform:scale(.9);';
host.document.body.appendChild(box69);
box69.appendChild(ov69);
ov69.style.setProperty('width', '50%', 'important');
ov69.style.setProperty('transform', 'scale(.5)', 'important');
const clone69 = ov69.cloneNode(true); host.document.body.appendChild(clone69);
assert(host.document.querySelectorAll('[id="gacha-overlay"]').length === 2, 'v69模拟克隆面板两份');
V69.checkPanel69(); await sleep(20);
ov69 = host.document.getElementById('gacha-overlay');
assert(host.document.querySelectorAll('[id="gacha-overlay"]').length === 1 && ov69.parentNode === host.document.body, 'v69被抓走立刻移回顶层+克隆清掉');
assert(ov69.style.getPropertyValue('width') === '100vw' && !/scale|matrix/.test(ov69.style.getPropertyValue('transform')), 'v69宽度纠回100vw变形清零');
const modal69 = host.document.getElementById('gacha-modal');
assert(!!modal69 && modal69.parentNode === ov69 && modal69.style.getPropertyValue('width') === '100%' && modal69.style.getPropertyValue('max-width') === '540px', 'v69内层锁满宽不缩');
// 观察器: 再抓走一次, 不手动调用也应自动移回
box69.appendChild(ov69); await sleep(120);
assert(host.document.getElementById('gacha-overlay').parentNode === host.document.body, 'v69观察器抓走自动移回');
// style被改窄: 属性观察器纠回
ov69.style.setProperty('width', '48%', 'important'); await sleep(120);
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === '100vw', 'v69宽度被改自动纠回');
box69.remove();
assert(!host.document.getElementById('gacha-mini60'), 'v69小窗仍删');

'''
mk=mk.replace(anchor_mk, v69_mk+anchor_mk,1)
mk=mk.replace("assert(host.document.head.lastElementChild === fxHealed, '救援：样式移到 head 最后压过主题覆盖');",
"assert(!!fxHealed && host.document.head.lastElementChild && host.document.head.lastElementChild.id === 'gacha-v69-style', '救援：几何样式在head最后压过覆盖');")
write('test-env/mock-test.js',mk)
print('v69 done')
