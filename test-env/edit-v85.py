import pathlib, json, shutil
root = pathlib.Path('/home/hatch/workspace/sillytavern-gacha')
p = root/'gacha-v3.js'; s = p.read_text()
def rep(old, new, cnt=1):
    global s; assert old in s, old[:120]; s = s.replace(old, new, cnt)
def repall(old, new):
    global s; assert old in s, old[:120]; s = s.replace(old, new)

NOTE = '尝鲜版：键盘收起还是半屏，这版换思路根治，不再跟键盘抢高度——上一版是键盘弹出时把面板高度写死成键盘上方那半截的像素、收起时再靠检测把高度改回去，真机上酒馆 WebView 收键盘时高度信号不按预期走，改回去那一步没触发，面板就一直卡在半截像素上。这版彻底不用像素锁高度：面板高度改成百分比贴满整个视口，键盘弹出视口变矮面板跟着变矮、键盘收起视口恢复面板自动跟着恢复，中间没有任何写死的高度能卡住；输入框定位只滚面板内部把输入框滚到看得见的地方，不改面板几何；点面板里输入框以外的地方会自动收键盘；旧版留下的半截像素高度更新后巡逻会认出来清掉。推荐稳定版还是 v8.3.77 不动。小窗还是删的。'
FEAT = '键盘半屏换思路/高度百分比不写死像素/点外面收键盘'

rep("var VERSION='8.3.84';", "var VERSION='8.3.85';")
rep("var CHANGELOG = 'v8.3.84（尝鲜版）：",
    "var CHANGELOG = 'v8.3.85（尝鲜版）：" + NOTE.split('：',1)[1] + " v8.3.84（尝鲜版）：")
rep("{ version: VERSION, date: '2026-12-16', ref: 'main', feature: '键盘收起不卡半屏/恢复整屏不看焦点/巡逻查高度', notes: '尝鲜版：键盘收起面板卡半屏根治",
    "{ version: VERSION, date: '2026-12-16', ref: 'main', feature: '" + FEAT + "', notes: '" + NOTE + "' },\n            { version: '8.3.84', date: '2026-12-16', ref: 'main', feature: '键盘收起不卡半屏/恢复整屏不看焦点/巡逻查高度', notes: '尝鲜版：键盘收起面板卡半屏根治")
rep("'8.3.84': '键盘收起不卡半屏/恢复整屏不看焦点/巡逻查高度',",
    "'8.3.85': '" + FEAT + "',\n        '8.3.84': '键盘收起不卡半屏/恢复整屏不看焦点/巡逻查高度',")

# ---- 几何全改百分比: 不再有任何写死的像素高度能卡半屏 ----
repall("calc(100vh - 24px)", "calc(100% - 24px)")
rep("height:100vh!important;max-height:100vh!important;margin:0!important;transform:none!important;translate:none!important;scale:none!important;rotate:none!important;zoom:1!important;z-index:2147483000",
    "height:100%!important;max-height:100%!important;margin:0!important;transform:none!important;translate:none!important;scale:none!important;rotate:none!important;zoom:1!important;z-index:2147483000")
rep("m.style.setProperty('max-height', 'calc(100% - 24px)', 'important');",
    "m.style.setProperty('max-height', 'calc(100% - 24px)', 'important'); /*v85百分比不写死*/")
rep("'#gacha-modal{max-height:calc(100% - 24px)!important;overscroll-behavior:contain!important}' /*v84不用dvh*/",
    "'#gacha-modal{max-height:calc(100% - 24px)!important;overscroll-behavior:contain!important}' /*v85百分比高度,键盘收起自动恢复*/")
# v69 style + op
rep("width:100vw!important;max-width:100vw!important;height:100vh!important;max-height:100vh!important;",
    "width:100vw!important;max-width:100vw!important;height:100%!important;max-height:100%!important;")
rep("width:'100vw','max-width':'100vw',height:'100vh','max-height':'100vh'",
    "width:'100vw','max-width':'100vw',height:'100%','max-height':'100%'")
# v70 style: overlay height:100% bottom:0, modal max-height %
rep("'html body #gacha-overlay,html>#gacha-overlay{position:fixed!important;left:0!important;top:0!important;right:auto!important;bottom:auto!important;width:100vw!important;max-width:none!important;height:100vh!important;max-height:none!important;",
    "'html body #gacha-overlay,html>#gacha-overlay{position:fixed!important;left:0!important;top:0!important;right:auto!important;bottom:0!important;width:100vw!important;max-width:none!important;height:100%!important;max-height:none!important;")
rep("flex:0 0 auto!important;margin:0 auto!important;transform:translateZ(0)!important;",
    "flex:0 0 auto!important;max-height:calc(100% - 24px)!important;margin:0 auto!important;transform:translateZ(0)!important;")
# panelBad70: 高度必须是100%(旧版像素半截=坏,巡逻清掉), 不再有键盘豁免
rep("""    var ae84=hostDoc.activeElement,vv84=hostWindow.visualViewport;
    var kb84=ae84&&(ae84.tagName==='INPUT'||ae84.tagName==='TEXTAREA')&&vv84&&vv84.height<(hostWindow.innerHeight||vv84.height)-80;
    if(!kb84&&((ov.style.getPropertyValue('height')||'')!==vh70()+'px'||(ov.style.getPropertyValue('top')||'0px')!=='0px'))return true; /*v84键盘收起卡半屏巡逻纠回*/""",
    """    if((ov.style.getPropertyValue('height')||'')!=='100%'||(ov.style.getPropertyValue('top')||'0px')!=='0px'||(ov.style.getPropertyValue('bottom')||'0px')!=='0px')return true; /*v85高度百分比,旧像素半截巡逻清掉*/""")
# modal 内联 max-height 像素残留也算坏
rep("""    if((modal.style.getPropertyValue('width')||'')!==modalW70()+'px')return true;""",
    """    if((modal.style.getPropertyValue('width')||'')!==modalW70()+'px')return true;
    var mh85=modal.style.getPropertyValue('max-height')||'';if(mh85&&mh85.indexOf('calc(100%')!==0)return true; /*v85 modal高度百分比*/""")
# fixPanelGeometry70: height 100%, bottom 0, modal max-height %
rep("""    setP(keep,{position:'fixed',left:'0px',top:'0px',right:'auto',bottom:'auto',width:vw70()+'px','max-width':'none',height:((hostDoc.activeElement&&(hostDoc.activeElement.tagName==='INPUT'||hostDoc.activeElement.tagName==='TEXTAREA')&&hostWindow.visualViewport)?Math.round(hostWindow.visualViewport.height):vh70())+'px' /*v83键盘时贴可视区*/,'max-height':'none',""",
    """    setP(keep,{position:'fixed',left:'0px',top:'0px',right:'auto',bottom:'0px',width:vw70()+'px','max-width':'none',height:'100%' /*v85高度百分比跟随视口,键盘收起自动恢复*/,'max-height':'none',""")
rep("""    setP(modal,{position:'relative',left:'auto',right:'auto',width:modalW70()+'px','min-width':modalW70()+'px','max-width':'540px',flex:'0 0 auto',margin:'0 auto',""",
    """    setP(modal,{position:'relative',left:'auto',right:'auto',width:modalW70()+'px','min-width':modalW70()+'px','max-width':'540px',flex:'0 0 auto','max-height':'calc(100% - 24px)',margin:'0 auto',""")
# resize 不再因打字跳过: 几何是百分比,复查便宜且能清旧像素
rep("""    hostWindow.addEventListener('resize',function(){var ae83=hostDoc.activeElement;if(ae83&&(ae83.tagName==='INPUT'||ae83.tagName==='TEXTAREA'))return; /*v83键盘弹出触发resize不改几何防乱跳*/ setTimeout(checkPanel70,60);});""",
    """    hostWindow.addEventListener('resize',function(){setTimeout(checkPanel70,60);}); /*v85几何百分比,resize复查清旧像素*/""")

# ---- kb84 整块换 kb85: 只滚内部+收键盘,不写几何像素 ----
start = s.index("    // ================= v8.3.84 键盘收起不卡半屏 =================")
end = s.index(" console.log('[角色卡抽卡] v' + VERSION")
kb85 = '''    // ================= v8.3.85 键盘半屏换思路: 高度百分比 =================
    /* v84真机仍半屏: 键盘时把面板高写死成半截像素, 收起靠检测改回,
       WebView收键盘信号不按预期走, 改回没触发就卡死。
       v85换思路: 面板高=100%百分比贴视口(几何守卫/样式全改), 键盘开
       视口矮面板跟着矮, 收起视口恢复面板自动恢复, 无像素可卡。
       本块只做三件不写几何的事: ①输入框滚到看得见(只滚面板内部);
       ②点输入框以外自动收键盘(blur逼视口恢复); ③清旧版像素残留。 */
    (function kb85() {
        var timer85 = null, lastVvH85 = 0, fullH85 = 0;
        function typing85() { var ae = hostDoc.activeElement; return ae && (ae.tagName === 'INPUT' || ae.tagName === 'TEXTAREA') && ae.closest && ae.closest('#gacha-modal') ? ae : null; }
        function clearLegacy85() {
            try {
                var ov = hostDoc.getElementById('gacha-overlay');
                if (ov) {
                    if ((ov.style.getPropertyValue('height') || '') !== '100%') ov.style.setProperty('height', '100%', 'important');
                    if ((ov.style.getPropertyValue('top') || '0px') !== '0px') ov.style.setProperty('top', '0px', 'important');
                    if ((ov.style.getPropertyValue('bottom') || '0px') !== '0px') ov.style.setProperty('bottom', '0px', 'important');
                    var modal = ov.querySelector('#gacha-modal');
                    if (modal && (modal.style.getPropertyValue('max-height') || '').indexOf('calc(100%') !== 0) modal.style.setProperty('max-height', 'calc(100% - 24px)', 'important');
                }
                if (hostWindow.scrollY) hostWindow.scrollTo(0, 0);
            } catch (e) {}
        }
        function scrollInput85() {
            try {
                var ae = typing85(); if (!ae) return;
                var modal = hostDoc.getElementById('gacha-modal'); if (!modal) return;
                var vv = hostWindow.visualViewport;
                var visH = vv ? vv.height : (modal.clientHeight || 0);
                var offY = vv ? (vv.offsetTop || 0) : 0;
                var ar = ae.getBoundingClientRect();
                var topInVis = ar.top - offY, botInVis = ar.bottom - offY;
                if (botInVis > visH - 12) modal.scrollTop += botInVis - (visH - 24);
                else if (topInVis < 12) modal.scrollTop += topInVis - 24;
            } catch (e) {}
        }
        function apply85() {
            try {
                clearLegacy85();
                var vv = hostWindow.visualViewport;
                var h = vv ? vv.height : (hostWindow.innerHeight || 0);
                if (h > fullH85) fullH85 = h;
                var grew = lastVvH85 && h > lastVvH85 + 80; /*键盘收起:可视区长高*/
                lastVvH85 = h;
                if (typing85()) { if (timer85) clearTimeout(timer85); timer85 = setTimeout(scrollInput85, 90); }
                if (grew) {
                    [0, 150, 400].forEach(function (d) { setTimeout(function () { clearLegacy85(); try { checkPanel70(); } catch (e) {} }, d); });
                    /*键盘已收但焦点还在输入框: blur逼WebView把视口恢复整屏*/
                    setTimeout(function () { try { var a2 = typing85(); var v2 = hostWindow.visualViewport; if (a2 && (!v2 || v2.height > fullH85 - 80)) { a2.blur(); clearLegacy85(); } } catch (e) {} }, 350);
                }
            } catch (e) {}
        }
        try {
            if (hostWindow.visualViewport) hostWindow.visualViewport.addEventListener('resize', apply85);
            hostWindow.addEventListener('resize', function () { setTimeout(apply85, 60); });
            hostDoc.addEventListener('focusin', function () { setTimeout(scrollInput85, 120); setTimeout(scrollInput85, 380); }, true);
            hostDoc.addEventListener('focusout', function () { [0, 150, 400].forEach(function (d) { setTimeout(function () { clearLegacy85(); try { checkPanel70(); } catch (e) {} }, d); }); }, true);
            /*点面板里输入框以外的地方: 收键盘,视口恢复整屏(按钮点击照常)*/
            hostDoc.addEventListener('pointerdown', function (e) {
                try {
                    var ae = typing85(); if (!ae) return;
                    var t = e.target; if (!t || !t.closest || !t.closest('#gacha-modal')) return;
                    if (t.closest('input,textarea,select,label')) return;
                    ae.blur(); setTimeout(function () { clearLegacy85(); try { checkPanel70(); } catch (e2) {} }, 120);
                } catch (err) {}
            }, true);
            var origClose85 = hostWindow.__gachaClose;
            hostWindow.__gachaClose = function () {
                try { var ae = typing85(); if (ae && ae.blur) ae.blur(); } catch (e) {}
                var r = origClose85.apply(null, arguments);
                try { if (hostWindow.scrollY) hostWindow.scrollTo(0, 0); } catch (e) {}
                [150, 450].forEach(function (d) { setTimeout(function () { try { if (hostWindow.scrollY) hostWindow.scrollTo(0, 0); } catch (e) {} }, d); });
                return r;
            };
        } catch (e) {}
        hostWindow.__gachaKb85 = { apply: apply85, restore: function () { clearLegacy85(); try { checkPanel70(); } catch (e) {} }, isOpen: function () { return !!typing85(); } };
        hostWindow.__gachaKb84 = hostWindow.__gachaKb85;
        hostWindow.__gachaKb83 = apply85;
    })();

'''
s = s[:start] + kb85 + s[end:]
# 不许再有键盘像素高度写入
assert "Math.round(vv.height) + 'px'" not in s
assert "vh70() + 'px'" not in s
p.write_text(s)
(root/'gacha-main.js').write_text(s); (root/'index.js').write_text(s)
man = json.loads((root/'manifest.json').read_text()); man['version'] = '8.3.85'
(root/'manifest.json').write_text(json.dumps(man, ensure_ascii=False, indent=2) + '\n')
ver = json.loads((root/'versions.json').read_text()); ver['beta'] = '8.3.85'
ver['history'].insert(0, {'version':'8.3.85','date':'2026-12-16','ref':'main','feature':FEAT,'notes':NOTE})
(root/'versions.json').write_text(json.dumps(ver, ensure_ascii=False, indent=2) + '\n')
readme = (root/'README.md').read_text()
(root/'README.md').write_text('## v8.3.85 更新\n\nv8.3.85（' + NOTE + '\n\n' + readme)
old = json.loads((root/'酒馆助手脚本-角色卡抽卡v8.3.84.json').read_text())
old['name'] = '角色卡抽卡 v8.3.85'; old['content'] = s
(root/'酒馆助手脚本-角色卡抽卡v8.3.85.json').write_text(json.dumps(old, ensure_ascii=False, indent=2))
bk = root/'backups/v8.3.85'; bk.mkdir(parents=True, exist_ok=True)
for f in ['index.js','gacha-main.js','manifest.json','versions.json','README.md']:
    shutil.copy(root/f, bk/f)
# mock: 版本号+键盘段断言
mp = root/'test-env/mock-test.js'; m = mp.read_text()
m = m.replace('8.3.84', '8.3.85')
old_sec_start = m.index("// ---- v8.3.85 键盘收起不卡半屏 ----")
old_sec_end = m.index(" // ---- v8.3.63b")
new_sec = """// ---- v8.3.85 键盘半屏换思路: 高度百分比 ----
assert(!!host.__gachaKb85 && typeof host.__gachaKb85.restore === 'function', 'v85键盘接口在');
assert(src46.includes('kb85') && src46.includes("height:'100%'"), 'v85面板高百分比');
assert(!src46.includes("Math.round(vv.height) + 'px'") && !src46.includes("vh70() + 'px'"), 'v85不写死像素高度');
assert(src46.includes('max-height:calc(100% - 24px)') && !src46.includes('max-height:calc(100vh'), 'v85 modal高度百分比');
assert(src46.includes('v85高度百分比,旧像素半截巡逻清掉'), 'v85巡逻清旧像素');
assert(!src46.includes("visualViewport.addEventListener('scroll'"), 'v85不监听vv scroll');
assert(src46.includes('__gachaFullScan84') && src46.includes('__gachaVerifyAt84'), 'v85流畅巡逻全扫降频不量宽');
host.__gachaTab('draw'); await sleep(40);
const ov84 = host.document.getElementById('gacha-overlay');
ov84.style.setProperty('top','300px','important'); ov84.style.setProperty('height','400px','important');
host.__gachaKb85.restore(); await sleep(20);
assert(ov84.style.getPropertyValue('top') === '0px' && ov84.style.getPropertyValue('height') === '100%', 'v85 restore百分比几何');
ov84.style.setProperty('height','400px','important');
assert(host.__gachaV70Internals.panelBad70() === true, 'v85半屏像素巡逻判定坏');
host.__gachaV70Internals.fixPanelGeometry70('test85'); await sleep(20);
assert(ov84.style.getPropertyValue('height') === '100%' && ov84.style.getPropertyValue('bottom') === '0px', 'v85巡逻纠回百分比高');
const md85 = host.document.getElementById('gacha-modal');
md85.style.setProperty('max-height','400px','important');
assert(host.__gachaV70Internals.panelBad70() === true, 'v85 modal像素高判定坏');
host.__gachaV70Internals.fixPanelGeometry70('test85b'); await sleep(20);
assert((md85.style.getPropertyValue('max-height')||'').includes('calc(100%'), 'v85 modal纠回百分比');

"""
m = m[:old_sec_start] + new_sec + m[old_sec_end:]
mp.write_text(m)
print('ok', len(s))
