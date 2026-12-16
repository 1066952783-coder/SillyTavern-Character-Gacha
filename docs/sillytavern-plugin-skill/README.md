# SillyTavern 插件开发 Skill（给 AI 读的实战手册）

> 一份从真实项目里踩坑踩出来的 SillyTavern（酒馆）插件 / 酒馆助手脚本开发手册。
> 目标读者：**AI 编程助手**（其次是人类开发者）。
> 覆盖：抽卡类工具、数据统计/日报类工具、预设与推理格式化工具、阅读/美化主题的通用经验。

## AI 使用方式（先读这一段）

1. **动手前**：完整读 [`SKILL.md`](./SKILL.md)。它包含发布关卡、环境约束、UI 规则、流畅度规则、长任务与 AI 分类规则、更新与发布规则。
2. **遇到 bug**：先查 [`references/pitfalls.md`](./references/pitfalls.md) 的「症状 → 根因 → 修法 → 验证」表，多数酒馆插件 bug 都在表里出现过。
3. **做具体类型工具前**：读 [`references/project-lessons.md`](./references/project-lessons.md)，按工具类型（抽卡/收藏、数据统计/排行、预设/推理、阅读主题）对照经验。
4. **发布前**：逐项过 [`references/checklists.md`](./references/checklists.md)，每一项都要有实际验证结果，不能凭感觉打勾。
5. **起新项目**：参考 [`templates/`](./templates/) 里的 manifest 示例与 mock 测试骨架。

## 核心原则（TL;DR）

- **流畅是发布条件，不是优化项。** 卡顿、闪屏、发热没解决，就删臃肿功能和重特效，先保流畅。
- **永远有可见的退出键。** 崩溃、卡死、报错时用户也能关掉，绝不把用户困在界面里。
- **全部做完、全部测通再推送。** 半成品先推是最伤信任的习惯。
- **插件版和脚本版二选一，绝不双开。** 双开是面板打架、版本回退、按钮没反应的头号来源。
- **长任务必须可见。** 进度、日志、剩余量、停止按钮，固定在触发它的按钮下方。
- **真机确认才算修好。** mock 全过 ≠ 修好；没在真机验证就明说未验证。
- **分享版必须空白干净。** 不含任何个人数据、记录、设置、API 地址/模型/key。

## 目录

| 文件 | 内容 |
|---|---|
| [`SKILL.md`](./SKILL.md) | 主手册：发布关卡、环境、UI、流畅度、分类、更新发布、社区文案 |
| [`references/pitfalls.md`](./references/pitfalls.md) | 踩坑表：症状 → 根因 → 修法 → 验证方法 |
| [`references/project-lessons.md`](./references/project-lessons.md) | 按项目类型整理的实战经验 |
| [`references/checklists.md`](./references/checklists.md) | 发布前 / 新项目 / 修 bug 三份自检清单 |
| [`templates/manifest.example.json`](./templates/manifest.example.json) | SillyTavern 扩展 manifest 示例 |
| [`templates/mock-test-skeleton.md`](./templates/mock-test-skeleton.md) | 本地 mock 测试骨架说明 |

## 适用环境假设

- SillyTavern 本体 + 酒馆助手（Tavern Helper / JS-Slash-Runner）生态。
- 重点照顾 **Android WebView / 移动外壳**：性能、层级、滚动行为都和桌面浏览器不同，很多坑只在真机出现。
- 用户装了很多悬浮插件和美化，宿主 DOM 会被其他插件改动（克隆、捕获、重排），代码必须对此有防御。

## 维护约定

- 新踩的坑按「症状 → 根因 → 修法 → 验证」格式补进 `references/pitfalls.md`。
- 规则变化先改 `SKILL.md`，再同步清单。
- 本仓库不存放任何个人数据、账号信息、API key 或私人项目内容。
