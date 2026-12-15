#!/usr/bin/env python3
# v8.3.66: 滑动流畅(冻结非必要更新/列表24/滑动减负) + 设置抽屉(只渲染打开组,跟主题)
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.65';" in src and 'settingsDrawers66' not in src
FEATURE='滑动流畅/设置抽屉/列表24张/滑动冻结更新'
CL=("v8.3.66（加强版）：滑动卡顿专项+设置抽屉——视频里分类页滑动重影查清是几件事叠加：面板状态一变就整页重建、列表一次塞60张带图行（收藏页甚至一次全塞）、大阴影渐变和无限动画跟滑动抢。这一版：滑动时冻结非必要更新（不整页重建、不弹日志、不跑巡逻，停稳约200毫秒后补上，点按立刻恢复）；卡池/分类/收藏列表首屏只渲染24张，滑到底点显示更多再加24；滑动时临时关大阴影/渐变/动画，停下恢复，面板独立滚动层。设置页太长改抽屉：常用/美化/动效/副API/概率与仪式/版本与备份/数据与危险区七组，默认只显示目录、点开哪组才渲染哪组、一次只开一组、记住上次打开的组，抽屉颜色圆角全跟当前美化主题走不乱套；危险区折叠在最后，里面的操作照旧二次确认。小窗还是删的，下版补回只放复核/可疑。")
src=src.replace("var VERSION='8.3.65';","var VERSION='8.3.66';",1)
src=src.replace("var CHANGELOG = 'v8.3.65（加强版）：","var CHANGELOG = '"+CL+"v8.3.65（加强版）：",1)
old_fb=re.search(r"(\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: ')([^']*)(', notes: ')([^']*)(' \},)",src)
assert old_fb
new_fb="{ version: VERSION, date: '2026-12-15', ref: 'main', feature: '"+FEATURE+"', notes: '加强版："+CL.split('：',1)[1]+"' },\n            { version: '8.3.65', date: '2026-12-15', ref: 'v8.3.65', feature: '"+old_fb.group(2)+"', notes: '"+old_fb.group(4)+"' },"
src=src[:old_fb.start()]+new_fb+src[old_fb.end():]
anchor_feat="    var CHANGELOG_FEATURES = {\n"
assert anchor_feat in src
src=src.replace(anchor_feat,anchor_feat+"        '8.3.66': '"+FEATURE+"',\n",1)

def rep(a,b,n=1):
    global src
    assert a in src, a[:100]
    src=src.replace(a,b,n)

# ---- 1 列表首屏24张(卡池/分类/收藏), 显示更多+24, 切页重置 ----
assert src.count('__gachaListLimit||60')>=4
src=src.replace('__gachaListLimit||60','__gachaListLimit||24')
assert src.count('显示更多（再 60 张）')==2
src=src.replace('显示更多（再 60 张）','显示更多（再 24 张）')
rep("hostWindow.__gachaShowMore = function () { hostWindow.__gachaListLimit = (hostWindow.__gachaListLimit||24) + 60; openPanel(); };",
    "hostWindow.__gachaShowMore = function () { hostWindow.__gachaListLimit = (hostWindow.__gachaListLimit||24) + 24; openPanel(); };")
rep("hostWindow.__gachaTab = function (t) { tab = t;",
    "hostWindow.__gachaTab = function (t) { hostWindow.__gachaListLimit = 24; tab = t;")
rep("owned.map(rowHtml).join('');",
    "owned.slice(0, hostWindow.__gachaListLimit||24).map(rowHtml).join('') + (owned.length > (hostWindow.__gachaListLimit||24) ? '<button style=\"' + S.btnViolet + 'width:100%;margin-top:10px;\" onclick=\"window.__gachaShowMore()\">显示更多（再 24 张）</button>' : '');")

# ---- 2 滑动冻结: openPanel/日志/巡逻在滑动时排队, 停稳补 ----
rep("    function openPanel() {\n        try { ensureV47Style();",
    "    function openPanel() {\n        if (hostWindow.__gachaScrolling66 && hostDoc.getElementById('gacha-overlay')) { hostWindow.__gachaPendingRender66 = true; return; }\n        try { ensureV66Style(); ensureV47Style();")
rep("    function renderApiLogFixed63(){\n    try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;}catch(e){}",
    "    function renderApiLogFixed63(){\n    try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;}catch(e){}\n    if(hostWindow.__gachaScrolling66){hostWindow.__gachaPendingLog66=true;return;}")
rep("    function patrol65(){\n    try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;}catch(e){}\n    try{\n    if(hostDoc.hidden)return;",
    "    function patrol65(){\n    try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;}catch(e){}\n    try{\n    if(hostDoc.hidden||hostWindow.__gachaScrolling66)return;")
rep("    if(!hostDoc.getElementById('gacha-v60-style'))ensureV60Style();\n    }catch(e){}}\n    setInterval(patrol65,6000);",
    "    if(!hostDoc.getElementById('gacha-v60-style'))ensureV60Style();\n    if(!hostDoc.getElementById('gacha-v66-style'))ensureV66Style();\n    }catch(e){}}\n    setInterval(patrol65,6000);")

# ---- 3 设置抽屉: 整块return拆成懒构建组, 只渲染打开组 ----
rep("        if (tab === 'settings') {\n            var countBtns",
    "        if (tab === 'settings') {\n            var _dangerRestore66=function(){return '<button style=\"' + S.btn + '\" onclick=\"window.__gachaRestoreDefault()\">一键恢复默认</button>';};\n            var countBtns")
rep("            return reviewSection + mascotSection + '<div class=\"gacha-section\"",
    "            var _version66=function(){return '<div class=\"gacha-section\"")
rep("                changelogHtml() + '</div>' +\n                suiteHtml() + versionCenterHtml() + settingsBackupHtml56() +",
    "                changelogHtml() + '</div>' + versionCenterHtml() + settingsBackupHtml56() + _update66();};\n            var _beauty66=function(){return suiteHtml() + _beautyMain66() + _preview66();};\n            var _common66=function(){return reviewSection + mascotSection +")
rep("                '> 抽到卡后自动用副 API 提炼人设</label>' +\n                '<div style=\"font-weight:700;margin-top:14px;\">UI 主题风格</div>",
    "                '> 抽到卡后自动用副 API 提炼人设</label>';};\n            var _beautyMain66=function(){return '<div style=\"font-weight:700;margin-top:14px;\">UI 主题风格</div>")
rep("                }).join('') + '</div>' +\n                fxModeHtml() +\n                rateSlidersHtml() +",
    "                }).join('') + '</div>';};\n            var _fx66=function(){return fxModeHtml() + _speed66();};\n            var _rate66=function(){return rateSlidersHtml();};\n            var _preview66=function(){return '' +")
rep(" + (cards.length ? cardFaceHtml({card:cards[0],rarity:'SSR',_i:0,isNew:false},false) : '') + '</div></div>' +\n                '<div style=\"margin:0 0 14px;\" data-fx-speed=\"v54\">",
    " + (cards.length ? cardFaceHtml({card:cards[0],rarity:'SSR',_i:0,isNew:false},false) : '') + '</div></div>';};\n            var _speed66=function(){return '<div style=\"margin:0 0 14px;\" data-fx-speed=\"v54\">")
rep("onclick=\"window.__gachaFxSpeed(1.5,true)\">快（流畅）</button></div></div>' +\n                '<div style=\"display:flex;flex-wrap:wrap;gap:7px;margin:10px 0;\">' +",
    "onclick=\"window.__gachaFxSpeed(1.5,true)\">快（流畅）</button></div></div>';};\n            var _api66=function(){return '<div style=\"display:flex;flex-wrap:wrap;gap:7px;margin:10px 0;\">' +")
rep("                    '<button style=\"' + S.btn + '\" onclick=\"window.__gachaClassifyAll(this)\">批量AI分类全部卡</button>' +\n                    \n                    '<button style=\"' + S.btn + '\" onclick=\"window.__gachaReset()\">重置存档</button>' +",
    "                    '<button style=\"' + S.btn + '\" onclick=\"window.__gachaClassifyAll(this)\">批量AI分类全部卡</button></div>' + _apiNote66();};\n            var _danger66=function(){return '<div style=\"' + S.note + 'margin:0 0 10px;\">这里的操作会清数据，点之前会再确认一次，想清楚再点。</div><div style=\"display:flex;gap:8px;flex-wrap:wrap;\">' +\n                    '<button style=\"' + S.btn + '\" onclick=\"window.__gachaReset()\">重置存档</button>' +")
rep("                    '<button data-clear-records=\"v55\" style=\"' + S.btn + 'color:#c0392b;border-color:#e6b0aa;\" onclick=\"window.__gachaClearRecords()\">🗑 清空抽卡记录</button>' +\n                    '<button data-gacha-act=\"check-update\"",
    "                    '<button data-clear-records=\"v55\" style=\"' + S.btn + 'color:#c0392b;border-color:#e6b0aa;\" onclick=\"window.__gachaClearRecords()\">🗑 清空抽卡记录</button>' + _dangerRestore66() + '</div>';};\n            var _update66=function(){return '<div style=\"display:flex;gap:8px;flex-wrap:wrap;margin-top:6px;\">' +\n                    '<button data-gacha-act=\"check-update\"")
rep("清除旧缓存</button><button style=\"' + S.btn + '\" onclick=\"window.__gachaRestoreDefault()\">一键恢复默认</button><span id=\"gacha-update-result\"",
    "清除旧缓存</button><span id=\"gacha-update-result\"")
rep("                '<div style=\"' + S.note + '\">刷新后回退旧版",
    "                '</div><div style=\"' + S.note + '\">刷新后回退旧版")
rep("                '</div>' +\n                '<div style=\"' + S.note + '\">不填副 API 也能玩",
    "                '</div>';};\n            var _apiNote66=function(){return '<div style=\"' + S.note + '\">不填副 API 也能玩")
rep("                '概率 SSR 3% / SR 17% / R 80%，50 抽必出 SSR，10 抽必出 SR 或以上。版本 ' + VERSION + '</div>';\n        }",
    "                '概率 SSR 3% / SR 17% / R 80%，50 抽必出 SSR，10 抽必出 SR 或以上。版本 ' + VERSION + '</div>';};\n            return settingsDrawers66([['common','常用','玩后感 · 团子 · 每次抽几张',_common66],['beauty','美化','整套美化 · 主题 · 卡面',_beauty66],['fx','动效','翻牌动效 · 速度 · 金光',_fx66],['api','副 API','地址 · 模型 · 批量分类',_api66],['rate','概率与仪式','SSR/SR 概率 · 保底',_rate66],['version','版本与备份','当前版本 v' + VERSION + ' · 更新 · 备份',_version66],['danger','数据与危险区','重置 · 清空 · 恢复默认',_danger66]]);\n        }")

BLOCK=r'''
    // ================= v8.3.66 滑动流畅 + 设置抽屉 =================
    /* 滑动重影: 整页重建+列表60张(收藏全塞)+大阴影渐变动画抢帧。
       修: 滑动冻结非必要更新(openPanel/日志/巡逻排队,停稳220ms补,点按立刻恢复),
       列表首屏24张, 滑动时关阴影/渐变/动画, 面板独立滚动层。
       设置抽屉: 七组只渲染打开组, 颜色圆角跟主题变量(--g-*)走。 */
    function ensureV66Style(){
    try{
    var el=hostDoc.getElementById('gacha-v66-style');
    if(el&&el.dataset&&el.dataset.v===VERSION)return;
    if(!el){el=hostDoc.createElement('style');el.id='gacha-v66-style';}
    if(el.dataset)el.dataset.v=VERSION;
    el.textContent=[
    '#gacha-modal{transform:translateZ(0);}',
    '.g66-drawer{border:1px solid var(--g-chip-border,rgba(140,190,165,.45));border-radius:var(--g-radius,16px);background:var(--g-panel-card,rgba(255,255,255,.88));margin-bottom:10px;overflow:hidden;box-sizing:border-box;width:100%;}',
    '.g66-drawer-head{width:100%;display:flex;align-items:center;justify-content:space-between;gap:10px;padding:14px 16px;border:none;background:transparent;color:var(--g-ink,#243044);font:inherit;text-align:left;cursor:pointer;box-sizing:border-box;min-height:52px;}',
    '.g66-drawer-open>.g66-drawer-head{background:var(--g-chip-on,linear-gradient(135deg,#3fae87,#7cc7a5));color:var(--g-chip-on-color,#fff);}',
    '.g66-drawer-title{font-size:16px;font-weight:900;letter-spacing:.5px;}',
    '.g66-drawer-sub{display:block;font-size:12px;font-weight:600;opacity:.78;margin-top:2px;}',
    '.g66-drawer-arrow{flex:none;font-size:14px;font-weight:900;opacity:.85;}',
    '.g66-drawer-body{padding:14px 14px 6px;box-sizing:border-box;}',
    '.g66-drawer-danger:not(.g66-drawer-open) .g66-drawer-title{color:#d9534f;}',
    '#gacha-overlay.gacha-scrolling66 #gacha-modal{box-shadow:none!important;background-image:none!important;background-color:var(--g-panel-card,#fffdf6)!important;}',
    '#gacha-overlay.gacha-scrolling66 *{animation-play-state:paused!important;box-shadow:none!important;}'
    ].join('');
    (hostDoc.head||hostDoc.documentElement).appendChild(el);
    }catch(e){}}
    function settingsDrawers66(groups){
    var open=state.settingsDrawer66||'common';
    if(open!=='none'&&!groups.some(function(g){return g[0]===open;}))open='common';
    return '<div data-settings-drawers66="1">'+groups.map(function(g){
    var on=g[0]===open;
    return '<div class="g66-drawer'+(on?' g66-drawer-open':'')+(g[0]==='danger'?' g66-drawer-danger':'')+'" data-drawer66="'+g[0]+'">'+
    '<button type="button" class="g66-drawer-head" aria-expanded="'+(on?'true':'false')+'" onclick="window.__gachaSettingsDrawer66(\''+g[0]+'\')"><span><span class="g66-drawer-title">'+g[1]+'</span><span class="g66-drawer-sub">'+g[2]+'</span></span><span class="g66-drawer-arrow">'+(on?'▾':'▸')+'</span></button>'+
    (on?'<div class="g66-drawer-body">'+g[3]()+'</div>':'')+'</div>';
    }).join('')+'</div>';
    }
    hostWindow.__gachaSettingsDrawer66=function(key,force){
    state.settingsDrawer66=(!force&&state.settingsDrawer66===key)?'none':key;
    save();openPanel();
    };
    var scrollTimer66=null;
    function flushRender66(){
    try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;}catch(e){}
    hostWindow.__gachaScrolling66=false;
    var ov=hostDoc.getElementById('gacha-overlay');if(ov)ov.classList.remove('gacha-scrolling66');
    if(hostWindow.__gachaPendingLog66){hostWindow.__gachaPendingLog66=false;try{renderApiLogFixed63();}catch(e){}}
    if(hostWindow.__gachaPendingRender66){hostWindow.__gachaPendingRender66=false;if(hostDoc.getElementById('gacha-overlay'))openPanel();}
    }
    try{
    hostDoc.addEventListener('scroll',function(e){
    try{
    if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;
    var t=e.target;if(!t||t.id!=='gacha-modal')return;
    hostWindow.__gachaScrolling66=true;
    var ov=hostDoc.getElementById('gacha-overlay');if(ov&&!ov.classList.contains('gacha-scrolling66'))ov.classList.add('gacha-scrolling66');
    if(scrollTimer66)clearTimeout(scrollTimer66);
    scrollTimer66=setTimeout(flushRender66,220);
    }catch(err){}
    },true);
    hostDoc.addEventListener('pointerdown',function(e){
    try{
    if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;
    if(!hostWindow.__gachaScrolling66)return;
    var t=e.target;if(!t||!t.closest||!t.closest('#gacha-modal'))return;
    hostWindow.__gachaScrolling66=false;
    var ov=hostDoc.getElementById('gacha-overlay');if(ov)ov.classList.remove('gacha-scrolling66');
    if(scrollTimer66)clearTimeout(scrollTimer66);
    scrollTimer66=setTimeout(flushRender66,300);
    }catch(err){}
    },true);
    }catch(e){}
    ensureV66Style();
    hostWindow.__gachaV66Internals={ensureV66Style:ensureV66Style,settingsDrawers66:settingsDrawers66,flushRender66:flushRender66,state:state};

'''
anchor="\n console.log('[角色卡抽卡] v' + VERSION"
assert anchor in src
src=src.replace(anchor,BLOCK+anchor,1)
write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
mf=json.loads(read('manifest.json'));mf['version']='8.3.66'
write('manifest.json',json.dumps(mf,ensure_ascii=False,indent=2)+'\n')
vj=json.loads(read('versions.json'));vj['beta']='8.3.66';vj['stable']='8.3.41'
for h in vj['history']:
    if h.get('version')=='8.3.65':h['ref']='v8.3.65'
vj['history']=[h for h in vj['history'] if h.get('version')!='8.3.66']
vj['history'].insert(0,{'version':'8.3.66','date':'2026-12-15','ref':'main','feature':FEATURE,'notes':'加强版：'+CL.split('：',1)[1]})
write('versions.json',json.dumps(vj,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
readme=readme.replace('## v8.3.65 更新','## v8.3.66 更新\n\n'+CL.split('：',1)[1]+'\n\n## v8.3.65 更新',1)
write('README.md',readme)
os.makedirs(os.path.join(ROOT,'backups/v8.3.66'),exist_ok=True)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.66',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.65.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.65'" in o:return src
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.66.json',json.dumps(swap(sj),ensure_ascii=False,indent=2))

# ---- mock 更新 ----
mk=read('test-env/mock-test.js')
for a,b in [("当前版本 v8.3.65","当前版本 v8.3.66"),("当前版本 <b>v8.3.65</b>","当前版本 <b>v8.3.66</b>"),
("加强版 v8.3.65","加强版 v8.3.66"),("channelTarget(FI.FALLBACK_VERSIONS) === '8.3.65'","channelTarget(FI.FALLBACK_VERSIONS) === '8.3.66'"),
("vjson.beta === '8.3.65'","vjson.beta === '8.3.66'"),("var VERSION='8.3.65'","var VERSION='8.3.66'"),
("cl53[0].version === '8.3.65' && cl53[1].version === '8.3.64'","cl53[0].version === '8.3.66' && cl53[1].version === '8.3.65'"),
("cl53[0].feature.includes('卡顿根因修')","cl53[0].feature.includes('滑动流畅')"),
('data-changelog-ver="8.3.65"','data-changelog-ver="8.3.66"'),
("ord53.top[1].version === '8.3.65'","ord53.top[1].version === '8.3.66'"),
("ord53.rest[0].version === '8.3.64' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.65')",
 "ord53.rest[0].version === '8.3.65' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.66')"),
('data-version-row="8.3.65"','data-version-row="8.3.66"'),('data-gacha-arg="8.3.65"','data-gacha-arg="8.3.66"'),
("bk60.version === '8.3.65'","bk60.version === '8.3.66'")]:
    assert a in mk,a
    mk=mk.replace(a,b)

def mrep(a,b):
    global mk
    assert a in mk,a[:100]
    mk=mk.replace(a,b,1)
D=lambda k:"host.__gachaSettingsDrawer66('"+k+"',true); "
# 美化组
mrep("host.__gachaTab('settings');\n    await sleep(50);\n    text = host.document.getElementById('gacha-overlay').textContent;\n    assert(text.includes('星月黑金')",
     "host.__gachaTab('settings'); "+D('beauty')+"\n    await sleep(50);\n    text = host.document.getElementById('gacha-overlay').textContent;\n    assert(text.includes('星月黑金')")
mrep("host.__gachaTab('settings'); await sleep(50);\n    const faceHtml",
     "host.__gachaTab('settings'); "+D('beauty')+"await sleep(50);\n    const faceHtml")
mrep("host.__gachaTab('settings'); await sleep(60);\n    tHtml = host.document.getElementById('gacha-overlay').innerHTML;\n    assert(tHtml.includes('✓ 使用中')",
     "host.__gachaTab('settings'); "+D('beauty')+"await sleep(60);\n    tHtml = host.document.getElementById('gacha-overlay').innerHTML;\n    assert(tHtml.includes('✓ 使用中')")
mrep("host.__gachaTab('settings'); await sleep(60);\n    tHtml = host.document.getElementById('gacha-overlay').innerHTML;\n    assert(Object.values(themeNames)",
     "host.__gachaTab('settings'); "+D('beauty')+"await sleep(60);\n    tHtml = host.document.getElementById('gacha-overlay').innerHTML;\n    assert(Object.values(themeNames)")
mrep("host.__gachaTab('settings'); await sleep(50);\n        html = host.document.getElementById('gacha-overlay').innerHTML;\n        assert(html.includes(pairNames[pairMap[th]])",
     "host.__gachaTab('settings'); "+D('beauty')+"await sleep(50);\n        html = host.document.getElementById('gacha-overlay').innerHTML;\n        assert(html.includes(pairNames[pairMap[th]])")
mrep("host.__gachaTab('settings'); await sleep(50);\n    assert(host.__gachaMascotInternals.state.cardStyle === 'classic'",
     "host.__gachaTab('settings'); "+D('beauty')+"await sleep(50);\n    assert(host.__gachaMascotInternals.state.cardStyle === 'classic'")
mrep("host.__gachaTab('settings'); await sleep(50);\n    assert(host.document.getElementById('gacha-overlay').innerHTML.includes('团子自动贴边')",
     "host.__gachaTab('settings'); "+D('beauty')+"await sleep(50);\n    assert(host.document.getElementById('gacha-overlay').innerHTML.includes('团子自动贴边')")
mrep("host.__gachaTab('settings'); await sleep(40);\n    let hSplit",
     "host.__gachaTab('settings'); "+D('beauty')+"await sleep(40);\n    let hSplit")
mrep("host.__gachaTab('settings'); await sleep(30);\n    hSplit = host.document.getElementById('gacha-overlay').innerHTML;",
     "host.__gachaTab('settings'); "+D('beauty')+"await sleep(30);\n    hSplit = host.document.getElementById('gacha-overlay').innerHTML;")
mrep("host.__gachaTab('settings'); await sleep(35);\n    let h45",
     "host.__gachaTab('settings'); "+D('beauty')+"await sleep(35);\n    let h45")
mrep("host.__gachaTab('settings'); await sleep(35);\n    const ov51",
     "host.__gachaTab('settings'); "+D('beauty')+"await sleep(35);\n    const ov51")
mrep("const chk51 = ov51.querySelector('[data-gacha-act=\"check-update\"]');",
     D('version')+"const chk51 = host.document.getElementById('gacha-overlay').querySelector('[data-gacha-act=\"check-update\"]');")
# 版本组
mrep("host.__gachaTab('settings');\n    await sleep(50);\n    const checkBtn",
     "host.__gachaTab('settings'); "+D('version')+"\n    await sleep(50);\n    const checkBtn")
mrep("host.__gachaTab('settings'); await sleep(60);\n    let hVer",
     "host.__gachaTab('settings'); "+D('version')+"await sleep(60);\n    let hVer")
mrep("assert(hVer.includes('gacha-suites')",
     D('beauty')+"hVer = host.document.getElementById('gacha-overlay').innerHTML; assert(hVer.includes('gacha-suites')")
mrep("host.__gachaSuite('fresh'); await sleep(20); host.__gachaTab('settings'); await sleep(30);\n    let h47",
     "host.__gachaSuite('fresh'); await sleep(20); host.__gachaTab('settings'); "+D('version')+"await sleep(30);\n    let h47")
mrep("host.__gachaSuite('fresh'); await sleep(20); host.__gachaTab('settings'); await sleep(30);\n    h49 = host.document.getElementById('gacha-overlay').innerHTML;\n    assert(h49.includes('稳定版·昨晚版 v8.3.41')",
     "host.__gachaSuite('fresh'); await sleep(20); host.__gachaTab('settings'); "+D('version')+"await sleep(30);\n    h49 = host.document.getElementById('gacha-overlay').innerHTML;\n    assert(h49.includes('稳定版·昨晚版 v8.3.41')")
# 危险组
mrep("host.__gachaTab('settings'); await sleep(50);\n    assert(host.document.getElementById('gacha-overlay').innerHTML.includes('一键恢复默认')",
     "host.__gachaTab('settings'); "+D('danger')+"await sleep(50);\n    assert(host.document.getElementById('gacha-overlay').innerHTML.includes('一键恢复默认')")
# 常用组
mrep("host.__gachaTab('settings'); await sleep(30);\n    text = host.document.getElementById('gacha-overlay').textContent;\n    assert(text.includes('快速回复显示「写玩后感」按钮') && text.includes('现在：关')",
     "host.__gachaTab('settings'); "+D('common')+"await sleep(30);\n    text = host.document.getElementById('gacha-overlay').textContent;\n    assert(text.includes('快速回复显示「写玩后感」按钮') && text.includes('现在：关')")
mrep("host.__gachaTab('settings'); await sleep(30);\n    text = host.document.getElementById('gacha-overlay').textContent;\n    assert(text.includes('脚本版按钮由酒馆助手决定')",
     "host.__gachaTab('settings'); "+D('common')+"await sleep(30);\n    text = host.document.getElementById('gacha-overlay').textContent;\n    assert(text.includes('脚本版按钮由酒馆助手决定')")
mrep("host.__gachaTab('settings'); await sleep(25);\n        html30 = host.document.getElementById('gacha-overlay').innerHTML;\n        assert(html30.includes('data-theme-page=\"settings\"')",
     "host.__gachaTab('settings'); "+D('common')+"await sleep(25);\n        html30 = host.document.getElementById('gacha-overlay').innerHTML;\n        assert(html30.includes('data-theme-page=\"settings\"')")
mrep("host.__gachaUiTheme('fresh'); host.__gachaCardStyle('classic'); host.__gachaTab('settings'); await sleep(40);\n    const hSet40",
     "host.__gachaUiTheme('fresh'); host.__gachaCardStyle('classic'); host.__gachaTab('settings'); "+D('common')+"await sleep(40);\n    const hSet40")
mrep("assert(['清新薄荷','毛绒团子','暗夜星空','奶油蜜桃','樱粉','水墨宣纸','海盐蓝','仿AO3风','晋江风','杂志风','报纸风','毛绒玩具风'].every(n => hSet40.includes(n)), '12主题全在');",
     D('beauty')+"const hSet40b = host.document.getElementById('gacha-overlay').innerHTML; assert(['清新薄荷','毛绒团子','暗夜星空','奶油蜜桃','樱粉','水墨宣纸','海盐蓝','仿AO3风','晋江风','杂志风','报纸风','毛绒玩具风'].every(n => hSet40b.includes(n)), '12主题全在');")
mrep("host.__gachaTab('settings'); await sleep(25);\n      assert(host.document.getElementById('gacha-overlay').innerHTML.includes('gacha-settings-mascot')",
     "host.__gachaTab('settings'); "+D('common')+"await sleep(25);\n      assert(host.document.getElementById('gacha-overlay').innerHTML.includes('gacha-settings-mascot')")
mrep("host.__gachaTab('settings'); await sleep(40);\n    let hMascot",
     "host.__gachaTab('settings'); "+D('common')+"await sleep(40);\n    let hMascot")
mrep("host.__gachaTab('settings'); await sleep(60);\nassert(!!host.document.getElementById('gacha-mascot-dbl-toggle')",
     "host.__gachaTab('settings'); "+D('common')+"await sleep(60);\nassert(!!host.document.getElementById('gacha-mascot-dbl-toggle')")

mrep("setHtmlOff.indexOf('gacha-settings-review') < setHtmlOff.indexOf('当前版本') && setHtmlOff.indexOf('gacha-settings-review') < setHtmlOff.indexOf('每次抽几张')",
     "setHtmlOff.indexOf('gacha-settings-review') < setHtmlOff.indexOf('data-drawer66=\\\"version\\\"') && setHtmlOff.indexOf('gacha-settings-review') < setHtmlOff.indexOf('>每次抽几张</div>')")
mrep("await sleep(700);\nassert(!V63.pendingClassify63()","await sleep(1600);\nassert(!V63.pendingClassify63()")
anchor2=" // ---- v8.3.63b 分类按钮+占卜锚点 ----"
assert anchor2 in mk
mk=mk.replace(anchor2,r''' // ---- v8.3.66 滑动流畅+设置抽屉 ----
const V66 = host.__gachaV66Internals;
assert(!!V66 && typeof V66.settingsDrawers66 === 'function' && typeof V66.flushRender66 === 'function', 'v66 internals');
const css66 = host.document.getElementById('gacha-v66-style');
assert(!!css66 && css66.textContent.includes('var(--g-chip-on') && css66.textContent.includes('var(--g-panel-card') && css66.textContent.includes('gacha-scrolling66') && css66.textContent.includes('animation-play-state:paused'), 'v66抽屉跟主题+滑动减负样式');
assert(src61.includes('__gachaListLimit||24') && !src61.includes('__gachaListLimit||60') && src61.includes('owned.slice(0, hostWindow.__gachaListLimit||24)'), 'v66列表首屏24张');
host.__gachaTab('settings'); host.__gachaSettingsDrawer66('common', true); await sleep(40);
let h66 = host.document.getElementById('gacha-overlay').innerHTML;
assert((h66.match(/data-drawer66=/g) || []).length === 7 && h66.includes('data-settings-drawers66'), 'v66设置七组抽屉目录');
assert(h66.includes('gacha-settings-review') && !h66.includes('gacha-suites') && !h66.includes('gacha-version-center'), 'v66只渲染打开组(常用)');
host.__gachaSettingsDrawer66('beauty', true); await sleep(40);
h66 = host.document.getElementById('gacha-overlay').innerHTML;
assert(h66.includes('gacha-suites') && !h66.includes('gacha-settings-review') && h66.includes('aria-expanded="true"'), 'v66切美化组只渲染美化');
host.__gachaSettingsDrawer66('danger', true); await sleep(40);
h66 = host.document.getElementById('gacha-overlay').innerHTML;
assert(h66.includes('一键恢复默认') && h66.includes('重置存档') && !h66.includes('gacha-suites'), 'v66危险区折叠在抽屉里');
host.__gachaSettingsDrawer66('danger'); await sleep(40);
h66 = host.document.getElementById('gacha-overlay').innerHTML;
assert(!h66.includes('一键恢复默认') && (h66.match(/data-drawer66=/g) || []).length === 7, 'v66再点收起只剩目录');
host.__gachaSettingsDrawer66('common', true); await sleep(40);
// 滑动冻结: 滑动中切页不重建, 停稳补渲染
host.__gachaScrolling66 = true;
host.__gachaTab('owned'); await sleep(30);
assert(host.document.getElementById('gacha-overlay').innerHTML.includes('data-settings-drawers66'), 'v66滑动中冻结整页重建');
V66.flushRender66(); await sleep(40);
assert(!host.__gachaScrolling66 && host.document.getElementById('gacha-overlay').textContent.includes('全部收藏'), 'v66停稳补渲染到收藏页');
assert(!host.document.getElementById('gacha-mini60'), 'v66小窗仍删');
'''+"\n"+anchor2,1)
write('test-env/mock-test.js',mk)
print('v66 done')
