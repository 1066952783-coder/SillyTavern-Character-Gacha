#!/usr/bin/env python3
# v8.3.68: 排版改回 v8.3.66 样子(撤选中铺满/数据格两列/抽屉贴满/版本行整行),
# 保留追加四条(复核标签跟主题/抽屉选中色跟主题/人设提取/全主题看清)+灰闪修+抽屉局部展开+面板变窄自救
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.67';" in src and 'ensureV67Style' in src
FEATURE='排版改回v66/复核标签跟主题/抽屉选中色跟主题/人设提取修/全主题看清/滑动灰闪修'
CL=("v8.3.68（加强版）：排版改回 v8.3.66 的样子——上一版选中铺满那套排版撤掉：标签栏恢复原来的内边距和圆角选中块、数据格恢复原来的排法、设置抽屉恢复原来的卡片样子、版本行恢复说明在左按钮在右。保留这几条修复：复核标签的绿边绿底改跟当前美化主题走、抽屉和标签的选中色跟主题不写死粉色、人设提取逻辑修（性格/描述/场景/开场白多来源打分挑真人设，世界书和指令句不再冒充人设，旧缓存摘要是指令垃圾会自动重提）、全主题看不清修（未选中标签、抽屉小字、输入框、分区和列表行全走主题高对比色，深底浅字浅底深字）、滑动灰闪修（滑动不再切背景阴影、点按无灰高亮、点抽屉只局部展开不整页重建不跳位）、面板被悬浮收纳抓走变窄时打开自动搬回顶层恢复满宽。小窗还是删的，下版补回只放复核/可疑。")
src=src.replace("var VERSION='8.3.67';","var VERSION='8.3.68';",1)
src=src.replace("var CHANGELOG = 'v8.3.67（加强版）：","var CHANGELOG = '"+CL+"v8.3.67（加强版）：",1)
old_fb=re.search(r"(\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: ')([^']*)(', notes: ')([^']*)(' \},)",src)
assert old_fb
new_fb="{ version: VERSION, date: '2026-12-15', ref: 'main', feature: '"+FEATURE+"', notes: '加强版："+CL.split('：',1)[1]+"' },\n            { version: '8.3.67', date: '2026-12-15', ref: 'v8.3.67', feature: '"+old_fb.group(2)+"', notes: '"+old_fb.group(4)+"' },"
src=src[:old_fb.start()]+new_fb+src[old_fb.end():]
anchor_feat="    var CHANGELOG_FEATURES = {\n"
assert anchor_feat in src
src=src.replace(anchor_feat,anchor_feat+"        '8.3.68': '"+FEATURE+"',\n",1)

def rep(a,b,n=1):
    global src
    assert a in src, a[:140]
    src=src.replace(a,b,n)

# ---- 1 撤 v67 排版 CSS: 只留点按无灰高亮 + 追加四条的主题/对比层 ----
for line in [
 "    '#gacha-modal{width:100%!important;max-width:540px!important;box-sizing:border-box!important;}',\n",
 "    '#gacha-modal .gacha-chips{display:grid!important;grid-template-columns:1fr 1fr!important;gap:8px!important;}',\n",
 "    '#gacha-modal .gacha-chips>*{margin:0!important;width:100%!important;box-sizing:border-box!important;text-align:center!important;}',\n",
 "    '#gacha-modal .gacha-chips>*:last-child:nth-child(odd){grid-column:1/-1!important;}',\n",
 "    '#gacha-modal .gacha-tabbar{padding:0!important;gap:0!important;overflow:hidden!important;align-items:stretch!important;}',\n",
 "    '#gacha-modal .gacha-tabbar .gacha-tab{flex:1 1 0!important;min-width:0!important;margin:0!important;border:none!important;border-radius:0!important;box-shadow:none!important;align-self:stretch!important;padding:11px 0!important;font-size:14.5px!important;}',\n",
 "    '.g66-drawer{padding:0!important;}',\n",
 "    '.g66-drawer-head{margin:0!important;border:none!important;border-radius:0!important;box-shadow:none!important;width:100%!important;max-width:none!important;}',\n",
 "    '.g66-drawer-open>.g66-drawer-head{border-radius:0!important;}',\n",
 "    '.g66-drawer-body{margin:0!important;border-top:none!important;}',\n",
 "    '.g66-drawer-body .gacha-section{border:none!important;box-shadow:none!important;margin-bottom:10px!important;}',\n",
]:
    rep(line,"")
# 对比层里数据格字色保留(看清), 不影响排版

# ---- 2 版本行改回 v66: 说明左、按钮右 ----
rep("""        return '<div data-version-row="' + esc(h.version) + '" data-version-kind="' + kind + '" style="display:block;border-top:1px dashed #dcebe2;padding:10px 0;' + (kind === 'other' ? 'opacity:.85;' : '') + '">' +
            '<div style="min-width:0;"><b>v' + esc(h.version) + '</b>' + (cur ? ' <span style="color:#2e8b6e;font-weight:800;">当前</span>' : '') + badge +
            '<div style="font-size:13px;font-weight:700;line-height:1.6;margin-top:2px;">' + esc(versionFeature53(h)) + '</div>' +
            '<div style="font-size:12.5px;opacity:.72;line-height:1.6;word-break:break-word;">' + esc(h.date || '') + (h.notes ? ' · ' + esc(h.notes) : '') + '</div></div>' +
            (cur ? '' : '<button data-gacha-act="rollback" data-gacha-arg="' + esc(h.version) + '" style="' + S.btn + 'display:block;width:100%;box-sizing:border-box;margin-top:8px;padding:9px 14px;font-size:13.5px;" onclick="window.__gachaRollback(\\'' + esc(h.version) + '\\')">' + btnText + '</button>') +
            '</div>';""",
"""        return '<div data-version-row="' + esc(h.version) + '" data-version-kind="' + kind + '" style="display:flex;gap:10px;align-items:center;border-top:1px dashed #dcebe2;padding:9px 0;' + (kind === 'other' ? 'opacity:.85;' : '') + '">' +
            '<div style="flex:1;min-width:0;"><b>v' + esc(h.version) + '</b>' + (cur ? ' <span style="color:#2e8b6e;font-weight:800;">当前</span>' : '') + badge +
            '<div style="font-size:13px;font-weight:700;line-height:1.6;margin-top:2px;">' + esc(versionFeature53(h)) + '</div>' +
            '<div style="font-size:12.5px;opacity:.72;line-height:1.6;word-break:break-word;">' + esc(h.date || '') + (h.notes ? ' · ' + esc(h.notes) : '') + '</div></div>' +
            (cur ? '' : '<button data-gacha-act="rollback" data-gacha-arg="' + esc(h.version) + '" style="' + S.btn + 'flex:none;padding:8px 14px;font-size:13.5px;" onclick="window.__gachaRollback(\\'' + esc(h.version) + '\\')">' + btnText + '</button>') +
            '</div>';""")

write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
mf=json.loads(read('manifest.json'));mf['version']='8.3.68'
write('manifest.json',json.dumps(mf,ensure_ascii=False,indent=2)+'\n')
vj=json.loads(read('versions.json'));vj['beta']='8.3.68';vj['stable']='8.3.41'
for h in vj['history']:
    if h.get('version')=='8.3.67':h['ref']='v8.3.67'
vj['history']=[h for h in vj['history'] if h.get('version')!='8.3.68']
vj['history'].insert(0,{'version':'8.3.68','date':'2026-12-15','ref':'main','feature':FEATURE,'notes':'加强版：'+CL.split('：',1)[1]})
write('versions.json',json.dumps(vj,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
readme=readme.replace('## v8.3.67 更新','## v8.3.68 更新\n\n'+CL.split('：',1)[1]+'\n\n## v8.3.67 更新',1)
write('README.md',readme)
os.makedirs(os.path.join(ROOT,'backups/v8.3.68'),exist_ok=True)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.68',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.67.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.67'" in o:return src
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.68.json',json.dumps(swap(sj),ensure_ascii=False,indent=2))

# ---- mock 更新 ----
mk=read('test-env/mock-test.js')
for a,b in [("当前版本 v8.3.67","当前版本 v8.3.68"),("当前版本 <b>v8.3.67</b>","当前版本 <b>v8.3.68</b>"),
("加强版 v8.3.67","加强版 v8.3.68"),("channelTarget(FI.FALLBACK_VERSIONS) === '8.3.67'","channelTarget(FI.FALLBACK_VERSIONS) === '8.3.68'"),
("vjson.beta === '8.3.67'","vjson.beta === '8.3.68'"),("var VERSION='8.3.67'","var VERSION='8.3.68'"),
("cl53[0].version === '8.3.67' && cl53[1].version === '8.3.66'","cl53[0].version === '8.3.68' && cl53[1].version === '8.3.67'"),
('data-changelog-ver="8.3.67"','data-changelog-ver="8.3.68"'),
("ord53.top[1].version === '8.3.67'","ord53.top[1].version === '8.3.68'"),
("ord53.rest[0].version === '8.3.66' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.67')",
 "ord53.rest[0].version === '8.3.67' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.68')"),
('data-version-row="8.3.67"','data-version-row="8.3.68"'),('data-gacha-arg="8.3.67"','data-gacha-arg="8.3.68"'),
("bk60.version === '8.3.67'","bk60.version === '8.3.68'")]:
    assert a in mk,a
    mk=mk.replace(a,b)
# feature 断言
if "cl53[0].feature.includes('选中铺满')" in mk:
    mk=mk.replace("cl53[0].feature.includes('选中铺满')","cl53[0].feature.includes('排版改回v66')")
# v67 排版断言改 v68 退回断言
mk=mk.replace(
"assert(!!css67 && css67.textContent.includes('.gacha-tabbar{padding:0!important;gap:0!important;overflow:hidden!important') && css67.textContent.includes('.gacha-tab{flex:1 1 0!important') && css67.textContent.includes('border-radius:0!important'), 'v67标签选中铺满整格');",
"assert(!!css67 && !css67.textContent.includes('.gacha-tabbar{padding:0!important') && !css67.textContent.includes('.gacha-tab{flex:1 1 0!important'), 'v68标签排版改回v66不铺满');")
mk=mk.replace(
"assert(css67.textContent.includes('.g66-drawer-head{margin:0!important') && css67.textContent.includes('width:100%!important') && css67.textContent.includes('-webkit-tap-highlight-color:transparent'), 'v67抽屉头贴满+点按无灰高亮');",
"assert(!css67.textContent.includes('.g66-drawer-head{margin:0!important') && css67.textContent.includes('-webkit-tap-highlight-color:transparent'), 'v68抽屉排版改回v66+点按无灰高亮');")
mk=mk.replace(
"assert(css67.textContent.includes('.gacha-chips{display:grid!important;grid-template-columns:1fr 1fr!important'), 'v67数据格两列等宽');",
"assert(!css67.textContent.includes('.gacha-chips{display:grid!important'), 'v68数据格排版改回v66');")
mk=mk.replace(
"assert(h67.includes('data-version-row=\"8.3.68\"') && h67.includes('display:block;width:100%'), 'v67版本行按钮整行在下');",
"assert(h67.includes('data-version-row=\"8.3.68\"') && h67.includes('display:flex;gap:10px;align-items:center') && !h67.includes('display:block;width:100%;box-sizing:border-box;margin-top:8px'), 'v68版本行改回v66左右排');")
write('test-env/mock-test.js',mk)
print('v68 done')
