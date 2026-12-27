// 版本清单一致性检查（零依赖）：manifest / versions.json / versions-archive.json / 三份 JS
// 通道口径：stable=稳定版，beta=测试版（发布前与 stable 同号，待定说明写 nextBeta/channelNote，
// beta 字段本身必须是数字版本号，否则旧版更新检测会拒收清单或误报有新版）。
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const readJson = (name) => JSON.parse(readFileSync(join(root, name), 'utf8'));
let pass = 0, fail = 0;
const ok = (cond, name) => { cond ? pass++ : fail++; console.log((cond ? 'PASS ' : 'FAIL ') + name); };
const verRe = /^\d+\.\d+\.\d+$/;
const cmp = (a, b) => { // 归档里有四段版本号（如 8.3.188.1），按全部段比较
  const x = String(a).split('.').map(Number), y = String(b).split('.').map(Number);
  for (let i = 0; i < Math.max(x.length, y.length); i++) {
    if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) - (y[i] || 0);
  }
  return 0;
};

const manifest = readJson('manifest.json');
const pkg = readJson('package.json');
const versions = readJson('versions.json');
const archive = readJson('versions-archive.json');
const hist = versions.history || [];
const archHist = archive.history || [];

ok(verRe.test(manifest.version), 'manifest.version 是数字版本号 ' + manifest.version);
ok(pkg.version === manifest.version, 'package.json version 与 manifest 一致（升版时同步改）');
for (const ch of ['stable', 'beta', 'legacy']) {
  ok(verRe.test(versions[ch] || ''), `versions.${ch} 是数字版本号 ${versions[ch]}`);
}
ok(cmp(versions.beta, versions.stable) >= 0, 'beta 不低于 stable');
ok(cmp(versions.legacy, versions.stable) <= 0, 'legacy 不高于 stable');
ok(Array.isArray(hist) && hist.length > 0, 'versions.history 非空');
ok(hist[0] && hist[0].version === manifest.version, 'history 首条 = manifest 最新版 ' + manifest.version);
ok(hist.some((h) => h.version === versions.stable), 'stable 条目保留在 history（归档不移走稳定版）');
ok(hist.some((h) => h.version === versions.beta), 'beta 条目在 history（测试版发布时先加条目再改 beta）');
ok(hist.every((h, i) => i === 0 || cmp(hist[i - 1].version, h.version) > 0), 'history 按版本降序无重复');
// 最近 20 条；超出部分只允许是钉住的 stable/legacy 条目（稳定版掉出最近 20 时保留）
const extra = hist.slice(20);
ok(extra.every((h) => h.version === versions.stable || h.version === versions.legacy),
  `history 最近20条（现 ${hist.length} 条，超出须为 stable/legacy 钉住条目）`);
ok(hist.every((h) => h.version && h.ref && h.date), 'history 每条有 version/ref/date');

ok(Array.isArray(archHist) && archHist.length > 0, `versions-archive.json 有归档条目（${archHist.length} 条）`);
const histVers = new Set(hist.map((h) => h.version));
ok(archHist.every((h) => h.version && h.ref && !histVers.has(h.version)), '归档条目与 history 不重叠且有 version/ref');
ok(archHist.every((h, i) => i === 0 || cmp(archHist[i - 1].version, h.version) > 0), '归档按版本降序无重复');
ok(archHist.every((h) => cmp(h.version, hist[0].version) < 0), '归档条目都旧于最新版');
ok(!archHist.some((h) => h.version === versions.stable), 'stable 条目不在归档里（只在 versions.json）');

const shaRe = /^[0-9a-f]{64}$/i;
ok(shaRe.test(manifest.sha256 || ''), 'manifest.sha256 格式正确');
ok(hist[0] && hist[0].sha256 === manifest.sha256, 'history 首条 sha256 与 manifest 一致');
const hashes = {};
for (const name of ['index.js', 'gacha-main.js', 'gacha-v3.js']) {
  const code = readFileSync(join(root, name));
  hashes[name] = createHash('sha256').update(code).digest('hex');
  const m = code.toString('utf8').match(/var VERSION='([0-9.]+)'/);
  ok(m && m[1] === manifest.version, `${name} VERSION 与 manifest 一致`);
}
ok(hashes['index.js'] === hashes['gacha-main.js'] && hashes['index.js'] === hashes['gacha-v3.js'],
  '三份 JS 内容一致（index/gacha-main/gacha-v3 同步）');
ok(hashes['index.js'] === String(manifest.sha256).toLowerCase(),
  'JS 实际 sha256 与 manifest/versions 指纹一致（改代码升版时同步更新指纹）');

console.log(`check-versions: ${pass} PASS / ${fail} FAIL`);
process.exit(fail ? 1 : 0);
