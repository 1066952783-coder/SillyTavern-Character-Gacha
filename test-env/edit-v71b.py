#!/usr/bin/env python3
# v8.3.71b: 点设置逻辑根查
# 根查: __gachaTab只换tab变量就openPanel, openPanel无条件恢复旧modal的scrollTop,
# 所以从分类/收藏深处点「设置」会停在上一页的滚动位置, 抽屉目录在上方看不见,
# 看着像点设置没反应/页面截断。修: 切页签回顶部(滑动冻结排队渲染时也回)。
# 抽屉逻辑本身核对无误: 只渲染打开组/局部展开不整页重建/再点收起/记住上次组。
import json, os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.71';" in src and 'ensureV71Style' in src

old_tab_fn="hostWindow.__gachaTab = function (t) { hostWindow.__gachaListLimit = 24; tab = t; detailCard = null; reviewMode = false; playReviewEdit = false; suspListMode = false; suspReturn = false; openPanel(); };"
new_tab_fn="hostWindow.__gachaTab = function (t) { hostWindow.__gachaListLimit = 24; tab = t; detailCard = null; reviewMode = false; playReviewEdit = false; suspListMode = false; suspReturn = false; hostWindow.__gachaTabTop71 = true; openPanel(); try { var _m71 = hostDoc.getElementById('gacha-modal'); if (_m71 && !hostWindow.__gachaScrolling66) { _m71.scrollTop = 0; hostWindow.__gachaTabTop71 = false; } } catch (e) {} };"
assert old_tab_fn in src; src=src.replace(old_tab_fn,new_tab_fn,1)

old_wrap="""    var origOpenPanel71=openPanel;
    openPanel=function(){
    var r=origOpenPanel71.apply(null,arguments);
    try{ensureV71Style();}catch(e){}
    return r;};"""
new_wrap="""    var origOpenPanel71=openPanel;
    openPanel=function(){
    var r=origOpenPanel71.apply(null,arguments);
    try{ensureV71Style();
    if(hostWindow.__gachaTabTop71&&!hostWindow.__gachaScrolling66){var m71=hostDoc.getElementById('gacha-modal');if(m71)m71.scrollTop=0;hostWindow.__gachaTabTop71=false;}
    }catch(e){}
    return r;};"""
assert old_wrap in src; src=src.replace(old_wrap,new_wrap,1)

# changelog/feature 补一句
src=src.replace('③面板满宽守卫保持上一版原样','③点页签切换回到顶部，不再停在上一页的滚动位置（点设置像没反应/页面截断的根源之一）；④面板满宽守卫保持上一版原样')
src=src.replace('开关缩小锁尺寸/页签等宽不截断/面板满宽保持','开关缩小锁尺寸/页签等宽不截断/点页签回顶部/面板满宽保持')

write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
vj=json.loads(read('versions.json'))
assert vj['beta']=='8.3.71' and vj['stable']=='8.3.41'
h=vj['history'][0];assert h['version']=='8.3.71'
h['feature']='开关缩小锁尺寸/页签等宽不截断/点页签回顶部/面板满宽保持'
h['notes']=h['notes'].replace('③面板满宽守卫保持上一版原样','③点页签切换回到顶部，不再停在上一页的滚动位置（点设置像没反应/页面截断的根源之一）；④面板满宽守卫保持上一版原样')
write('versions.json',json.dumps(vj,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
readme=readme.replace('③面板满宽守卫保持上一版原样','③点页签切换回到顶部，不再停在上一页的滚动位置（点设置像没反应/页面截断的根源之一）；④面板满宽守卫保持上一版原样',1)
write('README.md',readme)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.71',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.71.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.71'" in o:return src
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.71.json',json.dumps(swap(sj),ensure_ascii=False,indent=2))

# ---- mock: 开关断言前先强制打开常用组(记住的组可能不是常用) + 点设置逻辑断言 ----
mk=read('test-env/mock-test.js')
old_mk="host.__gachaTab('settings'); await sleep(60);\nconst tabs71"
new_mk="host.__gachaTab('settings'); await sleep(60);\nhost.__gachaSettingsDrawer66('common', true); await sleep(30);\nconst tabs71"
assert old_mk in mk; mk=mk.replace(old_mk,new_mk,1)
old_mk2="assert(!host.document.getElementById('gacha-mini60'), 'v71小窗仍删');\nhost.__gachaTab('draw'); await sleep(60);"
new_mk2="""assert(!host.document.getElementById('gacha-mini60'), 'v71小窗仍删');
// 点设置逻辑: 深处滚动时点设置页签 -> 回顶部+抽屉目录齐全+只开一组
host.__gachaTab('classify'); await sleep(60);
const modal71 = host.document.getElementById('gacha-modal'); modal71.scrollTop = 300;
const setTab71 = [...host.document.querySelectorAll('#gacha-modal .gacha-tab')].find(t => t.textContent.trim() === '设置');
assert(!!setTab71, 'v71设置页签存在');
setTab71.click(); await sleep(80);
assert(host.document.getElementById('gacha-modal').scrollTop === 0, 'v71点设置回顶部不截断');
const drawers71 = [...host.document.querySelectorAll('[data-drawer66]')];
assert(drawers71.length === 7, 'v71设置抽屉七组齐全');
assert(host.document.querySelectorAll('.g66-drawer-body').length === 1, 'v71抽屉只开一组');
const beautyHead71 = host.document.querySelector('[data-drawer66="beauty"] .g66-drawer-head');
beautyHead71.click(); await sleep(40);
assert(host.document.querySelectorAll('.g66-drawer-body').length === 1 && !!host.document.querySelector('[data-drawer66="beauty"] .g66-drawer-body'), 'v71点抽屉局部展开只开美化');
assert(beautyHead71.getAttribute('aria-expanded') === 'true', 'v71抽屉展开状态');
beautyHead71.click(); await sleep(40);
assert(host.document.querySelectorAll('.g66-drawer-body').length === 0, 'v71再点抽屉收起');
host.__gachaSettingsDrawer66('common', true); await sleep(30);
assert(!!host.document.getElementById('gacha-quick-review-toggle'), 'v71常用组开关回来');
host.__gachaTab('draw'); await sleep(60);"""
assert old_mk2 in mk; mk=mk.replace(old_mk2,new_mk2,1)
write('test-env/mock-test.js',mk)
print('v71b done')
