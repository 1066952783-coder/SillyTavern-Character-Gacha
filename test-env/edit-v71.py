#!/usr/bin/env python3
# v8.3.71: 开关巨大/页签截断修, 面板满宽保持
# 截图(AO3主题 v8.3.70): 面板已满宽, 但设置里开关62x36占小半行把说明挤成窄列;
# 页签7个挤一行, 字距+字号让「占卜」被挤截断。
# 修: 开关缩52x30(圆钮24)并用高特异性样式锁死尺寸防宿主CSS撑大;
# 页签等宽flex:1 1 0+min-width:0+字距0+字号14+不截断; 面板几何守卫(v70)不动。
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.70';" in src and 'fixPanelGeometry70' in src
FEATURE='开关缩小锁尺寸/页签等宽不截断/面板满宽保持'
CL=("v8.3.71（加强版）：开关巨大、页签截断修——上一版面板满宽救回来了，但设置里开关太大占小半行、把说明文字挤成窄列，页签七个挤一行「占卜」还被挤截断。这版：①开关缩到正常大小（52×30，圆钮24），尺寸锁死不被酒馆美化撑大，说明文字有地方展开；②页签七个严格等宽、字距归零、字号统一，哪个页签的字都完整显示不截断，选中块也不再挤邻居；③面板满宽守卫保持上一版原样，小窗还是删的，下版补回只放复核/可疑。")
src=src.replace("var VERSION='8.3.70';","var VERSION='8.3.71';",1)
src=src.replace("var CHANGELOG = 'v8.3.70（加强版）：","var CHANGELOG = '"+CL+"v8.3.70（加强版）：",1)
old_fb=re.search(r"(\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: ')([^']*)(', notes: ')([^']*)(' \},)",src)
assert old_fb
new_fb="{ version: VERSION, date: '2026-12-15', ref: 'main', feature: '"+FEATURE+"', notes: '加强版："+CL.split('：',1)[1]+"' },\n            { version: '8.3.70', date: '2026-12-15', ref: 'v8.3.70', feature: '"+old_fb.group(2)+"', notes: '"+old_fb.group(4)+"' },"
src=src[:old_fb.start()]+new_fb+src[old_fb.end():]
anchor_feat="    var CHANGELOG_FEATURES = {\n"
assert anchor_feat in src
src=src.replace(anchor_feat,anchor_feat+"        '8.3.71': '"+FEATURE+"',\n",1)

# ---- 页签内联样式: 等宽+零字距+不截断 ----
old_tab="tabBtn: 'flex:1;padding:10px 0;border-radius:999px;border:none;background:transparent;color:#5f7267;font-size:15px;font-weight:600;',"
new_tab="tabBtn: 'flex:1 1 0;min-width:0;padding:9px 0;border-radius:999px;border:none;background:transparent;color:#5f7267;font-size:14px;font-weight:600;letter-spacing:0;white-space:nowrap;overflow:visible;text-align:center;box-sizing:border-box;line-height:1.35;',"
assert old_tab in src; src=src.replace(old_tab,new_tab,1)
old_tab_on="tabActive: 'flex:1;padding:10px 0;border-radius:999px;border:none;background:linear-gradient(135deg,#3fae87,#7cc7a5);color:#fff;font-size:15px;font-weight:700;box-shadow:0 2px 8px rgba(63,174,135,.3);',"
new_tab_on="tabActive: 'flex:1 1 0;min-width:0;padding:9px 0;border-radius:999px;border:none;background:linear-gradient(135deg,#3fae87,#7cc7a5);color:#fff;font-size:14px;font-weight:700;letter-spacing:0;white-space:nowrap;overflow:visible;text-align:center;box-sizing:border-box;line-height:1.35;box-shadow:0 2px 8px rgba(63,174,135,.3);',"
assert old_tab_on in src; src=src.replace(old_tab_on,new_tab_on,1)

# ---- 开关内联尺寸: 62x36 -> 52x30, 圆钮30->24, 开时left32->25 ----
assert src.count('width:62px;height:36px')==4
src=src.replace('width:62px;height:36px','width:52px;height:30px')
assert src.count("left:' + (")>=4
src=src.replace("? '32px' : '3px') + ';width:30px;height:30px;","? '25px' : '3px') + ';width:24px;height:24px;")
assert 'width:62px;height:36px' not in src and "? '32px' : '3px') + ';width:30px" not in src
# 开关列定宽56, 说明列拿回空间
assert src.count('flex:0 0 auto;text-align:center;')==4
src=src.replace('flex:0 0 auto;text-align:center;','flex:0 0 56px;width:56px;text-align:center;')

BLOCK = r'''
    // ================= v8.3.71 开关缩小锁尺寸/页签等宽不截断 =================
    /* 开关62x36占小半行挤窄说明列 -> 52x30圆钮24, 高特异性锁死防宿主CSS撑大;
       页签7个挤一行字距撑宽截断「占卜」 -> 等宽flex:1 1 0+min-width:0+字距0。
       面板满宽守卫(v70)不动。 */
    function ensureV71Style(){
    try{
    var el=hostDoc.getElementById('gacha-v71-style');
    if(el&&el.dataset&&el.dataset.v===VERSION){
      try{var hd=hostDoc.head;if(hd&&hd.lastElementChild!==el)hd.appendChild(el);}catch(e){}
      return el;
    }
    if(!el){el=hostDoc.createElement('style');el.id='gacha-v71-style';}
    if(el.dataset)el.dataset.v=VERSION;
    el.textContent=[
    'html body #gacha-modal .gacha-tabbar{display:flex!important;flex-direction:row!important;width:100%!important;box-sizing:border-box!important;gap:2px!important;padding:4px!important;overflow:visible!important;}',
    'html body #gacha-modal .gacha-tabbar .gacha-tab{flex:1 1 0!important;min-width:0!important;max-width:none!important;width:auto!important;padding:9px 0!important;font-size:14px!important;letter-spacing:0!important;white-space:nowrap!important;overflow:visible!important;text-align:center!important;box-sizing:border-box!important;line-height:1.35!important;}',
    'html body #gacha-modal button[role="switch"]{width:52px!important;min-width:52px!important;max-width:52px!important;height:30px!important;min-height:30px!important;max-height:30px!important;padding:0!important;flex:none!important;box-sizing:border-box!important;}',
    'html body #gacha-modal button[role="switch"]>span{width:24px!important;height:24px!important;top:3px!important;}',
    'html body #gacha-modal button[role="switch"][aria-checked="true"]>span{left:25px!important;}',
    'html body #gacha-modal button[role="switch"][aria-checked="false"]>span{left:3px!important;}',
    'html body #gacha-modal .g66-drawer-body{padding:12px 12px 6px!important;box-sizing:border-box!important;}',
    'html body #gacha-modal .gacha-section{box-sizing:border-box!important;max-width:100%!important;}'
    ].join('');
    (hostDoc.head||hostDoc.documentElement).appendChild(el);
    return el;
    }catch(e){return null;}}
    var origOpenPanel71=openPanel;
    openPanel=function(){
    var r=origOpenPanel71.apply(null,arguments);
    try{ensureV71Style();}catch(e){}
    return r;};
    ensureV71Style();
    hostWindow.__gachaV71Internals={ensureV71Style:ensureV71Style,state:state};

'''
anchor="\n console.log('[角色卡抽卡] v' + VERSION + ' 已加载"
assert anchor in src
src=src.replace(anchor,BLOCK+anchor,1)

write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
mf=json.loads(read('manifest.json'));mf['version']='8.3.71'
write('manifest.json',json.dumps(mf,ensure_ascii=False,indent=2)+'\n')
vj=json.loads(read('versions.json'));vj['beta']='8.3.71';vj['stable']='8.3.41'
for h in vj['history']:
    if h.get('version')=='8.3.70':h['ref']='v8.3.70'
vj['history']=[h for h in vj['history'] if h.get('version')!='8.3.71']
vj['history'].insert(0,{'version':'8.3.71','date':'2026-12-15','ref':'main','feature':FEATURE,'notes':'加强版：'+CL.split('：',1)[1]})
write('versions.json',json.dumps(vj,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
readme=readme.replace('## v8.3.70 更新','## v8.3.71 更新\n\n'+CL.split('：',1)[1]+'\n\n## v8.3.70 更新',1)
write('README.md',readme)
os.makedirs(os.path.join(ROOT,'backups/v8.3.71'),exist_ok=True)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.71',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.70.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.70'" in o:return src
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.71.json',json.dumps(swap(sj),ensure_ascii=False,indent=2))

# ---- mock 更新 ----
mk=read('test-env/mock-test.js')
for a,b in [("当前版本 v8.3.70","当前版本 v8.3.71"),("当前版本 <b>v8.3.70</b>","当前版本 <b>v8.3.71</b>"),
("加强版 v8.3.70","加强版 v8.3.71"),("channelTarget(FI.FALLBACK_VERSIONS) === '8.3.70'","channelTarget(FI.FALLBACK_VERSIONS) === '8.3.71'"),
("vjson.beta === '8.3.70'","vjson.beta === '8.3.71'"),("var VERSION='8.3.70'","var VERSION='8.3.71'"),
("cl53[0].version === '8.3.70' && cl53[1].version === '8.3.69'","cl53[0].version === '8.3.71' && cl53[1].version === '8.3.70'"),
('data-changelog-ver="8.3.70"','data-changelog-ver="8.3.71"'),
("ord53.top[1].version === '8.3.70'","ord53.top[1].version === '8.3.71'"),
("ord53.rest[0].version === '8.3.69' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.70')",
 "ord53.rest[0].version === '8.3.70' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.71')"),
('data-version-row="8.3.70"','data-version-row="8.3.71"'),('data-gacha-arg="8.3.70"','data-gacha-arg="8.3.71"'),
("bk60.version === '8.3.70'","bk60.version === '8.3.71'"),
("cl53[0].feature.includes('点设置变窄')","cl53[0].feature.includes('开关缩小')"),
("host.document.head.lastElementChild.id === 'gacha-v70-style'","host.document.head.lastElementChild.id === 'gacha-v71-style'")]:
    assert a in mk,a
    mk=mk.replace(a,b)
anchor_mk=" // ---- v8.3.63b 分类按钮+占卜锚点 ----"
assert anchor_mk in mk
v71_mk = r''' // ---- v8.3.71 开关缩小锁尺寸/页签等宽不截断/面板满宽保持 ----
const V71 = host.__gachaV71Internals;
assert(!!V71 && typeof V71.ensureV71Style === 'function', 'v71 internals');
const css71 = host.document.getElementById('gacha-v71-style');
assert(!!css71 && css71.textContent.includes('button[role="switch"]') && css71.textContent.includes('width:52px!important') && css71.textContent.includes('height:30px!important'), 'v71开关52x30锁尺寸');
assert(css71.textContent.includes('.gacha-tabbar .gacha-tab') && css71.textContent.includes('flex:1 1 0!important') && css71.textContent.includes('min-width:0!important') && css71.textContent.includes('letter-spacing:0!important'), 'v71页签等宽零字距');
host.__gachaTab('settings'); await sleep(60);
const tabs71 = [...host.document.querySelectorAll('#gacha-modal .gacha-tab')];
assert(tabs71.length === 7 && tabs71.map(t => t.textContent.trim()).join('/') === '抽卡/收藏/卡池/分类/梗池/占卜/设置', 'v71七页签字完整含占卜');
assert(tabs71.every(t => /flex:1 1 0/.test(t.getAttribute('style') || '') && /min-width:0/.test(t.getAttribute('style') || '') && /letter-spacing:0/.test(t.getAttribute('style') || '')), 'v71页签内联等宽零字距');
const sw71 = host.document.getElementById('gacha-quick-review-toggle');
assert(!!sw71 && /width:52px;height:30px/.test(sw71.getAttribute('style') || ''), 'v71设置开关内联52x30');
const knob71 = sw71.querySelector('span');
assert(!!knob71 && /width:24px;height:24px/.test(knob71.getAttribute('style') || ''), 'v71开关圆钮24');
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px', 'v71面板仍像素满宽');
assert(host.document.getElementById('gacha-modal').style.getPropertyValue('width') === '540px', 'v71内层仍像素锁宽');
assert(!host.document.getElementById('gacha-mini60'), 'v71小窗仍删');
host.__gachaTab('draw'); await sleep(60);

'''
mk=mk.replace(anchor_mk, v71_mk+anchor_mk,1)
write('test-env/mock-test.js',mk)
print('v71 done')
