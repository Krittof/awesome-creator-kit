# 源码快照集中管理说明（FORKS.md）

**你只需要维护当前这一个仓库。** 原先分散的 9 个已验证源码项目，已经全部按能力分类收纳进本仓库的 `packages/<分类ID>/<项目目录>/` 子目录中（纯源码快照，保留各项目原始 LICENSE），不再需要逐个仓库去管。

- **怎么翻阅**：直接按下面分类表点进目录浏览源码；机器可读标签清单见 [SOURCES.json](SOURCES.json) 与 [packages/README.md](packages/README.md)。
- **怎么溯源**：每个子目录都是当初已验证锁定 commit 的代码快照；要查看上游提交历史、Issues 或更新情况，点下表的上游链接即可。
- **如何更新某个子项目**：修改源快照并同步 `catalog/catalog.json` 后运行 `python tools/build_list_repo.py --push` 一键生成提交（普通 fast-forward，不 force-push）。

## 分类索引与来源对照

### AI 画图（`image`）

| 目录（点入浏览） | 项目名 | 形态 | 许可证 | 原始锁定 Commit（上游对应版本） | 验证等级 |
|---|---|---|---|---|---|
| [`packages/image/dsh-image-gen`](packages/image/dsh-image-gen/) | dsh-image-gen（DSH 原生多模型画图插件） | 插件 | Apache-2.0 | [`3d734c39a3e8`](https://github.com/shanliuling/dsh-image-gen/tree/3d734c39a3e88a3715551d6278a3b5c562ba7a09) | L2 |
| [`packages/image/mcp-image`](packages/image/mcp-image/) | mcp-image（多后端跨端生图 MCP） | MCP | MIT | [`d42edd0ff861`](https://github.com/shinpr/mcp-image/tree/d42edd0ff86192fd5d0706f6472439d081b1d7cb) | L2 |
| [`packages/image/nanobanana-mcp-server`](packages/image/nanobanana-mcp-server/) | nanobanana-mcp-server（Gemini 生图 + 费用护栏） | MCP | MIT | [`d75e3046dde5`](https://github.com/zhongweili/nanobanana-mcp-server/tree/d75e3046dde58362fc33328036de806246f0aaed) | L2 |
| [`packages/image/seedream-mcp`](packages/image/seedream-mcp/) | Seedream_MCP（火山方舟豆包生图 MCP） | MCP | MIT | [`fb03e18849be`](https://github.com/tengmmvp/Seedream_MCP/tree/fb03e18849beacde0a558ec3d0c0b9bc141e2aa1) | L2 |

### 专业电路（`circuit`）

| 目录（点入浏览） | 项目名 | 形态 | 许可证 | 原始锁定 Commit（上游对应版本） | 验证等级 |
|---|---|---|---|---|---|
| [`packages/circuit/tscircuit`](packages/circuit/tscircuit/) | tscircuit + 官方 Skill（TypeScript 电路即代码） | Skill | MIT | [`a3e7a6aa89c3`](https://github.com/tscircuit/skill/tree/a3e7a6aa89c3521c1ac1fd0f32230f03e4bba95b) | L3 |
| [`packages/circuit/kicad-mcp-server`](packages/circuit/kicad-mcp-server/) | KiCAD-MCP-Server（stable 稳定快照 · 开源 KiCad MCP） | MCP | MIT | [`069e08bf48f4`](https://github.com/mixelpixx/KiCAD-MCP-Server/tree/069e08bf48f44dc8ff648841eb76273d059b7e5d) | L2 |
| [`packages/circuit/kicad-happy`](packages/circuit/kicad-happy/) | kicad-happy（KiCad 审稿 / SPICE / EMC / 查料技能包） | Skill | MIT | [`84dd153ff6bb`](https://github.com/aklofas/kicad-happy/tree/84dd153ff6bb4f9489d8d2d1876bdc94b338bda1) | L2 |
| [`packages/circuit/easyeda-agent`](packages/circuit/easyeda-agent/) | easyeda-agent（嘉立创 EDA 专业版开源自动化） | MCP | MIT（含 extension/src/bea… | [`add9e801a335`](https://github.com/zhoushoujianwork/easyeda-agent/tree/add9e801a3351d8d56f85c3bb6a3749bca8f22c3) | L2 |

### 通用效率（`general`）

| 目录（点入浏览） | 项目名 | 形态 | 许可证 | 原始锁定 Commit（上游对应版本） | 验证等级 |
|---|---|---|---|---|---|
| [`packages/general/diagram-design`](packages/general/diagram-design/) | diagram-design（出版级 SVG 架构图 Skill + 几何校验） | Skill | MIT | [`aadb0331b392`](https://github.com/cathrynlavery/diagram-design/tree/aadb0331b392a43329d6bae45f5976e22a519a24) | L3 |
