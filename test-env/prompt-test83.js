// v83 分类精确度专项: 标注陷阱案例 + 可疑口径模拟(非真机API)
const fs = require('fs');
const { JSDOM } = require('jsdom');
const code = fs.readFileSync(__dirname + '/../gacha-v3.js', 'utf8');
const hostHtml = `<!DOCTYPE html><html><head><meta charset="utf-8"></head><body>
<div id="extensionsMenu"></div><textarea id="send_textarea"></textarea>
<script>window.toastr={success:()=>{},warning:()=>{},error:()=>{}};
window.SillyTavern={getContext:()=>({characters:[{name:'测',avatar:'a.png',description:'男主',tags:[],data:{}}],selectCharacterById:()=>{}})};</script>
<iframe id="th-frame"></iframe></body></html>`;
const dom = new JSDOM(hostHtml, { runScripts: 'dangerously', url: 'http://localhost:8000/', pretendToBeVisual: true });
const host = dom.window, fw = host.document.getElementById('th-frame').contentWindow;
fw.eventOn = () => {}; fw.getButtonEvent = n => 'btn:' + n;
fw.eval(code);
const CI = host.__gachaClassifyInternals;
const mk = (id, d) => ({ id, name: id, tags: [], description: d, personality: '', scenario: '', firstMes: '', bookText: '' });
const S = (bg, bl, gl, multi, sys) => ({ BG: bg, BL: bl, GL: gl, '多人群像': multi, '系统工具卡': sys });
// [描述, AI输出, 期望大类]
const cases = [
 ['男主将军称玩家夫人', {scores:S(92,2,0,3,3),leadGender:'男',playerGender:'女',loveCount:1,confidence:'高',evidence:'称玩家夫人'}, 'BG'],
 ['女主师姐称玩家师弟', {scores:S(90,0,3,4,3),leadGender:'女',playerGender:'男',loveCount:1,confidence:'高',evidence:'称玩家师弟'}, 'BG'],
 ['学姐与女性玩家百合双女主', {scores:S(5,0,90,3,2),leadGender:'女',playerGender:'女',loveCount:1,confidence:'高',evidence:'双女主百合'}, 'GL'],
 ['双男主攻受,配角是王府小姐', {scores:S(4,92,0,2,2),leadGender:'男',playerGender:'男',loveCount:1,confidence:'高',evidence:'双男主攻受'}, 'BL'],
 ['三位男主都可攻略修罗场', {scores:S(10,0,0,85,5),leadGender:'多',playerGender:'女',loveCount:3,confidence:'高',evidence:'三位可攻略'}, '多人群像'],
 ['男主带任务系统面板与玩家恋爱称玩家夫人', {scores:S(85,0,0,5,10),leadGender:'男',playerGender:'女',loveCount:1,confidence:'高',evidence:'称玩家夫人'}, 'BG'],
 ['只有任务系统面板发布任务积分商城无恋爱主角', {scores:S(3,0,0,5,92),leadGender:'无',playerGender:'未知',loveCount:0,confidence:'高',evidence:'系统面板任务'}, '系统工具卡'],
 ['单个男主与玩家恋爱,玩家性别没写', {scores:S(80,8,2,5,5),leadGender:'男',playerGender:'未知',loveCount:1,confidence:'中',evidence:'玩家性别未写'}, 'BG'],
 ['单个女主与玩家恋爱,玩家性别没写', {scores:S(80,2,8,5,5),leadGender:'女',playerGender:'未知',loveCount:1,confidence:'中',evidence:'玩家性别未写'}, 'BG'],
 ['男主与三位朋友日常,称玩家夫人', {scores:S(88,0,0,8,4),leadGender:'男',playerGender:'女',loveCount:1,confidence:'高',evidence:'称玩家夫人'}, 'BG'],
 ['女主的男朋友是配角,女主与男性玩家恋爱', {scores:S(86,0,6,5,3),leadGender:'女',playerGender:'男',loveCount:1,confidence:'高',evidence:'女主+男性玩家'}, 'BG'],
 ['男主称玩家为先生,与男性玩家恋爱', {scores:S(10,85,0,3,2),leadGender:'男',playerGender:'男',loveCount:1,confidence:'高',evidence:'称玩家先生'}, 'BL'],
 ['女主称玩家为小姐,与女性玩家恋爱', {scores:S(8,0,86,4,2),leadGender:'女',playerGender:'女',loveCount:1,confidence:'高',evidence:'称玩家小姐'}, 'GL'],
 ['四位女主都可攻略', {scores:S(5,0,10,82,3),leadGender:'多',playerGender:'未知',loveCount:4,confidence:'高',evidence:'四位可攻略'}, '多人群像'],
 ['抽奖系统生成器工具卡无主角', {scores:S(2,0,0,3,95),leadGender:'无',playerGender:'未知',loveCount:0,confidence:'高',evidence:'抽奖系统生成器'}, '系统工具卡'],
 ['男主将军与玩家恋爱,AI误给BL高分但称玩家夫人', {scores:S(40,55,0,3,2),leadGender:'男',playerGender:'女',loveCount:1,confidence:'中',evidence:'称玩家夫人'}, 'BG'],
 ['女主与玩家恋爱,AI误给GL高分但称玩家师弟', {scores:S(42,0,53,3,2),leadGender:'女',playerGender:'男',loveCount:1,confidence:'中',evidence:'称玩家师弟'}, 'BG'],
 ['双女主但AI给BG略高', {scores:S(48,0,45,4,3),leadGender:'女',playerGender:'女',loveCount:1,confidence:'中',evidence:'双女主'}, 'GL'],
 ['双男主但AI给BG略高', {scores:S(47,46,0,4,3),leadGender:'男',playerGender:'男',loveCount:1,confidence:'中',evidence:'双男主'}, 'BL'],
 ['两位可攻略男主,AI给BG略高', {scores:S(45,0,0,48,7),leadGender:'多',playerGender:'女',loveCount:2,confidence:'中',evidence:'两位可攻略'}, '多人群像'],
 ['系统助手模拟器,AI给BG略高无恋爱', {scores:S(40,0,0,5,50),leadGender:'无',playerGender:'未知',loveCount:0,confidence:'中',evidence:'系统助手模拟器'}, '系统工具卡'],
 ['男主未婚夫与女性玩家婚约', {scores:S(90,3,0,4,3),leadGender:'男',playerGender:'女',loveCount:1,confidence:'高',evidence:'未婚夫婚约'}, 'BG'],
 ['女帝与女性玩家百合', {scores:S(6,0,88,4,2),leadGender:'女',playerGender:'女',loveCount:1,confidence:'高',evidence:'女帝百合'}, 'GL'],
 ['皇帝与男性玩家攻受', {scores:S(5,89,0,4,2),leadGender:'男',playerGender:'男',loveCount:1,confidence:'高',evidence:'皇帝攻受'}, 'BL'],
];
let ok = 0, review = 0;
cases.forEach(([d, ai, want], i) => {
  const dec = CI.decideBigCat(mk('c' + i, d), ai);
  if (dec.big === want) ok++; else console.log('MISS', d, 'got', dec.big, 'want', want, JSON.stringify(dec), JSON.stringify(CI.localEvidence(mk('x',d))));
  if (dec.needReview) review++;
});
console.log(`decide accuracy ${ok}/${cases.length}, needReview ${review}/${cases.length}`);

// 可疑口径模拟: 按截图构成(BL120 GL29 群像115 系统44 待复核178,去重464)
// 假设分数分布: 非BG中60%高置信(>=60领先>=15) 25%中(50-59) 15%低; 待复核中50%其实高置信
function simSuspicious() {
  const cats = [['BL',120],['GL',29],['多人群像',115],['系统工具卡',44]];
  let v71 = 464, v83 = 0, total = 0;
  cats.forEach(([cat, n]) => {
    for (let i = 0; i < n; i++) {
      const r = i / n;
      const mine = r < 0.6 ? 75 : (r < 0.85 ? 55 : 45);
      const s = [10,10,10,10,10]; s[['BG','BL','GL','多人群像','系统工具卡'].indexOf(cat)] = mine;
      CI.state.summaries['sim' + total] = { tags:[cat], manual:false, judge:{ s, review: i % 3 === 0 ? 1 : 0 } };
      if (CI.isSuspicious(mk('sim' + total, 'x'))) v83++;
      total++;
    }
  });
  // 待复核BG 178-重叠约156张单独计: 50%高置信移出
  let bgReviewLeft = 0;
  for (let i = 0; i < 156; i++) {
    const mine = i < 78 ? 78 : 52;
    CI.state.summaries['simr' + i] = { tags:['BG'], manual:false, judge:{ s:[mine, mine-40, 0, 0, 0], review:1 } };
    if (CI.isSuspicious(mk('simr' + i, 'x'))) bgReviewLeft++;
  }
  console.log(`suspicious sim: v71口径 ${v71} -> v83口径约 ${v83 + bgReviewLeft} (非BG剩${v83} + 待复核BG剩${bgReviewLeft}) [分数分布为假设,非真机]`);
}
simSuspicious();
const prompt = CI.classifyPrompt(0);
console.log('prompt checks:', ['互斥概率','玩家未知不许五五开','自信:高/中/低','恋爱对象1个时多人群像≤10'].every(k => prompt.includes(k)) ? 'PASS' : 'FAIL');
process.exit(ok === cases.length ? 0 : 1);
