import pathlib
p=pathlib.Path('/home/hatch/workspace/sillytavern-gacha/gacha-v3.js')
s=p.read_text()
def rep(old,new,n=1):
    global s
    assert s.count(old)>=1, old[:80]
    s=s.replace(old,new,n)
# 1 evidenceField cap before regex chain
rep("return String(text || '')\n            .replace(/\\{\\{char\\}\\}/gi",
    "return String(text || '').slice(0, 24000) /*v83长人设先限长再正则,防主线程卡*/\n            .replace(/\\{\\{char\\}\\}/gi")
# 2 cardRawText cap each field
rep("""return [card.name || '', (card.tags || []).join(' '), card.personality || '', card.description || '',
            card.scenario || '', card.firstMes || '', card.bookText || ''].join('\\n');""",
"""return [card.name || '', (card.tags || []).join(' '), String(card.personality || '').slice(0, 2000), String(card.description || '').slice(0, 6000),
            String(card.scenario || '').slice(0, 1500), String(card.firstMes || '').slice(0, 1500), String(card.bookText || '').slice(0, 4000)].join('\\n'); /*v83证据扫描限长*/""")
# 3 repair O(n^2)->O(n) basename map built once
rep("""    var changed = false;
    (cards || []).forEach(function (c) {
    var sum = state.summaries[c.id];
    if (!sum) {
    var alt = null;
    if (state.summaries[c.name]) alt = c.name;
    else if (c.avatar) {
    var keys = Object.keys(state.summaries);
    for (var i = 0; i < keys.length; i++) {
    var k = keys[i];
    if (k && (k === c.avatar || k.split('/').pop() === c.avatar.split('/').pop())) { alt = k; break; }
    }
    }""",
"""    var changed = false;
    var baseMap83 = null; /*v83分类卡顿根因:旧版每张缺摘要卡都全表扫键名 O(n^2),1325张桌面1.5秒安卓更久;改一次建表*/
    (cards || []).forEach(function (c) {
    var sum = state.summaries[c.id];
    if (!sum) {
    var alt = null;
    if (state.summaries[c.name]) alt = c.name;
    else if (c.avatar) {
    if (!baseMap83) { baseMap83 = {}; Object.keys(state.summaries).forEach(function (k) { if (k) { baseMap83[k] = k; var b = k.split('/').pop(); if (!(b in baseMap83)) baseMap83[b] = k; } }); }
    alt = baseMap83[c.avatar] || baseMap83[c.avatar.split('/').pop()] || null;
    }""")
# 4 saveClassify 4s -> 15s (finish/stop/pagehide flush)
rep("if (now - saveClassifyAt59 > 4000) { saveClassifyAt59 = now; save(); return; }",
    "if (now - saveClassifyAt59 > 15000) { saveClassifyAt59 = now; save(); return; } /*v83全量存档同步写盘降频,结束/停止/切后台都会补存*/")
rep("saveClassifyTimer59 = setTimeout(function () { saveClassifyTimer59 = null; saveClassifyAt59 = Date.now(); save(); }, 4200);",
    "saveClassifyTimer59 = setTimeout(function () { saveClassifyTimer59 = null; saveClassifyAt59 = Date.now(); save(); }, 15200);")
# 5 prep sequential within chunk: cap concurrent full-card fetches (2 workers x chunk = up to 10)
rep("""                var left = needPrep.length;
                needPrep.forEach(function (c) {
                    enrichCard(c, function () {
                        fetchWorldbook(c, function (bookText) {
                            if (bookText) c.bookText = bookText;
                            if (--left <= 0) classifyChunk(chunk, level, true);
                        });
                    });
                });""",
"""                var prepIdx83 = 0; /*v83补人设逐张拉,防2路x5张同时拉整卡JSON解析挤爆主线程*/
                (function prepNext83() {
                    if (prepIdx83 >= needPrep.length) { classifyChunk(chunk, level, true); return; }
                    var c = needPrep[prepIdx83++];
                    enrichCard(c, function () {
                        fetchWorldbook(c, function (bookText) {
                            if (bookText) c.bookText = bookText;
                            prepNext83();
                        });
                    });
                })();""")
# 6 api log timer 500->1000ms (only occurrence with classifying check, last override)
old="""    if(apiLog54.some(function(x){return x.status==='sending';})||hostWindow.__gachaClassifying)renderApiLog54();
    else{clearInterval(apiLogTimer54);apiLogTimer54=null;logSuppress62=false;}
    },500);"""
assert old in s
s=s.replace(old, old.replace('},500);','},1000); /*v83日志秒数1秒刷新足够*/'))
p.write_text(s)
print('ok')
