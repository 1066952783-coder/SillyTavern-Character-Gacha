// 版本清单一致性检查（零依赖）：manifest / versions.json / versions-archive.json /
// index.js 本体 / gacha-main.js+gacha-v3.js 跳板 / release-state.json
// 阶段1布局（v8.5.41 起）：本体只有 index.js 一份；gacha-main/gacha-v3 是向后兼容跳板
// （旧版更新/脚本版/救援拉跳板，跳板验版本+指纹再拉本体）。
// 双指纹：sha256=跳板指纹（旧版拉 gacha-main 后拿它验），codeSha256=本体指纹。
// 通道口径：stable=稳定版（ref 钉住发布 commit，绝不指向 main 上的测试版），beta=测试版。
// 发布中（publishing 标记在）：只验「公告最后」不变式——beta/history 首条不许先公告未传完的版本，
// 其余一致性等完成态再验（分段提交中间状态 CI 不误红，但半成品绝不能被公告）。
import { readFileSync, existsSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const readJson = (name) => JSON.parse(readFileSync(join(root, name), 'utf8'));
let pass = 0, fail = 0;
const ok = (cond, name) => { cond ? pass++ : fail++; console.log((cond ? 'PASS ' : 'FAIL ') + name); };
const verRe = /^\d+\.\d+\.\d+$/;
const shaRe = /^[0-9a-f]{64}$/i;
const cmp = (a, b) => {
  const x = String(a).split('.').map(Number), y = String(b).split('.').map(Number);
  for (let i = 0; i < Math.max(x.length, y.length); i++) {
    if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) - (y[i] || 0);
  }
  return 0;
};
const hashOf = (name) => createHash('sha256').update(readFileSync(join(root, name))).digest('hex');
const versionOf = (name) => {
  const m = readFileSync(join(root, name), 'utf8').match(/VERSION\s*=\s*'([0-9.]+)'/);
  return m && m[1];
};

const manifest = readJson('manifest.json');
const pkg = readJson('package.json');
const versions = readJson('versions.json');
const archive = readJson('versions-archive.json');
const releaseState = existsSync(join(root, 'release-state.json')) ? readJson('release-state.json') : null;
const hist = versions.history || [];
const archHist = archive.history || [];
const publishing = versions.publishing || (releaseState && releaseState.state === 'publishing' ? releaseState : null);

ok(verRe.test(manifest.version), 'manifest.version 是数字版本号 ' + manifest.version);
ok(pkg.version === manifest.version, 'package.json version 与 manifest 一致（升版时跑 scripts/release.mjs 同步）');
for (const ch of ['stable', 'beta', 'legacy']) {
  ok(verRe.test(versions[ch] || ''), `versions.${ch} 是数字版本号 ${versions[ch]}`);
}
ok(cmp(versions.beta, versions.stable) >= 0, 'beta 不低于 stable');
ok(cmp(versions.legacy, versions.stable) <= 0, 'legacy 不高于 stable');
ok(Array.isArray(hist) && hist.length > 0, 'versions.history 非空');
ok(hist.every((h, i) => i === 0 || cmp(hist[i - 1].version, h.version) > 0), 'history 按版本降序无重复');
const extra = hist.slice(20);
ok(extra.every((h) => h.version === versions.stable || h.version === versions.legacy),
  `history 最近20条（现 ${hist.length} 条，超出须为 stable/legacy 钉住条目）`);
ok(hist.every((h) => h.version && h.ref && h.date), 'history 每条有 version/ref/date');
ok(hist.some((h) => h.version === versions.stable), 'stable 条目保留在 history（归档不移走稳定版）');
const stableEntry = hist.find((h) => h.version === versions.stable);
ok(!stableEntry || cmp(versions.beta, versions.stable) <= 0 || stableEntry.ref !== 'main',
  'stable 条目 ref 钉住发布 commit（beta 更新时稳定版绝不指向 main 测试版）');

ok(Array.isArray(archHist) && archHist.length > 0, `versions-archive.json 有归档条目（${archHist.length} 条）`);
const histVers = new Set(hist.map((h) => h.version));
ok(archHist.every((h) => h.version && h.ref && !histVers.has(h.version)), '归档条目与 history 不重叠且有 version/ref');
ok(archHist.every((h, i) => i === 0 || cmp(archHist[i - 1].version, h.version) > 0), '归档按版本降序无重复');
ok(!archHist.some((h) => h.version === versions.stable), 'stable 条目不在归档里（只在 versions.json）');

if (publishing && publishing.version) {
  console.log(`NOTE 发布中 v${publishing.version}（未完成标记在）：只验公告最后不变式，完成态一致性待标记清除后验`);
  ok(cmp(publishing.version, versions.beta) > 0, `发布中版本 v${publishing.version} 尚未公告为 beta（现 beta ${versions.beta}）`);
  ok(!hist[0] || hist[0].version !== publishing.version, 'history 首条尚未公告发布中版本');
  ok(manifest.version !== publishing.version || versionOf('index.js') === publishing.version,
    'manifest 若已升版，本体 index.js 必须已是该版（不许清单先行）');
  ok(releaseState && releaseState.state === 'publishing', 'release-state.json 标记 publishing');
} else {
  ok(!versions.publishing, 'versions 无未完成标记（完成态）');
  ok(releaseState && releaseState.state === 'complete', 'release-state.json 标记 complete');
  ok(hist[0] && hist[0].version === manifest.version, 'history 首条 = manifest 最新版 ' + manifest.version);
  ok(hist.some((h) => h.version === versions.beta), 'beta 条目在 history');
  ok(archHist.every((h) => cmp(h.version, hist[0].version) < 0), '归档条目都旧于最新版');

  const indexHash = hashOf('index.js');
  const mainHash = hashOf('gacha-main.js');
  const v3Hash = hashOf('gacha-v3.js');
  const indexCode = readFileSync(join(root, 'index.js'), 'utf8');
  const shimCode = readFileSync(join(root, 'gacha-main.js'), 'utf8');
  ok(versionOf('index.js') === manifest.version, 'index.js VERSION 与 manifest 一致');
  ok(indexCode.length >= 1000000, `index.js 是完整本体（${indexCode.length} 字符）`);
  ok(mainHash === v3Hash, 'gacha-main.js 与 gacha-v3.js 是同一份跳板');
  ok(mainHash !== indexHash, '跳板不是本体拷贝（三份拷贝已变一份+跳板）');
  ok(versionOf('gacha-main.js') === manifest.version, '跳板 VERSION 与 manifest 一致（旧版靠它判新旧）');
  ok(shimCode.includes('__gachaShim911'), '跳板带 __gachaShim911 标记（新版校验认标记不按大小拒）');
  ok(!indexCode.includes('__gachaShim911'), '本体不带跳板标记字样（46误认本体为跳板拿错指纹全线拒绝，桥接防复发）');
  ok(shimCode.length >= 1000000, `跳板 >=1000000 字符（旧版热更新大小校验，含兼容填充，现 ${shimCode.length}）`);
  const embedded = shimCode.match(/CODE_SHA911\s*=\s*'([0-9a-f]{64})'/i);
  ok(embedded && embedded[1].toLowerCase() === indexHash, '跳板内嵌本体指纹 = index.js 实际 sha256（改本体必须重跑 release.mjs）');

  ok(shaRe.test(manifest.sha256 || '') && manifest.sha256.toLowerCase() === mainHash,
    'manifest.sha256 = 跳板指纹（旧版验跳板）');
  ok(shaRe.test(manifest.codeSha256 || '') && manifest.codeSha256.toLowerCase() === indexHash,
    'manifest.codeSha256 = 本体指纹');
  ok(hist[0] && hist[0].sha256 === manifest.sha256 && hist[0].codeSha256 === manifest.codeSha256,
    'history 首条双指纹与 manifest 一致');
  ok(releaseState && releaseState.version === manifest.version
    && releaseState.codeSha256 === indexHash && releaseState.shimSha256 === mainHash,
    'release-state 版本与双指纹对齐');
  ok(manifest.js === 'index.js', 'manifest.js 指向本体 index.js（酒馆插件入口）');
}

console.log(`check-versions: ${pass} PASS / ${fail} FAIL`);
process.exit(fail ? 1 : 0);
