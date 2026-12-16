#!/usr/bin/env python3
# v8.3.89 分类进度更新后回到113张: 存档防缩水/配额腾挪/更新前落盘/旧备份合并/IDB镜像
import json, shutil, re
from pathlib import Path
root = Path(__file__).resolve().parent.parent
s = (root / 'gacha-v3.js').read_text()
assert "var VERSION='8.3.88';" in s
NOTE = '尝鲜版：分类进度不再被更新清掉。存档写入防缩水（旧副本/旧状态盖不掉新分类），存储满了先腾更新缓存再存、存不上会明说不再装没事；更新/回退前先把分类落盘再切换；旧备份和脚本版旧数据打开自动合并找回；另加一份 IndexedDB 镜像备份，localStorage 满了也能恢复。推荐稳定版 v8.3.77 不动。'
FEAT = '分类进度更新不丢/存档防缩水/旧数据自动找回'
def rep(old,new,cnt=1):
    global s
    assert s.count(old)>=cnt, 'NOT FOUND '+old[:160]
    s=s.replace(old,new,cnt)
rep("var VERSION='8.3.88';","var VERSION='8.3.89';")
rep("var CHANGELOG = 'v8.3.88（","var CHANGELOG = 'v8.3.89（"+NOTE+" v8.3.88（")
m=re.search(r"(\s*)'8\.3\.88': '[^']*',", s); assert m
s=s[:m.start()]+m.group(1)+"'8.3.89': '"+FEAT+"',"+s[m.start():]
old_fb="{ version: VERSION, date: '2026-12-16', ref: 'main', feature: '"
i=s.index(old_fb); j=s.index("' },",i)
new_entry=("{ version: VERSION, date: '2026-12-16', ref: 'main', feature: '"+FEAT+"', notes: '"+NOTE+"' },\n"
 "            { version: '8.3.88', date: '2026-12-16', ref: 'main', feature: '页签跟手/公告恢复好样式/流畅减负', notes: '尝鲜版：页签按下立刻高亮，公告恢复之前样式，流畅减负。' },")
s=s[:i]+new_entry+s[j+4:]
rep("'8.3.88': 1 }","'8.3.88': 1, '8.3.89': 1 }")

# ---------- 1) 存档核心: 防缩水合并 + 配额腾挪 + 失败明示 + 旧数据迁移 ----------
old_save = """    var saveTimer65=null,saveDirty65=false;
    function flushSave65(){try{if(saveTimer65){clearTimeout(saveTimer65);saveTimer65=null;}saveDirty65=false;hostWindow.localStorage.setItem(KEY, JSON.stringify(state));}catch(e){}}
    function save() {
        try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;}catch(e){}/*genGuard63e*/
        saveDirty65=true;if(saveTimer65)return;
        saveTimer65=setTimeout(function(){saveTimer65=null;flushSave65();},30);
    }"""
new_save = """    var saveTimer65=null,saveDirty65=false;
    /* v89 分类进度更新后回到113张根治:
       旧问题: ①flushSave无代次守卫,旧副本切后台/关页把旧状态盖回新分类;
       ②localStorage被1.7MB热更新缓存+状态+备份副本挤满时setItem静默失败,
       分类只活在内存里,更新一刷新就回到上次存上的113张;
       ③更新切换前不落盘,节流中的分类被新版读旧存档冲掉。 */
    var allowShrink89=false, saveFailToast89=false;
    function protectedCount89(st){try{return Object.keys((st&&st.summaries)||{}).length+Object.keys((st&&st.owned)||{}).length+Object.keys((st&&st.reviews)||{}).length;}catch(e){return 0;}}
    var lastStoredCount89=protectedCount89(state);
    function hasBig89(sm){return !!sm&&Array.isArray(sm.tags)&&sm.tags.some(function(t){return BIG_CATS.indexOf(t)>=0;});}
    function mergeProtected89(src){ /* 把src里有、内存里没有/被清掉大类的分类收藏玩后感合并回来,返回找回数 */
        var changed=0; if(!src||typeof src!=='object')return 0;
        ['summaries','owned','reviews','rarityOverrides'].forEach(function(k){
            if(!state[k]||typeof state[k]!=='object')state[k]={};
            Object.keys(src[k]||{}).forEach(function(id){
                var cur=state[k][id], old=src[k][id];
                if(cur==null){state[k][id]=old;changed++;}
                else if(k==='owned'&&Number(old)>Number(cur)){state[k][id]=old;changed++;}
                else if(k==='summaries'&&!cur.manual&&!hasBig89(cur)&&hasBig89(old)){state[k][id]=old;changed++;}
            });
        });
        if((!state.wishlist||!state.wishlist.length)&&Array.isArray(src.wishlist)&&src.wishlist.length){state.wishlist=src.wishlist;changed++;}
        if((!state.customPools||!state.customPools.length)&&Array.isArray(src.customPools)&&src.customPools.length){state.customPools=src.customPools;changed++;}
        if((state.total||0)<(src.total||0)){state.total=src.total;changed++;}
        return changed;
    }
    function markAllowShrink89(){allowShrink89=true;} /* 用户主动清空/导入/重置才允许变小 */
    function forceBackup89(){try{hostWindow.localStorage.setItem('gacha_state_backup56',JSON.stringify({at:Date.now(),version:VERSION,summaries:state.summaries||{},owned:state.owned||{},reviews:state.reviews||{},rarityOverrides:state.rarityOverrides||{},wishlist:state.wishlist||[],customPools:state.customPools||[],total:state.total||0,fragments:state.fragments||0}));}catch(e){}try{hostWindow.__gachaIdbForce89=true;if(hostWindow.__gachaIdbWrite89)hostWindow.__gachaIdbWrite89(true);}catch(e){}}
    function flushSave65(){
        try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return false;}catch(e){}/*v89旧副本不许刷盘盖新数据*/
        if(saveTimer65){clearTimeout(saveTimer65);saveTimer65=null;}
        var shrink=allowShrink89; allowShrink89=false;
        try{
            if(!shrink&&protectedCount89(state)<lastStoredCount89){
                var stored89=null; try{stored89=JSON.parse(hostWindow.localStorage.getItem(KEY)||'null');}catch(e){}
                if(stored89)mergeProtected89(stored89); /* 内存比存档少=旧状态,先合并再写,绝不缩水覆盖 */
            }
            var text89=JSON.stringify(state);
            try{hostWindow.localStorage.setItem(KEY,text89);}
            catch(e1){
                /* 存储满: 先腾可重拉的更新缓存/版本清单缓存(数据比缓存重要),再重试 */
                try{hostWindow.localStorage.removeItem('gacha_versions_cache');}catch(e){}
                try{hostWindow.localStorage.setItem(KEY,text89);}
                catch(e2){
                    try{hostWindow.localStorage.removeItem('gacha_main_cache');}catch(e){}
                    hostWindow.localStorage.setItem(KEY,text89);
                }
            }
            saveDirty65=false; lastStoredCount89=protectedCount89(state);
            if(shrink)forceBackup89(); /* 主动清空后备份同步变小,下次打开不复活 */
            try{if(hostWindow.__gachaIdbWrite89)hostWindow.__gachaIdbWrite89(false);}catch(e){}
            return true;
        }catch(e){
            saveDirty65=true; /* 没存上就留脏标记,下次save再试,不装没事 */
            if(!saveFailToast89){saveFailToast89=true;try{toast('存档没存上，浏览器存储满了。分类还在当前页面里，先别刷新，去设置导出全部备份再清空间','error');}catch(err){}}
            return false;
        }
    }
    function save() {
        try{if(hostWindow.__gachaGen&&typeof __gachaGen!=='undefined'&&hostWindow.__gachaGen!==__gachaGen)return;}catch(e){}/*genGuard63e*/
        saveDirty65=true;if(saveTimer65)return;
        saveTimer65=setTimeout(function(){saveTimer65=null;flushSave65();},30);
    }
    /* v89 旧数据自动迁移: 打开先合并旧备份快照+脚本版旧键,找回被更新冲掉的分类 */
    var migrated89=0;
    try{
        ['gacha_state_backup56','char_gacha_final_v1'].forEach(function(k89){
            try{var src89=JSON.parse(hostWindow.localStorage.getItem(k89)||'null');if(src89)migrated89+=mergeProtected89(src89.state||src89);}catch(e){}
        });
        if(migrated89>0){lastStoredCount89=Math.max(lastStoredCount89,protectedCount89(state));save();}
        hostWindow.__gachaMigrated89=migrated89;
    }catch(e){}
    hostWindow.__gachaSave89={flush:flushSave65,merge:mergeProtected89,markAllowShrink:markAllowShrink89,protectedCount:protectedCount89,state:function(){return state;}};"""
rep(old_save,new_save)

# restoreState56 改用强合并(空大类也找回), 不再只补缺失id
rep("""            var changed = false;
            ['summaries', 'owned', 'reviews', 'rarityOverrides'].forEach(function (k) {
                state[k] = state[k] || {};
                Object.keys(snap[k] || {}).forEach(function (id) {
                    if (!state[k][id]) { state[k][id] = snap[k][id]; changed = true; }
                    else if (k === 'owned' && snap[k][id] > state[k][id]) { state[k][id] = snap[k][id]; changed = true; }
                });
            });
            if ((!state.wishlist || !state.wishlist.length) && snap.wishlist && snap.wishlist.length) { state.wishlist = snap.wishlist; changed = true; }
            if ((!state.customPools || !state.customPools.length) && snap.customPools && snap.customPools.length) { state.customPools = snap.customPools; changed = true; }
            if ((state.total || 0) < (snap.total || 0)) { state.total = snap.total; changed = true; }""",
"""            var changed = mergeProtected89(snap) > 0; /*v89空大类/缺失都找回*/""")

# ---------- 2) 主动变小路径打标记 ----------
rep("        state = { gems: 1600, pitySSR: 0, pitySR: 0, total: 0, owned: {}, summaries: {}, reviews: {}, avoidBadDraw: false, lastPlayedCardId: '', quickReviewBtn: true, mascot: 'a', daily: { date: '', count: 0, newCards: 0 }, drawCount: 10, rarityOverrides: {}, api: api };",
    "        state = { gems: 1600, pitySSR: 0, pitySR: 0, total: 0, owned: {}, summaries: {}, reviews: {}, avoidBadDraw: false, lastPlayedCardId: '', quickReviewBtn: true, mascot: 'a', daily: { date: '', count: 0, newCards: 0 }, drawCount: 10, rarityOverrides: {}, api: api }; markAllowShrink89(); /*v89重置是主动清空*/")
rep("""    hostWindow.__gachaClearRecordsYes = function () {
        state.owned = {};""",
"""    hostWindow.__gachaClearRecordsYes = function () {
        markAllowShrink89(); state.owned = {};""")
rep("""        confirmDanger55('清空已收集？', '只清图鉴里已收集的 <b>' + n + ' 张</b>，收集数变回 0。保底进度、分类、玩后感、设置、限定池<b>不会</b>动。清了不能恢复。', '确认清空已收集', function () {
            state.owned = {};""",
"""        confirmDanger55('清空已收集？', '只清图鉴里已收集的 <b>' + n + ' 张</b>，收集数变回 0。保底进度、分类、玩后感、设置、限定池<b>不会</b>动。清了不能恢复。', '确认清空已收集', function () {
            markAllowShrink89(); state.owned = {};""")
rep("""        confirmDanger55('清除 SSR 记录？', '只清已收集里的 <b>' + ssr.length + ' 张 SSR</b>，收集数会少这几张。SR/R、保底进度、分类、玩后感、设置<b>不会</b>动。清了不能恢复。', '确认清除 SSR 记录', function () {
            ssr.forEach(function (c) { delete state.owned[c.id]; });""",
"""        confirmDanger55('清除 SSR 记录？', '只清已收集里的 <b>' + ssr.length + ' 张 SSR</b>，收集数会少这几张。SR/R、保底进度、分类、玩后感、设置<b>不会</b>动。清了不能恢复。', '确认清除 SSR 记录', function () {
            markAllowShrink89(); ssr.forEach(function (c) { delete state.owned[c.id]; });""")
# 导入整包覆盖是主动的
rep("""Object.keys(s).forEach(function (k) { state[k] = s[k];});
saveState();""",
"""Object.keys(s).forEach(function (k) { state[k] = s[k];});
markAllowShrink89(); saveState();""")
rep("                try { flushSave65(); } catch (e) {}\n                var back = null;",
    "                try { markAllowShrink89(); flushSave65(); } catch (e) {} /*v89导入主动覆盖*/\n                var back = null;")
rep("if (backupBefore) { try { Object.keys(state).forEach(function (k) { delete state[k]; }); Object.assign(state, backupBefore); flushSave65(); } catch (err) {} }",
    "if (backupBefore) { try { Object.keys(state).forEach(function (k) { delete state[k]; }); Object.assign(state, backupBefore); markAllowShrink89(); flushSave65(); } catch (err) {} }")

# ---------- 3) 更新/回退切换前先落盘+快照 ----------
rep("                try { hostWindow.localStorage.setItem('gacha_main_cache', JSON.stringify({ version: m2[1], code: code, at: Date.now() })); } catch (e) { toast('新版已拉到但缓存存不下，刷新可能回退，请在扩展页更新插件本体', 'warning'); }",
    "                try { flushSave65(); snapshotState56(); } catch (e) {} /*v89切换前分类先落盘*/\n                try { hostWindow.localStorage.setItem('gacha_main_cache', JSON.stringify({ version: m2[1], code: code, at: Date.now() })); } catch (e) { toast('新版已拉到但缓存存不下，刷新可能回退，请在扩展页更新插件本体', 'warning'); }")
rep("""            try {
                hostWindow.localStorage.setItem('gacha_main_cache', JSON.stringify({
                    version: entry.version, code: lock ? buildLockWrapper(entry.version, code) : code,
                    locked: !!lock, at: Date.now()
                }));
            } catch (e) { toast('新版拉到了但缓存存不下，刷新可能回退', 'warning'); }""",
"""            try { flushSave65(); snapshotState56(); } catch (e) {} /*v89更新/回退前分类先落盘*/
            try {
                hostWindow.localStorage.setItem('gacha_main_cache', JSON.stringify({
                    version: entry.version, code: lock ? buildLockWrapper(entry.version, code) : code,
                    locked: !!lock, at: Date.now()
                }));
            } catch (e) { toast('新版拉到了但缓存存不下，刷新可能回退', 'warning'); }""")
rep("hostWindow.__gachaUnlockVersion = function () { snapshotState56(); saveState(); unlockBase56(); };",
    "hostWindow.__gachaUnlockVersion = function () { snapshotState56(); flushSave65(); unlockBase56(); }; /*v89落盘再切*/")
rep("hostWindow.__gachaRollback = function (v) { snapshotState56(); saveState(); rollbackBase56(v); };",
    "hostWindow.__gachaRollback = function (v) { snapshotState56(); flushSave65(); rollbackBase56(v); }; /*v89落盘再切*/")
rep("hostWindow.__gachaSelfUpdate = function (btn, silent) { snapshotState56(); selfUpdateBase56(btn, silent); };",
    "hostWindow.__gachaSelfUpdate = function (btn, silent) { snapshotState56(); flushSave65(); selfUpdateBase56(btn, silent); }; /*v89落盘再切*/")
# 分类结束立刻落盘,不等节流
rep("""            hostWindow.__gachaClassifying = false;
            hostWindow.__gachaClassifyStop = false;
            save();""",
"""            hostWindow.__gachaClassifying = false;
            hostWindow.__gachaClassifyStop = false;
            flushSave65(); /*v89分类结束立刻落盘*/""")

# ---------- 4) IndexedDB 镜像备份(localStorage满了也能恢复) ----------
tail_marker = "\n console.log('[角色卡抽卡] v' + VERSION"
assert tail_marker in s
idb = """
    // ================= v8.3.89 IndexedDB镜像备份 =================
    (function(){
        var idb89=null, idbBusy89=false, idbLastAt89=0, idbLastCount89=-1;
        function open89(cb){
            try{
                if(idb89)return cb(idb89);
                var idb=hostWindow.indexedDB; if(!idb)return cb(null);
                var req=idb.open('gacha_backup89',1);
                req.onupgradeneeded=function(){try{req.result.createObjectStore('kv');}catch(e){}};
                req.onsuccess=function(){idb89=req.result;cb(idb89);};
                req.onerror=function(){cb(null);};
            }catch(e){cb(null);}
        }
        function snap89(){return {at:Date.now(),version:VERSION,summaries:state.summaries||{},owned:state.owned||{},reviews:state.reviews||{},rarityOverrides:state.rarityOverrides||{},wishlist:state.wishlist||[],customPools:state.customPools||[],total:state.total||0,fragments:state.fragments||0};}
        hostWindow.__gachaIdbWrite89=function(force){
            var now=Date.now();
            if(idbBusy89)return;
            if(!force&&now-idbLastAt89<10000)return;
            if(!force&&protectedCount89(state)===idbLastCount89&&now-idbLastAt89<60000)return;
            idbBusy89=true;
            open89(function(db){
                if(!db){idbBusy89=false;return;}
                try{
                    var tx=db.transaction('kv','readwrite'), store=tx.objectStore('kv');
                    var get=store.get('state');
                    get.onsuccess=function(){
                        var old=get.result, forceNow=force||hostWindow.__gachaIdbForce89;
                        hostWindow.__gachaIdbForce89=false;
                        if(old&&!forceNow&&protectedCount89(old)>protectedCount89(state)){
                            var back89=mergeProtected89(old); /* 镜像比内存多=内存丢了,合并回来不覆盖镜像 */
                            if(back89>0){save();try{toast('已从镜像备份找回 '+back89+' 条分类/收藏数据');}catch(e){}if(hostDoc.getElementById('gacha-overlay'))try{openPanel();}catch(e){}}
                            idbBusy89=false;idbLastAt89=Date.now();idbLastCount89=protectedCount89(state);return;
                        }
                        var put=store.put(snap89(),'state');
                        put.onsuccess=function(){idbBusy89=false;idbLastAt89=Date.now();idbLastCount89=protectedCount89(state);};
                        put.onerror=function(){idbBusy89=false;};
                    };
                    get.onerror=function(){idbBusy89=false;};
                }catch(e){idbBusy89=false;}
            });
        };
        /* 打开先读镜像合并,再写回当前(只增不减) */
        open89(function(db){
            if(!db)return;
            try{
                var get=db.transaction('kv','readonly').objectStore('kv').get('state');
                get.onsuccess=function(){
                    var old=get.result, back89=old?mergeProtected89(old):0;
                    if(back89>0){save();try{toast('已从镜像备份找回 '+back89+' 条分类/收藏数据');}catch(e){}if(hostDoc.getElementById('gacha-overlay'))try{openPanel();}catch(e){}}
                    hostWindow.__gachaIdbWrite89(true);
                };
                get.onerror=function(){hostWindow.__gachaIdbWrite89(true);};
            }catch(e){}
        });
        try{hostWindow.addEventListener('pagehide',function(){try{flushSave65();}catch(e){}try{hostWindow.__gachaIdbWrite89(true);}catch(e){}});}catch(e){}
        if(migrated89>0)setTimeout(function(){try{toast('已找回 '+migrated89+' 条旧分类/收藏数据，更新不会再清掉');}catch(e){}},1200);
    })();
"""
s=s.replace(tail_marker,"\n"+idb+tail_marker,1)

assert 'mufy' not in s.lower()
for f in ['gacha-v3.js','gacha-main.js','index.js']:
    (root/f).write_text(s)
man=json.loads((root/'manifest.json').read_text()); man['version']='8.3.89'
(root/'manifest.json').write_text(json.dumps(man,ensure_ascii=False,indent=2)+'\n')
ver=json.loads((root/'versions.json').read_text()); ver['beta']='8.3.89'; assert ver['stable']=='8.3.77'
ver['history'].insert(0,{'version':'8.3.89','date':'2026-12-16','ref':'main','feature':FEAT,'notes':NOTE})
(root/'versions.json').write_text(json.dumps(ver,ensure_ascii=False,indent=2)+'\n')
readme=(root/'README.md').read_text()
(root/'README.md').write_text('## v8.3.89 更新\n\nv8.3.89（'+NOTE+'\n\n'+readme)
old=json.loads((root/'酒馆助手脚本-角色卡抽卡v8.3.88.json').read_text())
old['name']='角色卡抽卡 v8.3.89'; old['content']=s
(root/'酒馆助手脚本-角色卡抽卡v8.3.89.json').write_text(json.dumps(old,ensure_ascii=False,indent=2))
bk=root/'backups/v8.3.89'; bk.mkdir(parents=True,exist_ok=True)
for f in ['index.js','gacha-main.js','manifest.json','versions.json','README.md']:
    shutil.copy(root/f,bk/f)
print('v8.3.89 built len',len(s))
