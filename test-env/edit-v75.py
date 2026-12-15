#!/usr/bin/env python3
# v8.3.75: 刷新版本清单 UI 变窄修
# 根因两层:
#  ① __gachaRefreshVersions 先 versionsData=null 再 openPanel 整面板重建,
#     拉完又 openPanel 重建一次: 设置抽屉/滚动位/整页 DOM 全换, 看着突然变样变窄还跳位。
#  ② 版本行左右 flex: 左边长说明 flex:1, 右边回退按钮 flex:none 占小半行,
#     说明被挤成窄列竖排(截图里稳定版/加强版说明只占左半)。
# 修: ①刷新保留旧清单, 只原地换 #gacha-version-center 一个节点,
#     保留滚动位和「其他版本」展开态, 不整面板重建; fetchVersions 加 force 参数真刷新。
#     版本中心自动拉清单的回调同样只换节点。
#   ②版本行改上下排: 说明整行满宽, 回退按钮在说明下方, 徽章可换行不挤。
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.74';" in src and '__gachaRefreshVersions' in src
FEATURE='刷新版本清单不挤窄/只换版本中心不整页重建/版本行说明满宽按钮在下'
CL=("v8.3.75（加强版）：点「刷新版本清单」界面突然变窄修——查清两层原因：①以前点刷新先把旧清单清空、把整个面板重建一遍，"
"拉完再重建一遍，设置抽屉和滚动位置全被换掉，看着就突然变样变窄还跳位；②版本行是左右排的，左边长说明、右边回退按钮占小半行，"
"说明被按钮挤成窄列一条条竖排。这版：①刷新时旧清单先留着，只原地换版本中心这一块，面板其他地方一动不动，滚动位置和「其他版本」展开状态都保留，"
"刷新中和刷新完都不整页重建；②版本行改上下排，说明整行满宽展开，回退按钮放在说明下面，不再挤窄列，徽章也能正常换行。"
"面板满宽守卫照旧，小窗还是删的，下版补回只放复核/可疑。")
src=src.replace("var VERSION='8.3.74';","var VERSION='8.3.75';",1)
src=src.replace("var CHANGELOG = 'v8.3.74（加强版）：","var CHANGELOG = '"+CL+"v8.3.74（加强版）：",1)
old_fb=re.search(r"(\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: ')([^']*)(', notes: ')([^']*)(' \},)",src)
assert old_fb, 'fallback'
new_fb="{ version: VERSION, date: '2026-12-15', ref: 'main', feature: '"+FEATURE+"', notes: '加强版："+CL.split('：',1)[1]+"' },\n            { version: '8.3.74', date: '2026-12-15', ref: 'v8.3.74', feature: '"+old_fb.group(2)+"', notes: '"+old_fb.group(4)+"' },"
src=src[:old_fb.start()]+new_fb+src[old_fb.end():]
anchor_feat="    var CHANGELOG_FEATURES = {\n"
assert anchor_feat in src
src=src.replace(anchor_feat,anchor_feat+"        '8.3.75': '"+FEATURE+"',\n",1)

def rep(old,new,cnt=1,label=''):
    global src
    assert old in src, label or old[:80]
    src=src.replace(old,new,cnt)

# ---- 1 fetchVersions 加 force: 刷新时保留旧清单, 真拉新清单 ----
rep("""    function fetchVersions(done) {
        if (versionsData) { done(versionsData); return; }
        try {
            var cached = JSON.parse(lsGet('gacha_versions_cache') || 'null');
            if (cached && cached.stable) versionsData = cached;
        } catch (e) {}""",
"""    function fetchVersions(done, force75) { /*v75 force=真刷新, 旧清单先留着不清空防变窄跳位*/
        if (versionsData && !force75) { done(versionsData); return; }
        if (!versionsData) try {
            var cached = JSON.parse(lsGet('gacha_versions_cache') || 'null');
            if (cached && cached.stable) versionsData = cached;
        } catch (e) {}""",
    1,'fetchVersions force')

# ---- 2 刷新只换版本中心节点, 不整面板重建 ----
rep("""    hostWindow.__gachaRefreshVersions = function () {
        versionsData = null; versionsLoading = true; versionsMsg = '正在刷新版本清单…'; openPanel();
        fetchVersions(function () { versionsLoading = false; versionsMsg = '版本清单已刷新'; openPanel(); });
    };""",
"""    hostWindow.__gachaRefreshVersions = function () { /*v75只换版本中心, 不整页重建不变窄不跳位*/
        if (versionsLoading) return;
        versionsLoading = true; versionsMsg = '正在刷新版本清单…';
        if (!refreshVersionCenter75() && hostDoc.getElementById('gacha-overlay')) openPanel();
        fetchVersions(function () {
            versionsLoading = false; versionsMsg = '版本清单已刷新';
            if (!refreshVersionCenter75() && tab === 'settings' && hostDoc.getElementById('gacha-overlay')) openPanel();
        }, true);
    };""",
    1,'refresh local')

# ---- 3 版本中心自动拉清单回调同样只换节点(4处旧定义全换) ----
old_auto="setTimeout(function () { fetchVersions(function (d) { versionsData = d; versionsLoading = false; if (tab === 'settings' && hostDoc.getElementById('gacha-overlay')) openPanel(); }); }, 60);"
assert src.count(old_auto)==4, src.count(old_auto)
src=src.replace(old_auto,
    "setTimeout(function () { fetchVersions(function (d) { versionsData = d; versionsLoading = false; refreshVersionCenter75(); }); }, 60); /*v75只换节点*/")

# ---- 3b fetch同步抛错兜底, 不卡versionsLoading ----
rep("            fetch(url + sep + Date.now(), { signal: ctrl ? ctrl.signal : undefined, headers: url.indexOf('api.github') > -1 ? { Accept: 'application/vnd.github.raw' } : undefined })\n                .then(function (r) { return readTextProgress63(r, label, routeIdx, urls.length, t0); })\n                .then(function (text) { if (text) finish(text); else next(); })\n                .catch(function () { next(); });",
    "            try { /*v75 fetch同步抛错也不能卡住刷新状态*/\n                fetch(url + sep + Date.now(), { signal: ctrl ? ctrl.signal : undefined, headers: url.indexOf('api.github') > -1 ? { Accept: 'application/vnd.github.raw' } : undefined })\n                    .then(function (r) { return readTextProgress63(r, label, routeIdx, urls.length, t0); })\n                    .then(function (text) { if (text) finish(text); else next(); })\n                    .catch(function () { next(); });\n            } catch (e) { next(); }",
    1,'fetch sync throw')

# ---- 4 v75 样式+局部刷新函数(文件尾, openPanel 包装保证样式在) ----
anchor=" console.log('[角色卡抽卡] v' + VERSION + ' 已加载，读到 ' + cardsAtLoad.length + ' 张角色卡');"
assert anchor in src
block = r'''
    // ================= v8.3.75 刷新版本清单不变窄 =================
    /* 版本行上下排: 说明满宽, 回退按钮在下, 不再被按钮挤成窄列。
       刷新只换 #gacha-version-center 节点, 保留滚动位/展开态。 */
    function ensureV75Style(){
    try{
    var el=hostDoc.getElementById('gacha-v75-style');
    if(el&&el.dataset&&el.dataset.v===VERSION)return el;
    if(!el){el=hostDoc.createElement('style');el.id='gacha-v75-style';}
    if(el.dataset)el.dataset.v=VERSION;
    el.textContent=[
    'html body #gacha-modal #gacha-version-center{width:100%!important;max-width:100%!important;box-sizing:border-box!important;overflow:hidden!important;}',
    'html body #gacha-modal #gacha-version-center [data-version-row]{display:block!important;width:100%!important;max-width:100%!important;box-sizing:border-box!important;}',
    'html body #gacha-modal #gacha-version-center [data-version-row]>div{width:100%!important;max-width:100%!important;flex:none!important;min-width:0!important;box-sizing:border-box!important;}',
    'html body #gacha-modal #gacha-version-center [data-version-row]>button{display:inline-block!important;margin-top:8px!important;max-width:100%!important;white-space:normal!important;word-break:break-word!important;}',
    'html body #gacha-modal #gacha-version-center [data-version-row] span{white-space:normal!important;word-break:break-word!important;}'
    ].join('');
    (hostDoc.head||hostDoc.documentElement).appendChild(el);
    return el;
    }catch(e){return null;}}
    function refreshVersionCenter75(){ /*v75只换版本中心节点, 面板/抽屉/滚动位不动*/
    try{
    var vc=hostDoc.getElementById('gacha-version-center');if(!vc||!vc.parentNode)return false;
    var modal=hostDoc.getElementById('gacha-modal');
    var st=modal?modal.scrollTop:0;
    var other=vc.querySelector?vc.querySelector('[data-other-versions]'):null;
    var wasOpen=!!(other&&other.open);
    var tmp=hostDoc.createElement('div');tmp.innerHTML=versionCenterHtml();
    var fresh=tmp.firstElementChild;if(!fresh)return false;
    vc.parentNode.replaceChild(fresh,vc);
    if(wasOpen){var o=fresh.querySelector?fresh.querySelector('[data-other-versions]'):null;if(o)o.open=true;}
    ensureV75Style();
    if(modal&&modal.scrollTop!==st)modal.scrollTop=st;
    var ov=hostDoc.getElementById('gacha-overlay');if(ov)ov.__gachaLastHtml='';
    return true;
    }catch(e){return false;}}
    var origOpenPanel75=openPanel;
    openPanel=function(){
    var r=origOpenPanel75.apply(null,arguments);
    try{ensureV75Style();}catch(e){}
    return r;};
    ensureV75Style();
    hostWindow.__gachaV75Internals={ensureV75Style:ensureV75Style,refreshVersionCenter75:refreshVersionCenter75,state:state};

'''
src=src.replace(anchor,block+anchor,1)
assert 'mufy' not in src.lower() and 'localhost' not in src
write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
man=json.loads(read('manifest.json'));man['version']='8.3.75';write('manifest.json',json.dumps(man,ensure_ascii=False,indent=2)+'\n')
ver=json.loads(read('versions.json'));ver['beta']='8.3.75';assert ver['stable']=='8.3.41'
ver['history']=[h for h in ver['history'] if h['version']!='8.3.75']
for h in ver['history']:
    if h['version']=='8.3.74':h['ref']='v8.3.74'
ver['history'].insert(0,{'version':'8.3.75','date':'2026-12-15','ref':'main','feature':FEATURE,'notes':'加强版：'+CL.split('：',1)[1]})
write('versions.json',json.dumps(ver,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
if '## v8.3.75 更新' not in readme:
    readme=readme.replace('## v8.3.74 更新','## v8.3.75 更新\n\n'+CL+'\n\n## v8.3.74 更新',1)
    write('README.md',readme)
os.makedirs(os.path.join(ROOT,'backups/v8.3.75'),exist_ok=True)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.75',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.74.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.74'" in o:return src
    return o
sj=swap(sj)
if isinstance(sj,dict) and 'name' in sj:sj['name']='角色卡抽卡 v8.3.75'
write('酒馆助手脚本-角色卡抽卡v8.3.75.json',json.dumps(sj,ensure_ascii=False,indent=2))

# ---- mock 断言升版 + v75 专项 ----
mock=read('test-env/mock-test.js')
pairs=[
 ("当前版本 v8.3.74","当前版本 v8.3.75"),
 ("当前版本 <b>v8.3.74</b>","当前版本 <b>v8.3.75</b>"),
 ("加强版 v8.3.74","加强版 v8.3.75"),
 ("channelTarget(FI.FALLBACK_VERSIONS) === '8.3.74'","channelTarget(FI.FALLBACK_VERSIONS) === '8.3.75'"),
 ("vjson.beta === '8.3.74'","vjson.beta === '8.3.75'"),
 ('"var VERSION=\'8.3.74\'"','"var VERSION=\'8.3.75\'"'),
 ("cl53[0].version === '8.3.74' && cl53[1].version === '8.3.73'","cl53[0].version === '8.3.75' && cl53[1].version === '8.3.74'"),
 ("ord53.top[1].version === '8.3.74'","ord53.top[1].version === '8.3.75'"),
 ("ord53.rest[0].version === '8.3.73' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.74')",
  "ord53.rest[0].version === '8.3.74' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.75')"),
 ('data-version-row="8.3.74"','data-version-row="8.3.75"'),
 ('data-gacha-arg="8.3.74"','data-gacha-arg="8.3.75"'),
 ("bk60.version === '8.3.74'","bk60.version === '8.3.75'"),
 ("setItem('gacha_version_lock','8.3.74')","setItem('gacha_version_lock','8.3.75')"),
 ("V72.versionLock() === '8.3.74'","V72.versionLock() === '8.3.75'"),
]
for a,b in pairs:
    assert a in mock, 'mock pair '+a
    mock=mock.replace(a,b,1)
anchor_mock="host.__gachaTab('draw'); await sleep(60);\n\n // ---- v8.3.63b"
assert anchor_mock in mock
v75_test = r"""host.__gachaTab('draw'); await sleep(60);

// ---- v8.3.75 刷新版本清单不变窄 ----
host.__gachaTab('settings'); host.__gachaSettingsDrawer66('version', true); await sleep(60);
const vc75 = host.document.getElementById('gacha-version-center');
assert(!!vc75, 'v75版本中心在');
const row75 = vc75.querySelector('[data-version-row="8.3.41"]');
assert(!!row75 && host.getComputedStyle(row75).display === 'block', 'v75版本行上下排说明满宽不挤窄列: ' + (row75 && host.getComputedStyle(row75).display));
const css75 = host.document.getElementById('gacha-v75-style');
assert(!!css75 && css75.textContent.includes('[data-version-row]{display:block!important;width:100%!important'), 'v75版本行满宽样式在');
assert(src61.includes('refreshVersionCenter75') && !src61.includes("versionsData = null; versionsLoading = true; versionsMsg = '正在刷新版本清单"), 'v75刷新不清空旧清单不整页重建');
const modal75 = host.document.getElementById('gacha-modal');
const head75 = host.document.querySelector('.gacha-head');
const drawer75 = host.document.querySelector('[data-drawer66="version"]');
await sleep(400); /*等自动拉清单结束*/
modal75.scrollTop = 123;
fw.fetch = () => Promise.resolve({ ok: true, text: () => Promise.resolve(JSON.stringify({ stable: '8.3.41', beta: '8.3.75', history: [
  { version: '8.3.75', date: '2026-12-15', ref: 'main', feature: '刷新不变窄', notes: '加强版说明整行满宽展开不再被回退按钮挤成窄列' },
  { version: '8.3.41', date: '2026-12-14', ref: 'v8.3.41', feature: '稳定版', notes: '稳定版·昨晚版说明整行满宽展开不再被回退按钮挤成窄列' }
] })) });
host.__gachaRefreshVersions(); await sleep(120);
const vc75b = host.document.getElementById('gacha-version-center');
assert(!!vc75b && vc75b !== vc75 && vc75b.textContent.includes('版本清单已刷新'), 'v75刷新只换版本中心节点并显示已刷新 same='+(vc75b===vc75)+' txt='+(vc75b?vc75b.textContent.slice(0,120):'null'));
assert(host.document.querySelector('.gacha-head') === head75 && host.document.querySelector('[data-drawer66="version"]') === drawer75, 'v75刷新不整面板重建头部抽屉不动');
assert(host.document.getElementById('gacha-modal') === modal75 && modal75.scrollTop === 123, 'v75刷新保留滚动位不跳: ' + modal75.scrollTop);
const row75b = vc75b.querySelector('[data-version-row="8.3.41"]');
assert(!!row75b && host.getComputedStyle(row75b).display === 'block' && !!row75b.querySelector('button[data-gacha-act="rollback"]'), 'v75刷新后版本行仍满宽回退按钮在');
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px', 'v75面板仍像素满宽');
assert(!host.document.getElementById('gacha-mini60'), 'v75小窗仍删');
host.__gachaTab('draw'); await sleep(40);

 // ---- v8.3.63b"""
mock=mock.replace(anchor_mock, v75_test, 1)
write('test-env/mock-test.js',mock)
print('v75 done')
