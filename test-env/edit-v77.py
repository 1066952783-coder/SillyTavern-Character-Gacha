#!/usr/bin/env python3
# v8.3.77: 魔法面板打开闪屏修(抽卡侧)
# 视频逐帧: 面板淡入后约0.12s整块消失一帧再回来 = 面板被重建。
# 抽卡侧三处会往魔法面板里动手, 触发美化面板重建:
#  ① cleanupLegacyCopies 按 id 删重复的 gacha-magic-entry 等入口——
#     魔法面板美化会克隆入口进它的格子, 克隆份被删就重建闪一帧。
#  ② findButtonGrid60 通用格子识别只排除 #extensionsMenu, 美化后的魔法面板
#     是另一个容器, 会被误认成脚本按钮格子, 往里塞/删写玩后感按钮。
#  ③ mountMagicEntry 在面板开着时补挂入口, 同样触发重建。
# 日报侧只在入口缺失时补挂、不删东西, 不是主因, 这版不动日报。
# 修: 可见的克隆入口不删(关了巡逻再清); 魔法面板开着不塞入口;
#     格子识别认出魔法面板就绕开; 快速按钮重复份可见时不删。
import json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.76';" in src
FEATURE='魔法面板打开不闪屏/不删克隆入口不误塞按钮'
CL=("v8.3.77（加强版）：点开魔法面板闪一下屏修——视频逐帧看清是面板淡入后整块消失一帧又回来，"
"就是面板被重建了一次。查清是抽卡这边在往魔法面板里动手：魔法面板美化会把「角色卡抽卡/写玩后感」入口克隆进它的格子，"
"抽卡的旧副本清理按名字删重复入口，把克隆的那份删掉，面板就重建闪一帧；快速回复按钮的格子识别还会把美化后的魔法面板"
"误认成脚本按钮格子，往里塞按钮。这版：①正在显示的克隆入口不删，等面板关了巡逻再清；②魔法面板开着的时候不往里补挂入口，"
"关了再补；③格子识别认出魔法面板就绕开，绝不往里面塞按钮；④快速按钮的重复份正在显示时也不删。"
"酒馆日报那边只在入口缺失时补挂、不删东西，不是这次闪屏的主因，这版不动它。样子功能不变，"
"面板满宽守卫照旧，小窗还是删的，下版补回只放复核/可疑。")
src=src.replace("var VERSION='8.3.76';","var VERSION='8.3.77';",1)
src=src.replace("var CHANGELOG = 'v8.3.76（加强版）：","var CHANGELOG = '"+CL+"v8.3.76（加强版）：",1)
old_fb=re.search(r"(\{ version: VERSION, date: '2026-12-15', ref: 'main', feature: ')([^']*)(', notes: ')([^']*)(' \},)",src)
assert old_fb, 'fallback'
new_fb="{ version: VERSION, date: '2026-12-15', ref: 'main', feature: '"+FEATURE+"', notes: '加强版："+CL.split('：',1)[1]+"' },\n            { version: '8.3.76', date: '2026-12-15', ref: 'v8.3.76', feature: '"+old_fb.group(2)+"', notes: '"+old_fb.group(4)+"' },"
src=src[:old_fb.start()]+new_fb+src[old_fb.end():]
anchor_feat="    var CHANGELOG_FEATURES = {\n"
assert anchor_feat in src
src=src.replace(anchor_feat,anchor_feat+"        '8.3.77': '"+FEATURE+"',\n",1)

def rep(old,new,cnt=1,label=''):
    global src
    assert old in src, label or old[:80]
    src=src.replace(old,new,cnt)

# ---- 1 清理不删可见克隆入口: 有一份正在显示就整组不碰, 关了再清 ----
rep("""            ['gacha-magic-entry', 'gacha-quick-review-btn', 'gacha-magic-review-entry'].forEach(function (id) {
                var seen2 = false;
                hostDoc.querySelectorAll('[id="' + id + '"]').forEach(function (el) { if (seen2) { el.remove(); removed++; } else seen2 = true; });
            });""",
"""            ['gacha-magic-entry', 'gacha-quick-review-btn', 'gacha-magic-review-entry'].forEach(function (id) {
                var els77 = hostDoc.querySelectorAll('[id="' + id + '"]');
                if (els77.length < 2) return;
                /*v77魔法面板美化克隆的入口正在显示时不删, 删了面板重建闪一帧; 关了巡逻再清*/
                var anyVisible77 = false;
                els77.forEach(function (el) { try { var r77 = el.getBoundingClientRect ? el.getBoundingClientRect() : null; if (r77 && r77.width > 0 && r77.height > 0) anyVisible77 = true; } catch (e) {} });
                if (anyVisible77) return;
                var seen2 = false;
                els77.forEach(function (el) { if (seen2) { el.remove(); removed++; } else seen2 = true; });
            });""",1,'cleanup visible guard')

# ---- 2 魔法面板开着不补挂入口 ----
rep("""            var menu = hostDoc.getElementById('extensionsMenu');
            if (!menu) return;""",
"""            var menu = hostDoc.getElementById('extensionsMenu');
            if (!menu) return;
            /*v77面板开着不往里塞入口防重建闪屏, 关了 watchdog 再补*/
            try { var mr77 = menu.getBoundingClientRect ? menu.getBoundingClientRect() : null; if (mr77 && mr77.width > 0 && mr77.height > 0) return; } catch (e) {}""",1,'magic entry defer')

# ---- 3 格子识别绕开魔法面板 ----
rep("""            return best;
        } catch (e) { return null; }
    }
    function makeQuickReviewBtn(sibling) {""",
"""            if (best && best.box && /魔法面板/.test(String(best.box.textContent || ''))) return null; /*v77魔法面板不是脚本按钮格子*/
            return best;
        } catch (e) { return null; }
    }
    function makeQuickReviewBtn(sibling) {""",1,'script grid magic guard')
rep("""                if (cnt >= 6 && (!best || depth < best.depth || (depth === best.depth && cnt > best.cnt))) best = { box: node, sibling: leaves[m], cnt: cnt, depth: depth };
                node = node.parentElement;
            }
        }
        return best;""",
"""                if (cnt >= 6 && (!best || depth < best.depth || (depth === best.depth && cnt > best.cnt))) best = { box: node, sibling: leaves[m], cnt: cnt, depth: depth };
                node = node.parentElement;
            }
        }
        if (best && best.box && /魔法面板/.test(String(best.box.textContent || ''))) return null; /*v77魔法面板不是脚本按钮格子, 不往里塞按钮防重建闪屏*/
        return best;""",1,'button grid magic guard')

# ---- 4 快速按钮重复份可见时不删 ----
rep("""        var existR = hostDoc.querySelectorAll('#gacha-quick-review-btn');
        var inR = null;
        for (var i = 0; i < existR.length; i++) { if (box.contains(existR[i]) && !inR) inR = existR[i]; else existR[i].remove(); }""",
"""        var existR = hostDoc.querySelectorAll('#gacha-quick-review-btn');
        var inR = null;
        for (var i = 0; i < existR.length; i++) { if (box.contains(existR[i]) && !inR) inR = existR[i]; else if (!visible77(existR[i])) existR[i].remove(); } /*v77可见重复份不删防闪屏*/""",1,'quick review dup guard')
rep("""        var existO = hostDoc.querySelectorAll('#gacha-quick-open-btn');
        var inO = null;
        for (var k = 0; k < existO.length; k++) { if (box.contains(existO[k]) && !inO) inO = existO[k]; else existO[k].remove(); }""",
"""        var existO = hostDoc.querySelectorAll('#gacha-quick-open-btn');
        var inO = null;
        for (var k = 0; k < existO.length; k++) { if (box.contains(existO[k]) && !inO) inO = existO[k]; else if (!visible77(existO[k])) existO[k].remove(); } /*v77可见重复份不删防闪屏*/""",1,'quick open dup guard')

# ---- 5 v77 内部接口(测试用) + visible77 辅助 ----
anchor=" console.log('[角色卡抽卡] v' + VERSION + ' 已加载，读到 ' + cardsAtLoad.length + ' 张角色卡');"
assert anchor in src
block = r'''
    // ================= v8.3.77 魔法面板打开不闪屏 =================
    /* 美化魔法面板克隆入口/整块重建是闪屏来源; 抽卡这边不再往开着的面板里动手。 */
    hostWindow.__gachaV77Internals={findButtonGrid60:findButtonGrid60,mountMagicEntry:mountMagicEntry,cleanupLegacyCopies:cleanupLegacyCopies,state:state};

'''
src=src.replace(anchor,block+anchor,1)
# visible77 定义在 findButtonGrid60 前(函数声明提升, 放哪都行, 放它前面最清楚)
rep("    function findButtonGrid60() {",
"""    function visible77(el){try{var r=el&&el.getBoundingClientRect?el.getBoundingClientRect():null;return !!(r&&r.width>0&&r.height>0);}catch(e){return false;}} /*v77*/
    function findButtonGrid60() {""",1,'visible77 helper')

assert 'mufy' not in src.lower() and 'localhost' not in src
write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
man=json.loads(read('manifest.json'));man['version']='8.3.77';write('manifest.json',json.dumps(man,ensure_ascii=False,indent=2)+'\n')
ver=json.loads(read('versions.json'));ver['beta']='8.3.77';assert ver['stable']=='8.3.41'
ver['history']=[h for h in ver['history'] if h['version']!='8.3.77']
for h in ver['history']:
    if h['version']=='8.3.76':h['ref']='v8.3.76'
ver['history'].insert(0,{'version':'8.3.77','date':'2026-12-15','ref':'main','feature':FEATURE,'notes':'加强版：'+CL.split('：',1)[1]})
write('versions.json',json.dumps(ver,ensure_ascii=False,indent=2)+'\n')
readme=read('README.md')
if '## v8.3.77 更新' not in readme:
    readme=readme.replace('## v8.3.76 更新','## v8.3.77 更新\n\n'+CL+'\n\n## v8.3.76 更新',1)
    write('README.md',readme)
os.makedirs(os.path.join(ROOT,'backups/v8.3.77'),exist_ok=True)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.77',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.76.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.76'" in o:return src
    return o
sj=swap(sj)
if isinstance(sj,dict) and 'name' in sj:sj['name']='角色卡抽卡 v8.3.77'
write('酒馆助手脚本-角色卡抽卡v8.3.77.json',json.dumps(sj,ensure_ascii=False,indent=2))

# ---- mock 断言升版 + v77 专项 ----
mock=read('test-env/mock-test.js')
pairs=[
 ("当前版本 v8.3.76","当前版本 v8.3.77"),
 ("当前版本 <b>v8.3.76</b>","当前版本 <b>v8.3.77</b>"),
 ("加强版 v8.3.76","加强版 v8.3.77"),
 ("channelTarget(FI.FALLBACK_VERSIONS) === '8.3.76'","channelTarget(FI.FALLBACK_VERSIONS) === '8.3.77'"),
 ("vjson.beta === '8.3.76'","vjson.beta === '8.3.77'"),
 ('"var VERSION=\'8.3.76\'"','"var VERSION=\'8.3.77\'"'),
 ("cl53[0].version === '8.3.76' && cl53[1].version === '8.3.75'","cl53[0].version === '8.3.77' && cl53[1].version === '8.3.76'"),
 ("ord53.top[1].version === '8.3.76'","ord53.top[1].version === '8.3.77'"),
 ("ord53.rest[0].version === '8.3.75' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.76')",
  "ord53.rest[0].version === '8.3.76' && !ord53.rest.some(h => h.version === '8.3.41' || h.version === '8.3.77')"),
 ('data-version-row="8.3.76"','data-version-row="8.3.77"'),
 ('data-gacha-arg="8.3.76"','data-gacha-arg="8.3.77"'),
 ("bk60.version === '8.3.76'","bk60.version === '8.3.77'"),
 ("setItem('gacha_version_lock','8.3.76')","setItem('gacha_version_lock','8.3.77')"),
 ("V72.versionLock() === '8.3.76'","V72.versionLock() === '8.3.77'"),
 ("cl53[0].feature.includes('切页换卡不闪屏')","cl53[0].feature.includes('魔法面板打开不闪屏')"),
]
for a,b in pairs:
    assert a in mock, 'mock pair '+a
    mock=mock.replace(a,b,1)
anchor_mock="host.__gachaTab('draw'); await sleep(40);\n\n // ---- v8.3.63b"
assert anchor_mock in mock
v77_test = r"""host.__gachaTab('draw'); await sleep(40);

// ---- v8.3.77 魔法面板打开不闪屏 ----
const V77 = host.__gachaV77Internals;
assert(!!V77 && typeof V77.findButtonGrid60 === 'function', 'v77内部接口在');
// 克隆入口正在显示: 清理不删; 隐藏后才清重复
const clone77 = host.document.createElement('div');
clone77.id = 'gacha-magic-entry'; clone77.textContent = '角色卡抽卡';
clone77.getBoundingClientRect = () => ({ width: 80, height: 40, left: 0, top: 0, right: 80, bottom: 40 });
host.document.body.appendChild(clone77);
V77.cleanupLegacyCopies(); await sleep(20);
assert(clone77.isConnected, 'v77可见克隆入口不删不闪屏');
clone77.getBoundingClientRect = () => ({ width: 0, height: 0, left: 0, top: 0, right: 0, bottom: 0 });
V77.cleanupLegacyCopies(); await sleep(20);
assert(host.document.querySelectorAll('[id="gacha-magic-entry"]').length === 1, 'v77隐藏重复入口照常清只留一份');
// 魔法面板容器不被误认成脚本按钮格子
const magic77 = host.document.createElement('div');
magic77.innerHTML = '<div>魔法面板</div>' + ['批量管理与搬家','酒馆日报','角色卡抽卡','写玩后感','角色卡管理','提示词查看器','日志查看器','预设转移'].map(t => '<div>' + t + '</div>').join('');
host.document.body.appendChild(magic77);
const grid77 = V77.findButtonGrid60();
assert(!grid77 || grid77.box !== magic77, 'v77魔法面板不被误认按钮格子不塞按钮');
magic77.remove();
// 面板开着不补挂入口, 关了再补
const menu77 = host.document.getElementById('extensionsMenu');
if (menu77) {
  const origRect77 = menu77.getBoundingClientRect;
  host.document.querySelectorAll('[id="gacha-magic-entry"]').forEach(el => el.remove());
  menu77.getBoundingClientRect = () => ({ width: 300, height: 400, left: 0, top: 0, right: 300, bottom: 400 });
  V77.mountMagicEntry(); await sleep(20);
  assert(!host.document.getElementById('gacha-magic-entry'), 'v77魔法面板开着不塞入口');
  menu77.getBoundingClientRect = () => ({ width: 0, height: 0, left: 0, top: 0, right: 0, bottom: 0 });
  V77.mountMagicEntry(); await sleep(20);
  assert(!!host.document.getElementById('gacha-magic-entry'), 'v77面板关了入口补挂回来');
  if (origRect77) menu77.getBoundingClientRect = origRect77;
}
assert(src61.includes('anyVisible77') && src61.includes('魔法面板不是脚本按钮格子'), 'v77防闪屏源码在');
assert(host.document.getElementById('gacha-overlay').style.getPropertyValue('width') === host.innerWidth + 'px', 'v77面板仍像素满宽');
assert(!host.document.getElementById('gacha-mini60'), 'v77小窗仍删');

 // ---- v8.3.63b"""
mock=mock.replace(anchor_mock, v77_test, 1)
write('test-env/mock-test.js',mock)
print('v77 done')
