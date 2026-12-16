#!/usr/bin/env python3
# v89b 滑动卡顿: 滚动类真挂上暂停动画阴影/巡逻日志让路/不整页重渲染 + 删除玩后感主动标记
import json, shutil
from pathlib import Path
root=Path(__file__).resolve().parent.parent
s=(root/'gacha-v3.js').read_text()
assert "var VERSION='8.3.89';" in s
def rep(old,new,cnt=1):
    global s
    assert s.count(old)>=cnt,'NOT FOUND '+old[:150]
    s=s.replace(old,new,cnt)
# 删除玩后感是主动变小
rep("            else delete state.reviews[detailCard.id];",
    "            else { markAllowShrink89(); delete state.reviews[detailCard.id]; } /*v89删感言主动变小不复活*/")
# 1) 滚动时真挂暂停类(旧版只删不加,CSS从没生效) + passive监听
rep("""    var t=e.target;if(!t||t.id!=='gacha-modal')return;
    hostWindow.__gachaScrolling66=true;""",
"""    var t=e.target;if(!t||t.id!=='gacha-modal')return;
    if(!hostWindow.__gachaScrolling66){var ov89=hostDoc.getElementById('gacha-overlay');if(ov89&&ov89.classList)ov89.classList.add('gacha-scrolling66');} /*v89滚动暂停动画阴影类真挂上,只挂一次*/
    hostWindow.__gachaScrolling66=true;""")
rep("""    }catch(err){}
    },true);
    hostDoc.addEventListener('pointerdown',function(e){""",
"""    }catch(err){}
    },{capture:true,passive:true}); /*v89 passive滚动监听不挡帧*/
    hostDoc.addEventListener('pointerdown',function(e){""")
# 2) watchdog/日志/分类按钮巡逻滑动让路
rep("""    hostWindow.__gachaWatchdogTimer = setInterval(function () {
        if (hostDoc.hidden) return;""",
"""    hostWindow.__gachaWatchdogTimer = setInterval(function () {
        if (hostDoc.hidden || hostWindow.__gachaScrolling66) return; /*v89滑动巡逻让路*/""")
rep("""    function renderApiLog54() {
        try {
            ensureV54Style();""",
"""    function renderApiLog54() {
        if (hostWindow.__gachaScrolling66) { hostWindow.__gachaPendingLog66 = true; return; } /*v89滑动日志不重画,停稳补*/
        try {
            ensureV54Style();""")
rep("""    var __clsTick73=0;
    setInterval(function(){
    try{if(hostWindow.__gachaClassifying||pendingClassify63||(++__clsTick73%25===0))ensureV63bStyle(); /*v73空闲降频*/""",
"""    var __clsTick73=0;
    setInterval(function(){
    if(hostWindow.__gachaScrolling66)return; /*v89滑动分类巡逻让路*/
    try{if(hostWindow.__gachaClassifying||pendingClassify63||(++__clsTick73%25===0))ensureV63bStyle(); /*v73空闲降频*/""")
# wake73 滑动中不设定时器
rep("""    function wake73(){
    try{
    var now=Date.now();""",
"""    function wake73(){
    try{
    if(hostWindow.__gachaScrolling66){lastWake73=Date.now();return;} /*v89滑动中不 churn 定时器*/
    var now=Date.now();""")
# 3) 滑动中不整页/整body重渲染,排队停稳补
rep("""    function renderBody76(){
    try{
    var ov=hostDoc.getElementById('gacha-overlay'),bw=hostDoc.getElementById('gacha-body71'),md=hostDoc.getElementById('gacha-modal');""",
"""    function renderBody76(){
    if(hostWindow.__gachaScrolling66){hostWindow.__gachaPendingRender66=true;return true;} /*v89滑动不重渲染,停稳flush补*/
    try{
    var ov=hostDoc.getElementById('gacha-overlay'),bw=hostDoc.getElementById('gacha-body71'),md=hostDoc.getElementById('gacha-modal');""")
# 4) 滚动CSS: 暂停动画/过渡/阴影/模糊/will-change,停稳恢复(保特效不删)
rep("        if(migrated89>0)setTimeout(function(){try{toast('已找回 '+migrated89+' 条旧分类/收藏数据，更新不会再清掉');}catch(e){}},1200);",
"""        if(migrated89>0)setTimeout(function(){try{toast('已找回 '+migrated89+' 条旧分类/收藏数据，更新不会再清掉');}catch(e){}},1200);
        try{var st89=hostDoc.createElement('style');st89.id='gacha-v89-scroll-style';st89.textContent=[
        'html body #gacha-modal{-webkit-overflow-scrolling:touch;overscroll-behavior:contain;touch-action:pan-y;}',
        'html body #gacha-overlay.gacha-scrolling66 #gacha-modal *{animation-play-state:paused!important;transition:none!important;box-shadow:none!important;backdrop-filter:none!important;-webkit-backdrop-filter:none!important;will-change:auto!important;}',
        'html body #gacha-overlay.gacha-scrolling66 #gacha-modal{box-shadow:none!important;}',
        'html body #gacha-modal .gacha-row,html body #gacha-modal .gacha-wall-card,html body #gacha-modal .gacha-pick-card{contain:layout paint;}'
        ].join('');(hostDoc.head||hostDoc.documentElement).appendChild(st89);}catch(e){} /*v89滑动暂停重特效,停稳全恢复*/""")
# 文案补滑动
s=s.replace('另加一份 IndexedDB 镜像备份，localStorage 满了也能恢复。','另加一份 IndexedDB 镜像备份，localStorage 满了也能恢复。滑动时暂停动画阴影、巡逻日志让路、不整页重渲染，停稳特效全恢复。')
s=s.replace("'分类进度更新不丢/存档防缩水/旧数据自动找回'","'分类进度更新不丢/滑动不卡/旧数据自动找回'")
assert 'mufy' not in s.lower()
for f in ['gacha-v3.js','gacha-main.js','index.js']:(root/f).write_text(s)
# versions/readme/脚本json同步文案
ver=json.loads((root/'versions.json').read_text())
ver['history'][0]['feature']='分类进度更新不丢/滑动不卡/旧数据自动找回'
ver['history'][0]['notes']=ver['history'][0]['notes'].replace('另加一份 IndexedDB 镜像备份，localStorage 满了也能恢复。','另加一份 IndexedDB 镜像备份，localStorage 满了也能恢复。滑动时暂停动画阴影、巡逻日志让路、不整页重渲染，停稳特效全恢复。')
(root/'versions.json').write_text(json.dumps(ver,ensure_ascii=False,indent=2)+'\n')
old=json.loads((root/'酒馆助手脚本-角色卡抽卡v8.3.89.json').read_text());old['content']=s
(root/'酒馆助手脚本-角色卡抽卡v8.3.89.json').write_text(json.dumps(old,ensure_ascii=False,indent=2))
bk=root/'backups/v8.3.89';bk.mkdir(parents=True,exist_ok=True)
for f in ['index.js','gacha-main.js','manifest.json','versions.json','README.md']:shutil.copy(root/f,bk/f)
print('v89b scroll built')
