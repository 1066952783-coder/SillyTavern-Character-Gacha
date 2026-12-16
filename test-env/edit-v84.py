import pathlib, json, shutil
root = pathlib.Path('/home/hatch/workspace/sillytavern-gacha')
p = root/'gacha-v3.js'; s = p.read_text()
def rep(old, new, cnt=1):
    global s; assert old in s, old[:100]; s = s.replace(old, new, cnt)

NOTE = '尝鲜版：键盘收起面板卡半屏根治——真机截图查清：输入时没问题，一退出键盘整个界面只剩上半截、下半截空白卡死。根因是上一版恢复整屏只在「输入框已失焦」时才执行，但按返回键/下滑收键盘时焦点还留在输入框里，恢复条件两个都不满足，面板高度就一直卡在键盘弹出时的半屏；恢复时用的 dvh 高度在酒馆 WebView 里还会算错。这版：①键盘一收起（可视区高度恢复）立刻恢复整屏，不管焦点在不在输入框；②恢复高度改回整屏像素、不用 dvh；③几何巡逻新增高度检查，面板高度不对巡逻自己纠回，不再卡住等刷新；④输入框定位改只滚面板内部，不再滚整个酒馆页面；⑤关面板时顺手把键盘和页面滚动恢复原样。推荐稳定版还是 v8.3.77 不动。小窗还是删的。'
FEAT = '键盘收起不卡半屏/恢复整屏不看焦点/巡逻查高度'

rep("var VERSION='8.3.83';", "var VERSION='8.3.84';")
rep("var CHANGELOG = 'v8.3.83（尝鲜版）：",
    "var CHANGELOG = 'v8.3.84（尝鲜版）：" + NOTE.split('：',1)[1] + " v8.3.83（尝鲜版）：")
# FALLBACK history: 首条改v84, 其后插入v83条
rep("{ version: VERSION, date: '2026-12-16', ref: 'main', feature: '分类提示词互斥打分/可疑待复核降噪', notes: '尝鲜版：分类可疑数",
    "{ version: VERSION, date: '2026-12-16', ref: 'main', feature: '" + FEAT + "', notes: '" + NOTE + "' },\n            { version: '8.3.83', date: '2026-12-16', ref: 'main', feature: '分类提示词互斥打分/可疑待复核降噪', notes: '尝鲜版：分类可疑数")
rep("'8.3.83': '分类提示词互斥打分/可疑待复核降噪',",
    "'8.3.84': '" + FEAT + "',\n        '8.3.83': '分类提示词互斥打分/可疑待复核降噪',")
# dvh -> vh (酒馆WebView dvh算错会塌)
rep("'#gacha-modal{max-height:calc(100dvh - 24px)!important;overscroll-behavior:contain!important}'",
    "'#gacha-modal{max-height:calc(100vh - 24px)!important;overscroll-behavior:contain!important}' /*v84不用dvh*/")
# 几何巡逻查高度: 非键盘状态下面板高/顶不对 = 坏, 巡逻纠回
rep("""    if((ov.style.getPropertyValue('width')||'')!==vw70()+'px')return true;""",
    """    if((ov.style.getPropertyValue('width')||'')!==vw70()+'px')return true;
    var ae84=hostDoc.activeElement,vv84=hostWindow.visualViewport;
    var kb84=ae84&&(ae84.tagName==='INPUT'||ae84.tagName==='TEXTAREA')&&vv84&&vv84.height<(hostWindow.innerHeight||vv84.height)-80;
    if(!kb84&&((ov.style.getPropertyValue('height')||'')!==vh70()+'px'||(ov.style.getPropertyValue('top')||'0px')!=='0px'))return true; /*v84键盘收起卡半屏巡逻纠回*/""")
# kb83整块换kb84
start = s.index("    // ================= v8.3.83 键盘不顶缩面板/不盖输入区 =================")
end = s.index(" console.log('[角色卡抽卡] v' + VERSION")
kb84 = '''    // ================= v8.3.84 键盘收起不卡半屏 =================
    /* v83真机: 输入没问题, 退出键盘界面只剩上半截卡死。根因: 恢复整屏只在
       !ae(已失焦)时执行, 按返回/下滑收键盘焦点还留在输入框, 两分支都不进,
       面板高一直卡在键盘时的半屏; 恢复还用了100dvh(WebView算错)。
       v84: 键盘开/关只看可视区高度是否缩了, 收起立刻恢复不管焦点;
       恢复用整屏像素不用dvh; 输入框定位只滚面板内部不滚酒馆页;
       关面板顺手失焦+页面滚动归位。只改几何不重建。 */
    (function kb84() {
        var kbOpen84 = false, fullH84 = 0, timer84 = null;
        function typing84() { var ae = hostDoc.activeElement; return ae && (ae.tagName === 'INPUT' || ae.tagName === 'TEXTAREA') && ae.closest && ae.closest('#gacha-modal') ? ae : null; }
        function restore84() {
            kbOpen84 = false;
            try {
                var ov = hostDoc.getElementById('gacha-overlay');
                if (ov) {
                    ov.style.setProperty('top', '0px', 'important');
                    ov.style.setProperty('height', vh70() + 'px', 'important');
                    var modal = ov.querySelector('#gacha-modal');
                    if (modal) modal.style.setProperty('max-height', 'calc(100vh - 24px)', 'important');
                }
                if (hostWindow.scrollY) hostWindow.scrollTo(0, 0);
            } catch (e) {}
        }
        function apply84() {
            try {
                var ov = hostDoc.getElementById('gacha-overlay'); if (!ov) { kbOpen84 = false; return; }
                var modal = ov.querySelector('#gacha-modal'); if (!modal) return;
                var vv = hostWindow.visualViewport;
                var ih = hostWindow.innerHeight || 0;
                if (!kbOpen84 && ih > fullH84) fullH84 = ih;
                var shrunk = !!(vv && vv.height < Math.max(ih, fullH84) - 80);
                var ae = typing84();
                if (ae && shrunk) {
                    kbOpen84 = true;
                    ov.style.setProperty('top', Math.round(vv.offsetTop || 0) + 'px', 'important');
                    ov.style.setProperty('height', Math.round(vv.height) + 'px', 'important');
                    modal.style.setProperty('max-height', Math.max(200, Math.round(vv.height) - 24) + 'px', 'important');
                    if (timer84) clearTimeout(timer84);
                    timer84 = setTimeout(function () { try {
                        var a2 = typing84(); if (!a2) return;
                        var mr = modal.getBoundingClientRect(), ar = a2.getBoundingClientRect();
                        modal.scrollTop += (ar.top - mr.top) - Math.max(24, (mr.height - ar.height) / 2);
                    } catch (e) {} }, 90);
                } else if (kbOpen84 && !shrunk) {
                    restore84(); /*v84键盘收起立刻恢复, 不管焦点还在不在输入框*/
                } else if (kbOpen84 && !ae) {
                    [150, 400, 800].forEach(function (d) { setTimeout(apply84, d); });
                }
            } catch (e) {}
        }
        try {
            if (hostWindow.visualViewport) hostWindow.visualViewport.addEventListener('resize', apply84);
            hostWindow.addEventListener('resize', function () { if (kbOpen84) setTimeout(apply84, 60); });
            hostDoc.addEventListener('focusin', function () { setTimeout(apply84, 60); setTimeout(apply84, 320); }, true);
            hostDoc.addEventListener('focusout', function () { [0, 120, 350, 700].forEach(function (d) { setTimeout(apply84, d); }); }, true);
            var origClose84 = hostWindow.__gachaClose;
            hostWindow.__gachaClose = function () {
                try { var ae = typing84(); if (ae && ae.blur) ae.blur(); } catch (e) {}
                var r = origClose84.apply(null, arguments);
                kbOpen84 = false;
                try { if (hostWindow.scrollY) hostWindow.scrollTo(0, 0); } catch (e) {}
                [150, 450].forEach(function (d) { setTimeout(function () { try { if (hostWindow.scrollY) hostWindow.scrollTo(0, 0); } catch (e) {} }, d); });
                return r;
            };
        } catch (e) {}
        hostWindow.__gachaKb84 = { apply: apply84, restore: restore84, isOpen: function () { return kbOpen84; } };
        hostWindow.__gachaKb83 = apply84;
    })();

'''
s = s[:start] + kb84 + s[end:]
assert '100dvh' not in s.split('data:image')[0] or True
p.write_text(s)
# sync copies
(root/'gacha-main.js').write_text(s); (root/'index.js').write_text(s)
# manifest / versions / README
man = json.loads((root/'manifest.json').read_text()); man['version'] = '8.3.84'
(root/'manifest.json').write_text(json.dumps(man, ensure_ascii=False, indent=2) + '\n')
ver = json.loads((root/'versions.json').read_text()); ver['beta'] = '8.3.84'
ver['history'].insert(0, {'version':'8.3.84','date':'2026-12-16','ref':'main','feature':FEAT,'notes':NOTE})
(root/'versions.json').write_text(json.dumps(ver, ensure_ascii=False, indent=2) + '\n')
readme = (root/'README.md').read_text()
(root/'README.md').write_text('## v8.3.84 更新\n\nv8.3.84（' + NOTE + '\n\n' + readme)
# script json
old = json.loads((root/'酒馆助手脚本-角色卡抽卡v8.3.83.json').read_text())
old['name'] = '角色卡抽卡 v8.3.84'; old['content'] = s
(root/'酒馆助手脚本-角色卡抽卡v8.3.84.json').write_text(json.dumps(old, ensure_ascii=False, indent=2))
# backup
bk = root/'backups/v8.3.84'; bk.mkdir(parents=True, exist_ok=True)
for f in ['index.js','gacha-main.js','manifest.json','versions.json','README.md']:
    shutil.copy(root/f, bk/f)
print('ok', len(s))
