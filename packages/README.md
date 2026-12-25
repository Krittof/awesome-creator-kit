# 整合源码包目录（packages/）

本目录把原先分散的 9 个已验证开源项目，按**能力分类子目录**收纳为纯源码快照（不含 `.git` 历史与构建缓存）。每个项目的原始 LICENSE 文件保留在其各自目录内；上游来源、锁定 commit、三端兼容级别与验证等级统一记录在根目录 [../SOURCES.json](../SOURCES.json)。

## 标记说明

- **三端兼容**：`原生` 客户端原生支持 · `可配` 给配置即可接入 · `适配` 需手动改配置/额外软件 · `待测` 未实测 · `—` 不支持该客户端
- **验证等级**：`L0` 链接核验 → `L1` 源码审查 → `L2` 隔离构建/协议握手 → `L3` 真实本机产物生成
- **目录规则**：`packages/<分类ID>/<项目目录名>/`（分类 ID 与网站、清单 JSON 中的 `category` 完全一致）

## AI 画图（`image`，4 项）

| 目录（点入浏览源码） | 项目名 | 形态 | 三端支持（DSH/Qoder/WB） | 验证 | 许可证 | 原始锁定 Commit |
|---|---|---|---|---|---|---|
| [`packages/image/dsh-image-gen`](image/dsh-image-gen/) | dsh-image-gen（DSH 原生多模型画图插件） | 插件 | 原生 · — · — | `L2` | Apache-2.0 | `3d734c39a3e8` |
| [`packages/image/mcp-image`](image/mcp-image/) | mcp-image（多后端跨端生图 MCP） | MCP | 可配 · 可配 · 可配 | `L2` | MIT | `d42edd0ff861` |
| [`packages/image/nanobanana-mcp-server`](image/nanobanana-mcp-server/) | nanobanana-mcp-server（Gemini 生图 + 费用护栏） | MCP | 可配 · 可配 · 可配 | `L2` | MIT | `d75e3046dde5` |
| [`packages/image/seedream-mcp`](image/seedream-mcp/) | Seedream_MCP（火山方舟豆包生图 MCP） | MCP | 可配 · 可配 · 可配 | `L2` | MIT | `fb03e18849be` |
> 说明：dsh-image-gen（DSH 原生多模型画图插件） 的 `packages/image/dsh-image-gen/src/subscription/vendors/antigravity.ts` 第 33–34 行上游内置 OAuth 常量字面量为通过 GitHub 推送保护已替换为占位字符串，其余文件与锁定 commit 原字节一致；完整原文见[上游对应文件](https://github.com/shanliuling/dsh-image-gen/blob/3d734c39a3e88a3715551d6278a3b5c562ba7a09/src/subscription/vendors/antigravity.ts)。

## 专业电路（`circuit`，4 项）

| 目录（点入浏览源码） | 项目名 | 形态 | 三端支持（DSH/Qoder/WB） | 验证 | 许可证 | 原始锁定 Commit |
|---|---|---|---|---|---|---|
| [`packages/circuit/tscircuit-skill`](circuit/tscircuit-skill/) | tscircuit + 官方 Skill（TypeScript 电路即代码） | Skill | 可配 · 可配 · 可配 | `L3` | MIT | `a3e7a6aa89c3` |
| [`packages/circuit/kicad-mcp-server`](circuit/kicad-mcp-server/) | KiCAD-MCP-Server（stable 稳定快照 · 开源 KiCad MCP） | MCP | 可配 · 可配 · 可配 | `L2` | MIT | `069e08bf48f4` |
| [`packages/circuit/kicad-happy`](circuit/kicad-happy/) | kicad-happy（KiCad 审稿 / SPICE / EMC / 查料技能包） | Skill | 可配 · 可配 · 可配 | `L2` | MIT | `84dd153ff6bb` |
| [`packages/circuit/easyeda-agent`](circuit/easyeda-agent/) | easyeda-agent（嘉立创 EDA 专业版开源自动化） | MCP | 适配 · 适配 · 适配 | `L2` | MIT（含 extension/src/beautif… | `add9e801a335` |

## 通用效率（`general`，1 项）

| 目录（点入浏览源码） | 项目名 | 形态 | 三端支持（DSH/Qoder/WB） | 验证 | 许可证 | 原始锁定 Commit |
|---|---|---|---|---|---|---|
| [`packages/general/diagram-design`](general/diagram-design/) | diagram-design（出版级 SVG 架构图 Skill + 几何校验） | Skill | 可配 · 可配 · 可配 | `L3` | MIT | `aadb0331b392` |
