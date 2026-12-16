#!/usr/bin/env python3
# 新v8.3.85: 旧85(高度百分比塌成顶部一条)已删, 在v84代码上重做键盘根治
# 根因: v85 overlay height:100%/modal max-height:calc(100%-24) 百分比被宿主
#       变形祖先/收纳盒算塌; v84巡逻拿键盘缩了的innerHeight当整屏比判不出坏,
#       fixPanelGeometry打字时还把overlay写成vv.height半截.
# 新法: 整屏高度记最大值(vh70记忆, 转屏重置); overlay永远整屏像素不缩;
#       键盘只调modal max-height; 巡逻按记下的整屏查overlay+modal自愈.
import json, shutil
from pathlib import Path

root = Path(__file__).resolve().parent.parent
s = (root / 'backups/v8.3.84/index.js').read_text()

NOTE = ('尝鲜版（新版，旧 v8.3.85 已删除撤回）：键盘根治重做，面板不再塌——'
        '上一版把面板高度改成百分比，结果真机上整个面板塌成顶部一条只剩标题，'
        '那版已经删掉、尝鲜先退回了 v8.3.84。这版在 v8.3.84 代码上换思路：'
        '①面板外层永远整屏像素高度，键盘弹出收起都不缩它，不再有半截能卡住；'
        '②整屏高度记住最大值，键盘把屏幕高度压小也不会被误认成整屏；'
        '③键盘弹出只把内层面板的最高高度调到键盘上方、输入框滚到看得见，收起立刻恢复整屏；'
        '④巡逻按记下的整屏高度查外层和内层，高度不对自己纠回，不用刷新酒馆；'
        '⑤点输入框以外自动收键盘。推荐稳定版还是 v8.3.77 不动。小窗还是删的。')
FEAT = '新85键盘根治/面板永不塌/整屏高度记忆巡逻自愈'

def rep(old, new, cnt=1):
    global s
    assert s.count(old) >= cnt, 'NOT FOUND: ' + old[:120]
    s = s.replace(old, new, cnt)

# ---- 版本号 + 更新日志 ----
rep("var VERSION='8.3.84';", "var VERSION='8.3.85';")
rep("var CHANGELOG = 'v8.3.84（尝鲜版）：",
    "var CHANGELOG = 'v8.3.85（" + NOTE + " v8.3.84（尝鲜版）：")
rep("        '8.3.84': '键盘收起不卡半屏/恢复整屏不看焦点/巡逻查高度',",
    "        '8.3.85': '" + FEAT + "',\n        '8.3.84': '键盘收起不卡半屏/恢复整屏不看焦点/巡逻查高度',")

# ---- FALLBACK 历史: 第一项改新85, 补84项 ----
old_fb = "{ version: VERSION, date: '2026-12-16', ref: 'main', feature: '键盘收起不卡半屏/恢复整屏不看焦点/巡逻查高度', notes: '"
assert old_fb in s
i = s.index(old_fb)
j = s.index("' },", i)
old_entry = s[i:j + 4]
new_entry = ("{ version: VERSION, date: '2026-12-16', ref: 'main', feature: '" + FEAT + "', notes: '" + NOTE + "' },\n"
             "            { version: '8.3.84', date: '2026-12-16', ref: 'main', feature: '键盘收起不卡半屏/恢复整屏不看焦点/巡逻查高度', notes: '尝鲜版：键盘收起恢复整屏不管焦点、巡逻查高度、流畅减负。推荐稳定版还是 v8.3.77 不动。小窗还是删的。' },")
s = s[:i] + new_entry + s[j + 4:]

# ---- vh70 整屏高度记忆 ----
rep("function vh70(){try{var h=hostWindow.innerHeight||0;var vv=hostWindow.visualViewport&&hostWindow.visualViewport.height;if(vv&&vv>h)h=vv;return Math.round(h||700);}catch(e){return 700;}}",
    "function vh70(){try{var w=hostWindow.innerWidth||0;var h=hostWindow.innerHeight||0;var vv=hostWindow.visualViewport&&hostWindow.visualViewport.height;if(vv&&vv>h)h=vv;h=Math.round(h||700);var rec=hostWindow.__gachaFullH85;if(!rec||Math.abs((rec.w||0)-w)>40){rec={w:w,h:h};}else if(h>rec.h){rec.h=h;}hostWindow.__gachaFullH85=rec;return rec.h;}catch(e){return 700;}} /*新85整屏高度记最大值,键盘压小innerHeight不误认,转屏重置*/")

# ---- panelBad70: overlay永远整屏 + modal max-height巡逻 ----
rep("""    var ae84=hostDoc.activeElement,vv84=hostWindow.visualViewport;
    var kb84=ae84&&(ae84.tagName==='INPUT'||ae84.tagName==='TEXTAREA')&&vv84&&vv84.height<(hostWindow.innerHeight||vv84.height)-80;
    if(!kb84&&((ov.style.getPropertyValue('height')||'')!==vh70()+'px'||(ov.style.getPropertyValue('top')||'0px')!=='0px'))return true; /*v84键盘收起卡半屏巡逻纠回*/""",
    """    if((ov.style.getPropertyValue('height')||'')!==vh70()+'px'||(ov.style.getPropertyValue('top')||'0px')!=='0px')return true; /*新85外层永远整屏像素,键盘不缩它,半截巡逻纠回*/""")
rep("""    var modal=ov.querySelector?ov.querySelector('#gacha-modal'):null;
    if(!modal)return true;
    if((modal.style.getPropertyValue('width')||'')!==modalW70()+'px')return true;""",
    """    var modal=ov.querySelector?ov.querySelector('#gacha-modal'):null;
    if(!modal)return true;
    if((modal.style.getPropertyValue('width')||'')!==modalW70()+'px')return true;
    var ae85=hostDoc.activeElement,vv85=hostWindow.visualViewport;
    var kb85=ae85&&(ae85.tagName==='INPUT'||ae85.tagName==='TEXTAREA')&&ae85.closest&&ae85.closest('#gacha-modal')&&vv85&&vv85.height<vh70()-80;
    var wantMh85=kb85?Math.max(200,Math.round(vv85.height)-24)+'px':(vh70()-24)+'px';
    if((modal.style.getPropertyValue('max-height')||'')!==wantMh85)return true; /*新85内层高度巡逻:键盘时贴键盘上,收起整屏*/""")

# ---- fixPanelGeometry70: 外层整屏 + 内层max-height ----
rep("height:((hostDoc.activeElement&&(hostDoc.activeElement.tagName==='INPUT'||hostDoc.activeElement.tagName==='TEXTAREA')&&hostWindow.visualViewport)?Math.round(hostWindow.visualViewport.height):vh70())+'px' /*v83键盘时贴可视区*/",
    "height:vh70()+'px' /*新85外层永远整屏,键盘不缩外层*/")
rep("setP(modal,{position:'relative',left:'auto',right:'auto',width:modalW70()+'px','min-width':modalW70()+'px','max-width':'540px',flex:'0 0 auto',margin:'0 auto',transform:'none', /*v76去大图层*/translate:'none',scale:'none',rotate:'none',zoom:'1','box-sizing':'border-box'});",
    "var ae85f=hostDoc.activeElement,vv85f=hostWindow.visualViewport;var kb85f=ae85f&&(ae85f.tagName==='INPUT'||ae85f.tagName==='TEXTAREA')&&ae85f.closest&&ae85f.closest('#gacha-modal')&&vv85f&&vv85f.height<vh70()-80;\n    setP(modal,{position:'relative',left:'auto',right:'auto',width:modalW70()+'px','min-width':modalW70()+'px','max-width':'540px','max-height':(kb85f?Math.max(200,Math.round(vv85f.height)-24):vh70()-24)+'px',flex:'0 0 auto',margin:'0 auto',transform:'none', /*v76去大图层*/translate:'none',scale:'none',rotate:'none',zoom:'1','box-sizing':'border-box'});")

# ---- resize监听: 打字也复查(巡逻kb感知,不打架) ----
rep("hostWindow.addEventListener('resize',function(){var ae83=hostDoc.activeElement;if(ae83&&(ae83.tagName==='INPUT'||ae83.tagName==='TEXTAREA'))return; /*v83键盘弹出触发resize不改几何防乱跳*/ setTimeout(checkPanel70,60);});",
    "hostWindow.addEventListener('resize',function(){setTimeout(checkPanel70,60);}); /*新85键盘resize也复查,巡逻按整屏记忆纠内层*/")

# ---- kb模块整段换新85 ----
start = s.index("    // ================= v8.3.84 键盘收起不卡半屏 =================")
end = s.index("\n console.log('[角色卡抽卡] v' + VERSION", start)
kb85 = """    // ================= 新v8.3.85 键盘根治面板永不塌 =================
    /* 旧85真机: 高度百分比被宿主变形祖先算塌, 面板只剩顶部一条, 已删撤回.
       v84真机: 键盘收起仍半屏——巡逻拿键盘压小的innerHeight当整屏比判不出坏,
       fixPanelGeometry打字时还把外层写成vv.height半截.
       新85: 整屏高度记最大值(vh70); 外层永远整屏像素键盘不缩它;
       键盘只调内层modal max-height到键盘上方+输入框滚可见;
       收起/失焦/点外面立刻恢复内层整屏; 巡逻按整屏记忆自愈兜底. */
    (function kb85() {
        var kbOpen85 = false, timer85 = null;
        function typing85() { var ae = hostDoc.activeElement; return ae && (ae.tagName === 'INPUT' || ae.tagName === 'TEXTAREA') && ae.closest && ae.closest('#gacha-modal') ? ae : null; }
        function restore85() {
            kbOpen85 = false;
            try {
                var ov = hostDoc.getElementById('gacha-overlay');
                if (ov) {
                    ov.style.setProperty('top', '0px', 'important');
                    ov.style.setProperty('height', vh70() + 'px', 'important');
                    var modal = ov.querySelector('#gacha-modal');
                    if (modal) modal.style.setProperty('max-height', (vh70() - 24) + 'px', 'important');
                }
                if (hostWindow.scrollY) hostWindow.scrollTo(0, 0);
            } catch (e) {}
        }
        function apply85() {
            try {
                var ov = hostDoc.getElementById('gacha-overlay'); if (!ov) { kbOpen85 = false; return; }
                var modal = ov.querySelector('#gacha-modal'); if (!modal) return;
                var vv = hostWindow.visualViewport;
                var shrunk = !!(vv && vv.height < vh70() - 80);
                var ae = typing85();
                if (ae && shrunk) {
                    kbOpen85 = true;
                    ov.style.setProperty('top', '0px', 'important');
                    ov.style.setProperty('height', vh70() + 'px', 'important'); /*外层不缩*/
                    modal.style.setProperty('max-height', Math.max(200, Math.round(vv.height) - 24) + 'px', 'important');
                    if (timer85) clearTimeout(timer85);
                    timer85 = setTimeout(function () { try {
                        var a2 = typing85(); if (!a2) return;
                        var mr = modal.getBoundingClientRect(), ar = a2.getBoundingClientRect();
                        modal.scrollTop += (ar.top - mr.top) - Math.max(24, (mr.height - ar.height) / 2);
                    } catch (e) {} }, 90);
                } else if (kbOpen85) {
                    restore85(); /*键盘收起或已失焦: 内层立刻恢复整屏*/
                }
            } catch (e) {}
        }
        try {
            if (hostWindow.visualViewport) hostWindow.visualViewport.addEventListener('resize', apply85);
            hostWindow.addEventListener('resize', function () { setTimeout(apply85, 60); });
            hostWindow.addEventListener('orientationchange', function () { setTimeout(restore85, 250); });
            hostDoc.addEventListener('focusin', function () { setTimeout(apply85, 60); setTimeout(apply85, 320); }, true);
            hostDoc.addEventListener('focusout', function () { [0, 120, 350, 700].forEach(function (d) { setTimeout(apply85, d); }); }, true);
            hostDoc.addEventListener('pointerdown', function (e) {
                try {
                    var ae = typing85(); if (!ae) return;
                    var t = e.target;
                    if (t && t.closest && t.closest('#gacha-modal') && !(t.tagName === 'INPUT' || t.tagName === 'TEXTAREA') && !t.closest('input,textarea')) ae.blur();
                } catch (err) {}
            }, true);
            var origClose85 = hostWindow.__gachaClose;
            hostWindow.__gachaClose = function () {
                try { var ae = typing85(); if (ae && ae.blur) ae.blur(); } catch (e) {}
                var r = origClose85.apply(null, arguments);
                kbOpen85 = false;
                try { if (hostWindow.scrollY) hostWindow.scrollTo(0, 0); } catch (e) {}
                [150, 450].forEach(function (d) { setTimeout(function () { try { if (hostWindow.scrollY) hostWindow.scrollTo(0, 0); } catch (e) {} }, d); });
                return r;
            };
        } catch (e) {}
        hostWindow.__gachaKb85 = { apply: apply85, restore: restore85, isOpen: function () { return kbOpen85; } };
        hostWindow.__gachaKb84 = hostWindow.__gachaKb85;
        hostWindow.__gachaKb83 = apply85;
    })();
"""
s = s[:start] + kb85 + s[end:]

assert "height:'100%'" not in s and 'calc(100% - 24px)' not in s, '百分比高度残留'
assert '__gachaFullH85' in s and "var VERSION='8.3.85';" in s
assert 'mufy' not in s.lower()

for f in ['gacha-v3.js', 'gacha-main.js', 'index.js']:
    (root / f).write_text(s)

man = json.loads((root / 'backups/v8.3.84/manifest.json').read_text()); man['version'] = '8.3.85'
(root / 'manifest.json').write_text(json.dumps(man, ensure_ascii=False, indent=2) + '\n')

ver = json.loads((root / 'backups/v8.3.84/versions.json').read_text())
ver['beta'] = '8.3.85'
ver['history'].insert(0, {'version': '8.3.85', 'date': '2026-12-16', 'ref': 'main', 'feature': FEAT, 'notes': NOTE})
(root / 'versions.json').write_text(json.dumps(ver, ensure_ascii=False, indent=2) + '\n')

readme = (root / 'backups/v8.3.84/README.md').read_text()
(root / 'README.md').write_text('## v8.3.85 更新（新版，旧版已删）\n\nv8.3.85（' + NOTE + '\n\n' + readme)

old = json.loads((root / '酒馆助手脚本-角色卡抽卡v8.3.84.json').read_text())
old['name'] = '角色卡抽卡 v8.3.85'; old['content'] = s
(root / '酒馆助手脚本-角色卡抽卡v8.3.85.json').write_text(json.dumps(old, ensure_ascii=False, indent=2))

bk = root / 'backups/v8.3.85'; bk.mkdir(parents=True, exist_ok=True)
for f in ['index.js', 'gacha-main.js', 'manifest.json', 'versions.json', 'README.md']:
    shutil.copy(root / f, bk / f)
print('new v8.3.85 built from v84, len', len(s))
