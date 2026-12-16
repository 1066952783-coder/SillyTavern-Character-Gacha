import pathlib
p=pathlib.Path('/home/hatch/workspace/sillytavern-gacha/gacha-v3.js'); s=p.read_text()
def rep(old,new):
    global s; assert old in s, old[:90]; s=s.replace(old,new,1)
# 玩后感: 保存并关闭整个面板按钮
rep("""'<button style="flex:1;padding:15px 16px;border-radius:16px;border:none;background:linear-gradient(135deg,#3fae87,#6fc7a8);color:#fff;font-size:16px;font-weight:900;white-space:nowrap;box-shadow:0 9px 22px rgba(63,174,135,.45);cursor:pointer;" onclick="window.__gachaPlayReviewSave()">🎟 保存玩后感</button>' +""",
"""'<button style="flex:1;padding:15px 16px;border-radius:16px;border:none;background:linear-gradient(135deg,#3fae87,#6fc7a8);color:#fff;font-size:16px;font-weight:900;white-space:nowrap;box-shadow:0 9px 22px rgba(63,174,135,.45);cursor:pointer;" onclick="window.__gachaPlayReviewSave()">🎟 保存玩后感</button>' +
                '<button style="flex:1;padding:15px 16px;border-radius:16px;border:none;background:var(--g-primary,linear-gradient(135deg,#e86a9a,#d94f86));color:var(--g-primary-color,#fff);font-size:16px;font-weight:900;white-space:nowrap;cursor:pointer;" onclick="window.__gachaPlayReviewSave(true)">保存并关闭面板</button>' + /*v83写完直接关整个面板*/""")
rep("hostWindow.__gachaPlayReviewSave = function () {",
    "hostWindow.__gachaPlayReviewSave = function (closeAfter83) {")
rep("""            save(); playReviewEdit = false; openPanel();
            toast('玩后感保存好啦 ★' + state.reviews[detailCard.id].rating);""",
"""            save(); playReviewEdit = false;
            toast('玩后感保存好啦 ★' + state.reviews[detailCard.id].rating);
            if (closeAfter83) { hostWindow.__gachaClose(); return; } /*v83保存完直接关整个面板回酒馆*/
            openPanel();""")
# 键盘乱跳根因: 点星/心情/还想再玩整面板重建, 输入框被销毁重建键盘收起又弹起+滚动跳位 -> 原地更新不重建
rep("""    hostWindow.__gachaPlayReviewStar = function (n) { captureReviewDraft(); reviewDraft.rating = n; openPanel(); };
    hostWindow.__gachaPlayReviewMood = function (m) { captureReviewDraft(); reviewDraft.mood = (reviewDraft.mood === m ? '' : m); openPanel(); };
    hostWindow.__gachaPlayReviewReplay = function () { captureReviewDraft(); reviewDraft.replay = !reviewDraft.replay; openPanel(); };""",
"""    hostWindow.__gachaPlayReviewStar = function (n) { captureReviewDraft(); reviewDraft.rating = n;
        try { hostDoc.querySelectorAll('.gacha-pr-star').forEach(function (b, i) { var on = i < n; b.textContent = on ? '★' : '☆'; b.setAttribute('data-star-on', on ? '1' : '0'); b.style.color = on ? 'var(--g-accent)' : '#d8d8d8'; b.style.textShadow = on ? '0 0 12px rgba(245,180,60,.65)' : ''; }); } catch (e) { openPanel(); } }; /*v83原地更新不重建,键盘不跳*/
    hostWindow.__gachaPlayReviewMood = function (m) { captureReviewDraft(); reviewDraft.mood = (reviewDraft.mood === m ? '' : m);
        try { hostDoc.querySelectorAll('[data-mood74]').forEach(function (b) { var on = b.getAttribute('data-mood74') === reviewDraft.mood; b.setAttribute('data-mood-on', on ? '1' : '0');
            b.style.background = on ? 'var(--g-chip-on,#e86a9a)' : 'var(--g-chip-bg,#fff)'; b.style.color = on ? 'var(--g-chip-on-color,#fff)' : 'var(--g-chip-color,#5a3a44)'; b.style.transform = on ? 'scale(1.04)' : '';
            var dot = b.querySelector('span'); b.textContent = ''; if (dot) b.appendChild(dot); b.appendChild(hostDoc.createTextNode((on ? '✓ ' : '') + b.getAttribute('data-mood74'))); }); } catch (e) { openPanel(); } };
    hostWindow.__gachaPlayReviewReplay = function () { captureReviewDraft(); reviewDraft.replay = !reviewDraft.replay; openPanel(); };""")
# resize(键盘弹出触发)时不量几何改高度, 防面板跳
rep("hostWindow.addEventListener('resize',function(){setTimeout(checkPanel70,60);});",
    "hostWindow.addEventListener('resize',function(){var ae83=hostDoc.activeElement;if(ae83&&(ae83.tagName==='INPUT'||ae83.tagName==='TEXTAREA'))return; /*v83键盘弹出触发resize不改几何防乱跳*/ setTimeout(checkPanel70,60);});")
# 下滑卡顿: scroll事件每帧clearTimeout/setTimeout -> 120ms内只排一次
rep("""    hostWindow.__gachaScrolling66=true;
    /* v67: 滑动不再切背景/阴影(灰闪根因), 只冻结非必要更新 */
    hostWindow.__gachaScrollAt81=Date.now(); /*v81每次滑动都推迟, 停稳才flush*/
    if(scrollTimer66)clearTimeout(scrollTimer66);
    scrollTimer66=setTimeout(flushRender66,380);""",
"""    hostWindow.__gachaScrolling66=true;
    var now83=Date.now();
    hostWindow.__gachaScrollAt81=now83; /*v81停稳才flush*/
    if(now83-(hostWindow.__gachaScrollSched83||0)>120){hostWindow.__gachaScrollSched83=now83; if(scrollTimer66)clearTimeout(scrollTimer66); scrollTimer66=setTimeout(flushRender66,380);} /*v83滑动事件不再每帧设定时器*/""")
# API发烫: 分类2路->1路, maxTokens降
rep("for (var w = 0; w < Math.min(2, chunks.length); w++) { running++; worker(); }",
    "for (var w = 0; w < Math.min(1, chunks.length); w++) { running++; worker(); } /*v83单路分类降发烫,进度照常*/")
rep("toast((mode === 'recheck' ? '精准复核 ' : '开始分类 ') + total + ' 张，一批 ' + chunkSize + ' 张、2 路并行，进度区有停止按钮');",
    "toast((mode === 'recheck' ? '精准复核 ' : '开始分类 ') + total + ' 张，一批 ' + chunkSize + ' 张单路跑（防发烫），进度区有停止按钮');")
rep("label: '分类', maxTokens: level >= 2 ? 6000 : (level >= 1 ? 5000 : 4000),",
    "label: '分类', maxTokens: level >= 2 ? 3000 : (level >= 1 ? 3000 : 2500), /*v83输出只要几行,额度降下来少烧思考*/")
# 巡逻降频: 双几何巡逻合并(4s那条停,留3s), watchdog12->20, patrol65 10->15
rep("""    if(hostDoc.hidden||hostWindow.__gachaScrolling66)return; /*v82滑动时巡逻让路*/
    checkPanel69();
    },4000);""",
"""    if(hostDoc.hidden||hostWindow.__gachaScrolling66)return;
    checkPanel69();
    },9000); /*v83与v70巡逻重复,降频*/""")
rep("}, 12000); /*v73去臃肿: watchdog降频*/","}, 20000); /*v83 watchdog再降频*/")
rep("setInterval(patrol65,10000); /*v73慢巡逻降频*/","setInterval(patrol65,15000); /*v83慢巡逻再降频*/")
p.write_text(s); print('ok')
