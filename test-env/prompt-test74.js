// v8.3.74 提示词+判定管线专项测试: 模拟AI各种输出(含猜错性别/分数矛盾/配角陷阱), 验本地规则兜底
const fs = require('fs');
const { JSDOM } = require('jsdom');
const code = fs.readFileSync(process.argv[2] || (__dirname + '/../gacha-v3.js'), 'utf8');
const chars = [{ name: '测试卡', avatar: 't.png', description: '男主将军称玩家夫人', personality: '', scenario: '', tags: [], data: {} }];
const dom = new JSDOM(`<!DOCTYPE html><html><body><div id="extensionsMenu"></div><textarea id="send_textarea"></textarea><iframe id="f"></iframe></body></html>`,
  { runScripts: 'dangerously', url: 'http://localhost:8000/', pretendToBeVisual: true });
const host = dom.window;
host.toastr = { success(){}, warning(){}, error(){} };
host.SillyTavern = { getContext: () => ({ characters: chars, selectCharacterById(){} }) };
const fw = host.document.getElementById('f').contentWindow;
fw.eventOn = () => {}; fw.getButtonEvent = n => 'btn:' + n;
fw.eval(code);
let pass = 0, fail = 0;
function assert(c, label) { console.log((c ? 'PASS ' : 'FAIL ') + label); c ? pass++ : fail++; }
setTimeout(() => {
  const CI = host.__gachaClassifyInternals;
  assert(!!CI, 'classify internals');
  const mk = (id, description) => ({ id, name: id, tags: [], description, personality: '', scenario: '', firstMes: '', bookText: '' });
  const S = (BG, BL, GL, M, Y) => ({ BG, BL, GL, '多人群像': M, '系统工具卡': Y });
  const cases = [
    // [desc, ai, expectBig, label]
    ['男主将军称玩家夫人', { scores: S(92,2,0,0,0), leadGender:'男', playerGender:'女', loveCount:1, evidence:'称玩家夫人' }, 'BG', '标准BG'],
    ['男主将军与玩家恋爱', { scores: S(92,5,0,0,0), leadGender:'男', playerGender:'男', loveCount:1, evidence:'男主恋爱线' }, 'BG', 'AI猜玩家男+BG高分不误判BL'],
    ['女主师姐称玩家师弟', { scores: S(90,0,3,0,0), leadGender:'女', playerGender:'男', loveCount:1, evidence:'称玩家师弟' }, 'BG', '女主+男玩家BG'],
    ['女主与玩家恋爱', { scores: S(90,0,5,0,0), leadGender:'女', playerGender:'女', loveCount:1, evidence:'女主恋爱线' }, 'BG', 'AI猜玩家女+BG高分不误判GL'],
    ['双女主百合学姐与女性玩家', { scores: S(5,0,90,0,0), leadGender:'女', playerGender:'女', loveCount:1, evidence:'双女主百合' }, 'GL', '真GL'],
    ['双男主攻受设定', { scores: S(4,92,0,0,0), leadGender:'男', playerGender:'男', loveCount:1, evidence:'双男主攻受' }, 'BL', '真BL'],
    ['男主与男性玩家恋爱', { scores: S(20,88,0,0,0), leadGender:'男', playerGender:'男', loveCount:1, evidence:'男主+男性玩家' }, 'BL', '男主男玩家高BL分'],
    ['男主将军称玩家夫人, 配角有攻受副CP', { scores: S(92,5,0,0,0), leadGender:'男', playerGender:'女', loveCount:1, evidence:'称玩家夫人' }, 'BG', '配角攻受不误判BL'],
    ['男主称玩家夫人, 妹妹是百合', { scores: S(92,0,5,0,0), leadGender:'男', playerGender:'女', loveCount:1, evidence:'称玩家夫人' }, 'BG', '配角百合不误判GL'],
    ['三位男主都可攻略修罗场', { scores: S(35,0,0,90,0), leadGender:'多', playerGender:'女', loveCount:3, evidence:'三位可攻略' }, '多人群像', '真群像'],
    ['男主与三位朋友日常, 称玩家夫人', { scores: S(92,0,0,12,0), leadGender:'男', playerGender:'女', loveCount:3, evidence:'称玩家夫人' }, 'BG', '多配角不误判群像'],
    ['只有任务系统面板发布任务', { scores: S(0,0,0,0,92), leadGender:'无', playerGender:'未知', loveCount:0, evidence:'系统面板' }, '系统工具卡', '真系统'],
    ['男主带任务系统面板称玩家夫人', { scores: S(88,0,0,0,45), leadGender:'男', playerGender:'女', loveCount:1, evidence:'称玩家夫人' }, 'BG', '带系统恋爱不误判系统'],
    ['双男主攻受, 配角是王府小姐', { scores: S(10,92,0,0,0), leadGender:'男', playerGender:'男', loveCount:1, evidence:'双男主攻受' }, 'BL', '配角小姐不误杀BL'],
    ['神秘旅人身份不明', { scores: S(55,50,0,0,0), leadGender:'未知', playerGender:'未知', loveCount:1, evidence:'证据不明' }, 'BG', '拿不准默认BG+待复核'],
  ];
  cases.forEach(([desc, ai, expect, label], i) => {
    const dec = CI.decideBigCat(mk('case' + i, desc), ai);
    assert(dec.big === expect, label + ' => ' + dec.big + ' (expect ' + expect + ')');
  });
  const vague = CI.decideBigCat(mk('vague', '神秘旅人'), { scores: S(55,50,0,0,0), leadGender:'未知', playerGender:'未知', loveCount:1, evidence:'证据不明' });
  assert(vague.needReview === true, '拿不准标待复核');
  // 提示词文本精确性
  const src = code;
  ['判定顺序：先定主角性别', '女主+男性玩家', '配角是小姐但玩家性别没写', '恋爱对象只数可攻略的',
   '带系统设定的男主女主恋爱卡不算系统工具', '证据15字内引用性别或关系的原词', 'temperature: 0.1']
    .forEach(t => assert(src.includes(t), '提示词含: ' + t));
  // 解析行
  const line = CI.parseClassifyLine('0|BG=92,BL=2,GL=0,多人群像=0,系统工具卡=0|主角:男|玩家:女|恋爱对象:1|证据:称玩家夫人|题材:古风|人设:病娇');
  assert(line && line.scores.BG === 92 && line.playerGender === '女', '打分行解析');
  console.log(`prompt-test74: ${pass} PASS / ${fail} FAIL`);
  process.exit(fail ? 1 : 0);
}, 900);
