#!/usr/bin/env python3
# v8.3.86 导入数据卡bug无进度: 分步异步+进度条+成功/失败明示+读回校验+失败回滚
import json, shutil
from pathlib import Path
root = Path(__file__).resolve().parent.parent
s = (root / 'gacha-v3.js').read_text()
assert "var VERSION='8.3.85';" in s
NOTE = ('尝鲜版：导入数据卡住又不知道成功没有，这版根治——以前点导入后整包备份在后台一口气解析、写入、保存、重开面板，'
        '1325张分类的大备份会把界面冻住好几秒，成功提示还可能被面板盖住，看着就像卡bug了。这版：'
        '①导入全程有进度条，就在备份区按钮下面：读取文件→解析备份→校验→等你确认→分批写入→保存到本地→读回校验→刷新界面，每步百分比和说明都看得见；'
        '②写入分批让界面喘气，不再整页冻死，导入中按钮锁住防连点；'
        '③成功后进度区变绿写清导入了多少收藏/分类/玩后感和备份版本，一直留着能关，不靠一闪而过的提示；'
        '④失败变红写清哪一步、什么原因，原数据不动或自动回滚，可以直接重试；'
        '⑤选文件有读取进度，粘贴导入也一样；确认改成进度区里的按钮，不再弹窗可能被盖住。'
        '推荐稳定版还是 v8.3.77 不动。小窗还是删的。')
FEAT = '导入数据进度条/分步不卡/成功失败明示/读回校验回滚'
def rep(old,new,cnt=1):
    global s
    assert s.count(old)>=cnt, 'NOT FOUND '+old[:100]
    s=s.replace(old,new,cnt)
rep("var VERSION='8.3.85';","var VERSION='8.3.86';")
rep("var CHANGELOG = 'v8.3.85（","var CHANGELOG = 'v8.3.86（"+NOTE.replace("（","「").replace("）","」")+" v8.3.85（")
rep("        '8.3.85': '新85键盘根治/面板永不塌/整屏高度记忆巡逻自愈',",
    "        '8.3.86': '"+FEAT+"',\n        '8.3.85': '新85键盘根治/面板永不塌/整屏高度记忆巡逻自愈',")
# FALLBACK first entry -> 86, insert 85
old_fb="{ version: VERSION, date: '2026-12-16', ref: 'main', feature: '新85键盘根治/面板永不塌/整屏高度记忆巡逻自愈', notes: '"
assert old_fb in s
i=s.index(old_fb); j=s.index("' },",i); old_entry=s[i:j+4]
new_entry=("{ version: VERSION, date: '2026-12-16', ref: 'main', feature: '"+FEAT+"', notes: '"+NOTE+"' },\n"
 "            { version: '8.3.85', date: '2026-12-16', ref: 'main', feature: '新85键盘根治/面板永不塌/整屏高度记忆巡逻自愈', notes: '尝鲜版（新版，旧版已删）：键盘根治，面板外层永远整屏、整屏高度记忆、巡逻自愈。推荐稳定版 v8.3.77 不动。小窗还是删的。' },")
s=s[:i]+new_entry+s[j+4:]

# ---- backup html (v57版, 唯一带v57-full标记): 加进度区 + 按钮id + accept放宽 ----
rep("""'<button style="' + S.btn + 'padding:9px 16px;font-size:13.5px;" onclick="window.__gachaSettingsImportPaste()">导入粘贴的备份</button></div>';""",
    """'<button id="gacha-import-paste-btn" style="' + S.btn + 'padding:9px 16px;font-size:13.5px;" onclick="window.__gachaSettingsImportPaste()">导入粘贴的备份</button>' +
'<div id="gacha-import-progress" data-import-progress="v86" style="display:none;margin-top:12px;"></div></div>';""")
rep("""accept=".json,application/json" style="display:none;" onchange="window.__gachaSettingsImportFile(this)">""",
    """accept=".json,application/json,text/plain,*/*" style="display:none;" onchange="window.__gachaSettingsImportFile(this)">""",cnt=2)

# ---- v86 import module before final console.log ----
module = r'''
    // ================= v8.3.86 导入进度/不卡/成败明示 =================
    /* 根因: 大备份同步 JSON.parse+整包写入+stringify存档+openPanel重开, 界面冻住;
       成功只靠 toastr, 面板盖住就看不见; FileReader无进度/无onerror, 失败静默. */
    (function () {
        var busy86 = false, pending86 = null;
        function yield86() { return new Promise(function (r) { setTimeout(r, 30); }); }
        function box86() {
            var el = hostDoc.getElementById('gacha-import-progress');
            if (!el) { /* 面板重渲染后进度区没了就重建挂回备份区 */
                var host = hostDoc.getElementById('gacha-settings-backup');
                if (host) { el = hostDoc.createElement('div'); el.id = 'gacha-import-progress'; el.setAttribute('data-import-progress', 'v86'); host.appendChild(el); }
            }
            return el;
        }
        function show86(pct, title, desc, kind) {
            var el = box86(); if (!el) return;
            var colors = { run: ['#fff8ec', '#e8c98a', '#8a5a1e', '#d9a441'], ok: ['#eaf7ee', '#8fd0a4', '#1e6b3a', '#2e9e5b'], err: ['#fdeeee', '#f0a8a8', '#8c2b2b', '#d9534f'], wait: ['#eef4ff', '#a8c4f0', '#2b4a8c', '#4a7fd9'] };
            var c = colors[kind] || colors.run;
            el.style.cssText = 'display:block;margin-top:12px;background:' + c[0] + ';border:1.5px solid ' + c[1] + ';border-radius:14px;padding:12px 14px;color:' + c[2] + ';';
            el.innerHTML = '<div style="display:flex;align-items:center;gap:8px;">' +
                '<div style="flex:1;font-weight:900;font-size:14.5px;">' + esc(title) + '</div>' +
                (kind === 'run' ? '<div style="font-weight:900;font-size:14px;">' + pct + '%</div>' :
                 '<button onclick="window.__gachaImportClose86()" style="background:none;border:none;color:' + c[2] + ';font-size:17px;font-weight:900;cursor:pointer;padding:2px 6px;" title="关闭">×</button>') +
                '</div>' +
                '<div style="height:9px;border-radius:99px;background:rgba(0,0,0,.09);margin:9px 0 8px;overflow:hidden;"><div style="height:100%;width:' + pct + '%;border-radius:99px;background:' + c[3] + ';transition:width .25s;"></div></div>' +
                '<div style="font-size:13px;line-height:1.7;">' + desc + '</div>' +
                (kind === 'wait' ? '<div style="display:flex;gap:8px;margin-top:10px;"><button onclick="window.__gachaImportYes86()" style="flex:1;background:#c0392b;color:#fff;border:none;border-radius:999px;padding:11px;font-size:14px;font-weight:900;cursor:pointer;">确认导入，覆盖现在的数据</button><button onclick="window.__gachaImportNo86()" style="flex:1;background:#fff;color:#7a5a30;border:1.5px solid #e0d2c2;border-radius:999px;padding:11px;font-size:14px;font-weight:900;cursor:pointer;">先不导入</button></div>' : '');
            try { el.scrollIntoView({ block: 'nearest' }); } catch (e) {}
        }
        function lock86(on) {
            ['gacha-import-paste-btn'].forEach(function (id) { var b = hostDoc.getElementById(id); if (b) { b.disabled = on; b.style.opacity = on ? '.55' : ''; } });
        }
        hostWindow.__gachaImportClose86 = function () { var el = box86(); if (el) el.style.display = 'none'; };
        hostWindow.__gachaImportNo86 = function () { pending86 = null; busy86 = false; lock86(false); show86(0, '已取消导入', '没有动现在的数据。想导入再选文件或粘贴一次就行。', 'wait'); };
        hostWindow.__gachaImportYes86 = function () { var p = pending86; pending86 = null; if (p) apply86(p); };
        async function apply86(data) {
            var full = data.type === 'gacha-full-backup';
            var src = data.state || data.settings;
            var backupBefore = null;
            try {
                show86(45, '正在导入…', '第 4/6 步：先把现在的数据留一份底，万一失败自动恢复。'); await yield86();
                backupBefore = JSON.parse(JSON.stringify(state || {}));
                var keys = Object.keys(src);
                var totalItems = 0, doneItems = 0;
                keys.forEach(function (k) { var v = src[k]; totalItems += (v && typeof v === 'object') ? Math.max(1, Object.keys(v).length) : 1; });
                for (var ki = 0; ki < keys.length; ki++) {
                    var k = keys[ki], v = src[k];
                    if (v && typeof v === 'object' && !Array.isArray(v) && Object.keys(v).length > 200) {
                        var out = {}, sub = Object.keys(v);
                        for (var si = 0; si < sub.length; si += 200) {
                            for (var sj = si; sj < Math.min(si + 200, sub.length); sj++) out[sub[sj]] = v[sub[sj]];
                            doneItems += Math.min(200, sub.length - si);
                            show86(45 + Math.round(doneItems / Math.max(1, totalItems) * 25), '正在导入…', '第 5/6 步：分批写入数据（' + esc(k) + ' ' + Math.min(si + 200, sub.length) + '/' + sub.length + '），界面不会冻住。');
                            await yield86();
                        }
                        state[k] = out;
                    } else { state[k] = v; doneItems += (v && typeof v === 'object') ? Math.max(1, Object.keys(v).length) : 1; }
                }
                show86(75, '正在保存到本地…', '第 6/6 步：写入存档并读回来校验，确认真的存上了。'); await yield86();
                try { flushSave65(); } catch (e) {}
                var back = null;
                try { back = JSON.parse(hostWindow.localStorage.getItem(KEY) || 'null'); } catch (e) {}
                if (!back) throw new Error('存档读回失败，可能是浏览器存储满了');
                var want = backupCounts57(src), got = backupCounts57(back);
                if (full && want !== got) throw new Error('读回校验对不上（备份里 ' + want + '，存进去 ' + got + '）');
                try { applySsrGlow56(); } catch (e) {}
                try { snapshotState56(); } catch (e) {}
                show86(92, '导入完成，正在刷新界面…', '数据已保存：' + esc(got) + '。'); await yield86();
                busy86 = false; lock86(false);
                try { openPanel(); } catch (e) {}
                show86(100, '✅ 导入成功', (full ? '全部数据已恢复：' + esc(got) : '设置已恢复') + '，备份版本 v' + esc(data.version || '?') + '。收藏/分类/玩后感都在上面这个数里，对一下就放心了。', 'ok');
                toast('导入成功（' + got + '）', 'success');
            } catch (e) {
                if (backupBefore) { try { Object.keys(state).forEach(function (k) { delete state[k]; }); Object.assign(state, backupBefore); flushSave65(); } catch (err) {} }
                busy86 = false; lock86(false);
                show86(100, '❌ 导入失败，已恢复原数据', '原因：' + esc(e && e.message || e) + '。现在的数据没被改坏，可以换个备份文件再试一次；存储满了就先清掉不用的酒馆数据再导。', 'err');
                toast('导入失败，已恢复原数据', 'error');
            }
        }
        async function parse86(text, sourceLabel) {
            if (busy86) { toast('正在导入中，等进度条走完', 'warning'); return; }
            busy86 = true; lock86(true);
            try {
                show86(15, '正在解析备份…', '第 2/6 步：' + esc(sourceLabel) + '，共 ' + Math.max(1, Math.round(text.length / 1024)) + ' KB。大备份解析要几秒，进度条会动就没卡死。');
                await yield86();
                var data = null;
                try { data = JSON.parse(text); } catch (e) { throw new Error('这份内容不是完整的备份 JSON（可能复制时少了一截），请重新导出或选原文件导入'); }
                show86(30, '正在校验备份…', '第 3/6 步：确认是抽卡备份、里面有数据。'); await yield86();
                if (!data || (data.type !== 'gacha-full-backup' && data.type !== 'gacha-settings-backup') || !(data.state || data.settings))
                    throw new Error('这不是抽卡备份文件，导入取消，原数据没动');
                var full = data.type === 'gacha-full-backup';
                pending86 = data;
                show86(40, '备份读好了，等你确认', (full ? '这是<b>全部数据</b>备份，里面有：' + esc(backupCounts57(data.state || data.settings)) + '，备份版本 v' + esc(data.version || '?') + '。确认后会整包覆盖现在的数据。'
                    : '这是<b>设置</b>备份，备份版本 v' + esc(data.version || '?') + '。确认后覆盖现在的设置，收藏/分类/玩后感不动。'), 'wait');
            } catch (e) {
                busy86 = false; lock86(false);
                show86(100, '❌ 导入没开始', esc(e && e.message || e) + '。', 'err');
            }
        }
        hostWindow.__gachaSettingsImportPaste = function () {
            var el = hostDoc.getElementById('gacha-settings-paste');
            if (!el || !el.value.trim()) { show86(0, '先粘贴备份内容', '把导出的备份整段粘贴到上面输入框，再点「导入粘贴的备份」。大备份推荐用选文件导入，更稳。', 'wait'); return; }
            var text = el.value;
            show86(8, '正在读取粘贴内容…', '第 1/6 步：读取粘贴的备份。');
            setTimeout(function () { parse86(text, '粘贴内容'); }, 30);
        };
        hostWindow.__gachaSettingsImportFile = function (input) {
            var f = input && input.files && input.files[0];
            if (input) input.value = '';
            if (!f) return;
            if (busy86) { toast('正在导入中，等进度条走完', 'warning'); return; }
            show86(3, '正在读取文件…', '第 1/6 步：' + esc(f.name || '备份文件') + '（' + Math.max(1, Math.round(f.size / 1024)) + ' KB）。');
            var reader = new FileReader();
            reader.onprogress = function (ev) { if (ev && ev.total) show86(3 + Math.round(ev.loaded / ev.total * 10), '正在读取文件…', '第 1/6 步：已读 ' + Math.round(ev.loaded / 1024) + '/' + Math.round(ev.total / 1024) + ' KB。'); };
            reader.onload = function () { parse86(String(reader.result || ''), '文件 ' + (f.name || '')); };
            reader.onerror = function () { show86(100, '❌ 文件读取失败', '浏览器没能读这个文件，换个位置存一份再选，或用粘贴导入。原数据没动。', 'err'); };
            reader.onabort = function () { show86(0, '已取消读取', '原数据没动。', 'wait'); };
            try { reader.readAsText(f); } catch (e) { show86(100, '❌ 文件读取失败', esc(e && e.message || e), 'err'); }
        };
        hostWindow.__gachaImport86 = { show: show86, parse: parse86, isBusy: function () { return busy86; } };
    })();

'''
rep("\n console.log('[角色卡抽卡] v' + VERSION", module + "\n console.log('[角色卡抽卡] v' + VERSION")
assert 'gacha-import-progress' in s and '__gachaImportYes86' in s and "var VERSION='8.3.86';" in s
assert 'mufy' not in s.lower()
for f in ['gacha-v3.js','gacha-main.js','index.js']:
    (root/f).write_text(s)
man=json.loads((root/'manifest.json').read_text()); man['version']='8.3.86'
(root/'manifest.json').write_text(json.dumps(man,ensure_ascii=False,indent=2)+'\n')
ver=json.loads((root/'versions.json').read_text()); ver['beta']='8.3.86'
ver['history'].insert(0,{'version':'8.3.86','date':'2026-12-16','ref':'main','feature':FEAT,'notes':NOTE})
(root/'versions.json').write_text(json.dumps(ver,ensure_ascii=False,indent=2)+'\n')
readme=(root/'README.md').read_text()
(root/'README.md').write_text('## v8.3.86 更新\n\nv8.3.86（'+NOTE+'\n\n'+readme)
old=json.loads((root/'酒馆助手脚本-角色卡抽卡v8.3.85.json').read_text())
old['name']='角色卡抽卡 v8.3.86'; old['content']=s
(root/'酒馆助手脚本-角色卡抽卡v8.3.86.json').write_text(json.dumps(old,ensure_ascii=False,indent=2))
bk=root/'backups/v8.3.86'; bk.mkdir(parents=True,exist_ok=True)
for f in ['index.js','gacha-main.js','manifest.json','versions.json','README.md']:
    shutil.copy(root/f,bk/f)
print('v8.3.86 built len',len(s))
