# Krittof Fork 集中管理说明

本文件集中管理 `awesome-creator-kit` 清单中所有已验证的 `Krittof` Fork 仓库，避免在 GitHub 个人主页逐个翻找。

## 管理原则

- **保留原 Fork，不删除远端仓库**：各 Fork 保留固定 commit 作为已验证快照；`awesome-creator-kit` 作为唯一总索引与入口。
- **不盲目追新**：上游更新不会自动同步到锁定链接；若要升级，先在上游核对新 commit 的差异与许可证变化，本地沙箱复测通过后再更新本表 `pinnedCommit`。
- **不做未经说明的 push**：Fork 默认与核验时的上游 commit 保持一致，不 force-push，不在远端开启 GitHub Pages。

## 当前 Fork 一览

| 条目 | 上游仓库 | Fork 仓库 | 锁定 Commit（点击浏览该版本） | 验证 | 许可证 | 核验摘要 |
|---|---|---|---|---|---|---|
| `dsh-image-gen` | [shanliuling/dsh-image-gen](https://github.com/shanliuling/dsh-image-gen) | [Krittof/dsh-image-gen](https://github.com/Krittof/dsh-image-gen) | [`3d734c39a3e8`](https://github.com/Krittof/dsh-image-gen/tree/3d734c39a3e88a3715551d6278a3b5c562ba7a09) | L2 | Apache-2.0 | 已验证 Krittof/dsh-image-gen 提交 SHA、Apache-2.0 许可与 388 文件静态安全扫描（0 IoC）；隔离构建与 124 个测试文件（1772 … |
| `mcp-image` | [shinpr/mcp-image](https://github.com/shinpr/mcp-image) | [Krittof/mcp-image](https://github.com/Krittof/mcp-image) | [`d42edd0ff861`](https://github.com/Krittof/mcp-image/tree/d42edd0ff86192fd5d0706f6472439d081b1d7cb) | L2 | MIT | 已核验 Krittof/mcp-image 提交 SHA 与 MIT 许可，静态安全扫描无高危项；隔离 pnpm 冻结构建与锁定包 npx -y mcp-image@0.21.0… |
| `nanobanana-mcp-server` | [zhongweili/nanobanana-mcp-server](https://github.com/zhongweili/nanobanana-mcp-server) | [Krittof/nanobanana-mcp-server](https://github.com/Krittof/nanobanana-mcp-server) | [`d75e3046dde5`](https://github.com/Krittof/nanobanana-mcp-server/tree/d75e3046dde58362fc33328036de806246f0aaed) | L2 | MIT | 已核验 Krittof/nanobanana-mcp-server 提交 SHA 与 MIT 许可，静态安全扫描无恶意 IoC；隔离 venv 与锁定 uvx ==0.7.1 均… |
| `seedream-mcp` | [tengmmvp/Seedream_MCP](https://github.com/tengmmvp/Seedream_MCP) | [Krittof/Seedream_MCP](https://github.com/Krittof/Seedream_MCP) | [`fb03e18849be`](https://github.com/Krittof/Seedream_MCP/tree/fb03e18849beacde0a558ec3d0c0b9bc141e2aa1) | L2 | MIT | 已核验 Krittof/Seedream_MCP 提交 SHA 与 MIT 许可，静态安全扫描无恶意 IoC；Fork 隔离 venv（5.0.0-alpha.2）与 PyPI … |
| `tscircuit-skill` | [tscircuit/skill](https://github.com/tscircuit/skill) | [Krittof/tscircuit-skill](https://github.com/Krittof/tscircuit-skill) | [`a3e7a6aa89c3`](https://github.com/Krittof/tscircuit-skill/tree/a3e7a6aa89c3521c1ac1fd0f32230f03e4bba95b) | L3 | MIT | 合并核验 Krittof/tscircuit-skill（MIT，commit a3e7a6aa...）技能落盘与 tscircuit 生态实跑：纯离线零外网产出 NE555 闪… |
| `kicad-mcp-server` | [mixelpixx/KiCAD-MCP-Server](https://github.com/mixelpixx/KiCAD-MCP-Server) | [Krittof/KiCAD-MCP-Server](https://github.com/Krittof/KiCAD-MCP-Server) | [`069e08bf48f4`](https://github.com/Krittof/KiCAD-MCP-Server/tree/069e08bf48f44dc8ff648841eb76273d059b7e5d) | L2 | MIT | 已核验 Krittof/KiCAD-MCP-Server stable 分支（v2.10.0，069e08bf）SHA 与 MIT 许可；隔离 npm ci --ignore-s… |
| `kicad-happy` | [aklofas/kicad-happy](https://github.com/aklofas/kicad-happy) | [Krittof/kicad-happy](https://github.com/Krittof/kicad-happy) | [`84dd153ff6bb`](https://github.com/Krittof/kicad-happy/tree/84dd153ff6bb4f9489d8d2d1876bdc94b338bda1) | L2 | MIT | 11 个 SKILL.md 规范与静态安全扫描全通过；使用 python -B -I 离线运行 analyze_schematic.py 与 analyze_pcb.py 解析真… |
| `easyeda-agent` | [zhoushoujianwork/easyeda-agent](https://github.com/zhoushoujianwork/easyeda-agent) | [Krittof/easyeda-agent](https://github.com/Krittof/easyeda-agent) | [`add9e801a335`](https://github.com/Krittof/easyeda-agent/tree/add9e801a3351d8d56f85c3bb6a3749bca8f22c3) | L2 | MIT（含 extension/src… | 核实未发布 npm（private: true）；mcp/ 在隔离环境通过 npm ci --ignore-scripts 与 12/12 单元测试；在隔离无密钥环境中完成双场景… |
| `diagram-design` | [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) | [Krittof/diagram-design](https://github.com/Krittof/diagram-design) | [`aadb0331b392`](https://github.com/Krittof/diagram-design/tree/aadb0331b392a43329d6bae45f5976e22a519a24) | L3 | MIT | Skill 规范 + 几何校验脚本 + 本地 SVG 渲染，非扩散模型生图。已核验 Krittof/diagram-design 提交 SHA 与 MIT 许可；按 SKILL.… |

## 如何更新或新增锚点

1. 在本地 MakerKit 项目的目录源中维护对应条目的 `links.upstream`、`links.fork`、`verification.pinnedCommit`、`verification.forkVerified: true`。
2. 重新构建并核验目录数据后，运行：

```bash
python tools/build_list_repo.py
python tools/build_list_repo.py --push
```

`--push` 会先在专用本地克隆目录同步远端 `main` 最新提交，再覆盖生成 README.md / FORKS.md / guides/ / catalog.json 并以普通 fast-forward 提交推送（不做 force-push）。
