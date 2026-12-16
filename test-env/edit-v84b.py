import pathlib, json, shutil
root = pathlib.Path('/home/hatch/workspace/sillytavern-gacha')
p = root/'gacha-v3.js'; s = p.read_text()
def rep(old,new):
    global s; assert old in s, old[:100]; s=s.replace(old,new,1)

# 流畅: panelBad70便宜预检, 全表扫描(克隆/祖先计算样式/量宽)15秒一次
rep("""    if(ov.parentNode!==hostDoc.body&&ov.parentNode!==hostDoc.documentElement)return true;
    if(ancestorBad70(ov))return true;
    if(ov.parentNode===hostDoc.documentElement&&hostDoc.body&&ancestorBad70({parentNode:hostDoc.body})!==hostDoc.body)return true;""",
"""    if(ov.parentNode!==hostDoc.body&&ov.parentNode!==hostDoc.documentElement)return true;""")
rep("""    if((modal.style.getPropertyValue('width')||'')!==modalW70()+'px')return true;
    if(strayPanels70(ov).length)return true;
    if(ov.getBoundingClientRect){""",
"""    if((modal.style.getPropertyValue('width')||'')!==modalW70()+'px')return true;
    if(!hostDoc.getElementById('gacha-v70-style'))return true;
    var now84=Date.now();
    if(now84-(hostWindow.__gachaFullScan84||0)<15000)return false; /*v84流畅:便宜检查过就停,全表扫描15秒一次*/
    hostWindow.__gachaFullScan84=now84;
    if(ancestorBad70(ov))return true;
    if(ov.parentNode===hostDoc.documentElement&&hostDoc.body&&ancestorBad70({parentNode:hostDoc.body})!==hostDoc.body)return true;
    if(strayPanels70(ov).length)return true;
    if(ov.getBoundingClientRect){""")
# 原尾部重复的style检查删掉(已提前)
rep("""    }
    if(!hostDoc.getElementById('gacha-v70-style'))return true;
    return false;
    }catch(e){return false;}}""",
"""    }
    return false;
    }catch(e){return false;}}""")
# verify70量宽只在刚修过或15秒一次, 不再每次巡逻/点按都量
rep("function checkPanel70(){var did=false;if(panelBad70())did=fixPanelGeometry70('check');scheduleVerify70();return did;}",
    "function checkPanel70(){var did=false;if(panelBad70())did=fixPanelGeometry70('check');if(did||Date.now()-(hostWindow.__gachaVerifyAt84||0)>15000){hostWindow.__gachaVerifyAt84=Date.now();scheduleVerify70();} /*v84流畅:没修就不量宽*/ return did;}")
# 说明补流畅句(首处= v84)
flu = '⑥流畅再减负：面板几何巡逻以前每3秒把全页面扫一遍找克隆面板、还量宽逼重排版，这版便宜检查先行、全表扫描15秒一次，点按不再连带量宽，动效仪式保留。'
rep('推荐稳定版还是 v8.3.77 不动。小窗还是删的。 v8.3.83', flu+'推荐稳定版还是 v8.3.77 不动。小窗还是删的。 v8.3.83')
# FALLBACK notes首处
idx = s.index("feature: '键盘收起不卡半屏")
j = s.index('推荐稳定版还是 v8.3.77 不动。小窗还是删的。', idx)
s = s[:j] + flu + s[j:]
p.write_text(s)
(root/'gacha-main.js').write_text(s); (root/'index.js').write_text(s)
for fn in ['versions.json','README.md']:
    t=(root/fn).read_text(); assert '推荐稳定版还是 v8.3.77 不动。小窗还是删的。' in t
    (root/fn).write_text(t.replace('推荐稳定版还是 v8.3.77 不动。小窗还是删的。', flu+'推荐稳定版还是 v8.3.77 不动。小窗还是删的。',1))
# script json + backup同步
sj=root/'酒馆助手脚本-角色卡抽卡v8.3.84.json'
d=json.loads(sj.read_text()); d['content']=s; sj.write_text(json.dumps(d,ensure_ascii=False,indent=2))
bk=root/'backups/v8.3.84'
for f in ['index.js','gacha-main.js','manifest.json','versions.json','README.md']:
    shutil.copy(root/f, bk/f)
# mock断言
mp=root/'test-env/mock-test.js'; m=mp.read_text()
add="assert(src46.includes('__gachaFullScan84') && src46.includes('__gachaVerifyAt84'), 'v84流畅巡逻全扫降频不量宽');\n"
anchor="host.__gachaTab('draw'); await sleep(40);\nconst ov84"
assert anchor in m; m=m.replace(anchor, add+anchor,1)
# panelBad半屏断言: 便宜检查应直接判坏(高度)不受全扫节流影响, 已覆盖
mp.write_text(m)
print('ok')
