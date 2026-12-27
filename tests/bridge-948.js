/* v8.5.48 桥接回归：46 升不上 47 的根源是 46 把本体误认成跳板。
   46 的验法（backups/v8.5.46/index.js hotUpdate193 / hotUpgrade851 / applyVersionEntry）：
   下载代码里出现跳板标记字样 -> 拿 entry.sha256（跳板指纹）验；
   不出现 -> 拿 entry.codeSha256（本体指纹）验。本体自己带标记字样时永远对不上。
   本测试按 46 的验法模拟，断言 48 本体选中的指纹 = 本体实际 sha256，46 能升。 */
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const root = path.join(__dirname, '..');
const index = fs.readFileSync(path.join(root, 'index.js'), 'utf8');
const shim = fs.readFileSync(path.join(root, 'gacha-main.js'), 'utf8');
const manifest = JSON.parse(fs.readFileSync(path.join(root, 'manifest.json'), 'utf8'));
const versions = JSON.parse(fs.readFileSync(path.join(root, 'versions.json'), 'utf8'));
const sha = (s) => crypto.createHash('sha256').update(s, 'utf8').digest('hex');
let p = 0, f = 0;
const ok = (n, c, x) => { console.log((c ? 'PASS ' : 'FAIL ') + n + (x ? ' | ' + x : '')); c ? p++ : f++; };

const MARKER = '__gacha' + 'Shim911';
ok('本体不带跳板标记字样', !index.includes(MARKER));
ok('跳板带标记字样', shim.includes(MARKER));
ok('当前版8.5.48', (index.match(/VERSION\s*=\s*'([0-9.]+)'/) || [])[1] === '8.5.48');
ok('stable仍8.5.39/beta字段仅最后救援送达48', versions.stable === '8.5.39' && versions.beta === '8.5.48');
ok('代码内测试版通道已删', index.includes('测试版通道已删,只留稳定版'));

// 46 的验法模拟：entry 来自 versions history 首条
const entry = versions.history[0];
const chosen46 = index.indexOf(MARKER) > -1 ? entry.sha256 : (entry.codeSha256 || entry.sha256);
ok('46验法选中本体指纹', chosen46 === entry.codeSha256, chosen46.slice(0, 12));
ok('46验本体通过（指纹对齐）', sha(index) === chosen46, sha(index).slice(0, 12) + ' vs ' + chosen46.slice(0, 12));
// 46 mirror 路径：manifest.sha256 是跳板指纹，46 误认时拿它验本体必拒；48 无标记改拿 codeSha256
ok('manifest双指纹对齐', manifest.codeSha256 === sha(index) && manifest.sha256 === sha(shim));
ok('跳板内嵌本体指纹对齐', (shim.match(/CODE_SHA911\s*=\s*'([0-9a-f]{64})'/i) || [])[1] === sha(index));
// 48 新识别法：看文件头，跳板认得出、本体不误认
const isShim48 = (code) => String(code).slice(0, 3000).indexOf('CODE_SHA' + '911') > -1;
ok('48识别法认跳板', isShim48(shim) === true);
ok('48识别法不误认本体', isShim48(index) === false);
// 对照组：47 本体带标记，46 验法必拒（证明根源）
const idx47 = fs.readFileSync(path.join(root, 'backups/v8.5.47/index.js'), 'utf8');
const entry47 = versions.history.find((h) => h.version === '8.5.47');
if (entry47) {
  const chosen47 = idx47.indexOf(MARKER) > -1 ? entry47.sha256 : entry47.codeSha256;
  ok('对照47被46误拒（根源复现）', sha(idx47) !== chosen47 && sha(idx47) === entry47.codeSha256);
}
console.log(`\nbridge-948: ${p} PASS ${f} FAIL`);
process.exit(f ? 1 : 0);
