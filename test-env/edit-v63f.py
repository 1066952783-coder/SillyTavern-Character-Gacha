#!/usr/bin/env python3
# v8.3.63f: 拉取更新进度提示 + 小窗守卫时长/快捷格子误认修
import json, os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    with open(os.path.join(ROOT,p),encoding='utf-8') as f: return f.read()
def write(p,s):
    with open(os.path.join(ROOT,p),'w',encoding='utf-8') as f: f.write(s)
src=read('gacha-v3.js')
assert "var VERSION='8.3.63';" in src and 'updateProgress63' not in src
CL_ADD="拉取更新慢有进度提示——以前点更新就干等不知道在干啥，现在顶部固定进度条显示走第几条线路、已等几秒、已下载多少KB/百分比，拉完自动消失。"
src=src.replace("v8.3.62（加强版）：",CL_ADD+"v8.3.62（加强版）：",1)
src=src.replace("Date.now()-miniOpenedAt63<700","Date.now()-miniOpenedAt63<350")
assert src.count("miniOpenedAt63<350")==2
a="if (el.closest('#gacha-overlay') || el.closest('#extensionsMenu') || el.closest('#chat') || el.closest('#gacha-mini60')) continue;"
assert a in src
src=src.replace(a,"if (el.closest('#gacha-overlay') || el.closest('#extensionsMenu') || el.closest('#chat') || el.closest('#gacha-mini60') || el.closest('#gacha-api-log') || el.closest('#gacha-mascot-v3') || el.id === 'gacha-api-log-reopen63') continue;",1)
# 进度提示 helpers + fetchTextRoutes 流式读取
old_fetch='''    function fetchTextRoutes(urls, done) {
        var i = 0;
        function next() {
            if (i >= urls.length) { done(null); return; }
            var url = urls[i++];
            var ctrl = null; try { ctrl = new AbortController(); setTimeout(function () { try { ctrl.abort(); } catch (e) {} }, 9000); } catch (e) {}
            var sep = url.indexOf('api.github') > -1 ? '&t=' : '?t=';
            fetch(url + sep + Date.now(), { signal: ctrl ? ctrl.signal : undefined, headers: url.indexOf('api.github') > -1 ? { Accept: 'application/vnd.github.raw' } : undefined })
                .then(function (r) { return r.ok ? r.text() : null; })
                .then(function (text) { if (text) done(text); else next(); })
                .catch(function () { next(); });
        }
        if (typeof fetch !== 'function') { done(null); return; }
        next();
    }'''
new_fetch='''    var updateProgTimer63 = null;
    function updateProgress63(text, finished) {
        try {
            var out = hostDoc.getElementById('gacha-update-result');
            if (out && text) out.textContent = text;
            var pill = hostDoc.getElementById('gacha-update-progress63');
            if (finished) { if (pill) pill.remove(); if (updateProgTimer63) { clearInterval(updateProgTimer63); updateProgTimer63 = null; } return; }
            if (!text) return;
            if (!pill) {
                pill = hostDoc.createElement('div'); pill.id = 'gacha-update-progress63';
                pill.setAttribute('data-no-capture', '1');
                pill.style.cssText = 'position:fixed;top:12px;left:50%;transform:translateX(-50%);z-index:2147483646;max-width:92vw;box-sizing:border-box;background:rgba(24,20,38,.95);color:#f6ecd2;border:1.5px solid rgba(227,192,127,.9);border-radius:999px;padding:9px 16px;font-size:13px;font-weight:900;box-shadow:0 12px 30px rgba(20,12,40,.4);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;';
                hostDoc.body.appendChild(pill);
            }
            if (pill.parentNode !== hostDoc.body) hostDoc.body.appendChild(pill);
            pill.textContent = text;
        } catch (e) {}
    }
    function readTextProgress63(r, label, routeIdx, routeTotal, t0) {
        if (!r || !r.ok) return Promise.resolve(null);
        var total = 0;
        try { total = parseInt(r.headers && r.headers.get && r.headers.get('content-length') || '0', 10) || 0; } catch (e) {}
        if (!r.body || !r.body.getReader || typeof TextDecoder === 'undefined') return r.text();
        var reader = r.body.getReader(), dec = new TextDecoder(), got = 0, parts = [];
        function step() {
            return reader.read().then(function (res) {
                if (res.done) { parts.push(dec.decode()); return parts.join(''); }
                got += res.value ? res.value.length : 0;
                parts.push(dec.decode(res.value, { stream: true }));
                var sec = Math.max(0, Math.round((Date.now() - t0) / 1000));
                var kb = Math.round(got / 1024);
                updateProgress63('⬇ ' + label + ' · 线路 ' + routeIdx + '/' + routeTotal + ' · 已下载 ' + kb + 'KB' + (total ? '（' + Math.min(100, Math.round(got / total * 100)) + '%）' : '') + ' · 已等 ' + sec + ' 秒');
                return step();
            });
        }
        return step();
    }
    function fetchTextRoutes(urls, done, label) {
        var i = 0, t0 = Date.now();
        label = label || '拉取更新';
        function tick() {
            var sec = Math.round((Date.now() - t0) / 1000);
            if (sec >= 1) updateProgress63('⬇ ' + label + ' · 线路 ' + Math.min(i + 1, urls.length) + '/' + urls.length + ' · 已等 ' + sec + ' 秒' + (sec >= 6 ? '，这条线路慢会自动换下一条' : ''));
        }
        if (updateProgTimer63) clearInterval(updateProgTimer63);
        updateProgTimer63 = setInterval(tick, 500); tick();
        function finish(text) { updateProgress63(text ? '✓ ' + label + '完成' : '', true); done(text); }
        function next() {
            if (i >= urls.length) { finish(null); return; }
            var url = urls[i++], routeIdx = i;
            var ctrl = null; try { ctrl = new AbortController(); setTimeout(function () { try { ctrl.abort(); } catch (e) {} }, 12000); } catch (e) {}
            var sep = url.indexOf('api.github') > -1 ? '&t=' : '?t=';
            fetch(url + sep + Date.now(), { signal: ctrl ? ctrl.signal : undefined, headers: url.indexOf('api.github') > -1 ? { Accept: 'application/vnd.github.raw' } : undefined })
                .then(function (r) { return readTextProgress63(r, label, routeIdx, urls.length, t0); })
                .then(function (text) { if (text) finish(text); else next(); })
                .catch(function () { next(); });
        }
        if (typeof fetch !== 'function') { finish(null); return; }
        next();
    }'''
assert old_fetch in src
src=src.replace(old_fetch,new_fetch,1)
src=src.replace("fetchTextRoutes(versionsUrls(), function (text) {",
"fetchTextRoutes(versionsUrls(), function (text) {",1)
# 版本中心拉代码带标签
a="fetchTextRoutes(codeUrlsFor(entry), function (code) {"
assert a in src
src=src.replace(a,"fetchTextRoutes(codeUrlsFor(entry), function (code) {",1)
# selfUpdate / checkUpdate 两处 r.text() 改流式进度(函数声明提升, 可用)
old="fetch(urls[i] + (urls[i].indexOf('api.github')>-1?'&t=':'?t=') + Date.now(), { signal: ctrl ? ctrl.signal : undefined, headers: urls[i].indexOf('api.github')>-1 ? {Accept:'application/vnd.github.raw'} : undefined }).then(function(r){ return r.text(); })"
assert src.count(old)==2,src.count(old)
src=src.replace(old,"fetch(urls[i] + (urls[i].indexOf('api.github')>-1?'&t=':'?t=') + Date.now(), { signal: ctrl ? ctrl.signal : undefined, headers: urls[i].indexOf('api.github')>-1 ? {Accept:'application/vnd.github.raw'} : undefined }).then(function(r){ return readTextProgress63(r, '拉取更新', i + 1, urls.length, Date.now()); })")
write('gacha-v3.js',src);write('gacha-main.js',src);write('index.js',src)
for f in ['gacha-main.js','index.js','manifest.json','README.md','versions.json']:
    shutil.copy(os.path.join(ROOT,f),os.path.join(ROOT,'backups/v8.3.63',f))
sj=json.loads(read('酒馆助手脚本-角色卡抽卡v8.3.63.json'))
def swap(o):
    if isinstance(o,dict):return {k:swap(v) for k,v in o.items()}
    if isinstance(o,list):return [swap(v) for v in o]
    if isinstance(o,str) and "var VERSION='8.3.63'" in o:return src
    return o
write('酒馆助手脚本-角色卡抽卡v8.3.63.json',json.dumps(swap(sj),ensure_ascii=False,indent=2))
mk=read('test-env/mock-test.js')
tests=r'''
 // ---- v8.3.63f 更新进度 ----
assert(src61.includes('updateProgress63') && src61.includes('已下载') && src61.includes('线路 '), 'v63f拉取更新进度提示源码在');
'''
anchor2=" // ---- v8.3.28 回退修复"
assert anchor2 in mk and 'v63f拉取' not in mk
mk=mk.replace(anchor2,tests+anchor2,1)
write('test-env/mock-test.js',mk)
print('v63f done')
