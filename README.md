# Awesome Creator Kit · 造物插件与 Skill 清单

> 面向 **DSH（DeepSeek Harness）**、**Qoder**、**WorkBuddy** 三类客户端的画图、视频生成、专业电路、个人高效、桌面操控、线描线稿等能力精选清单。社区非官方整理，持续核验更新。

- **精选条目**：66 项（分布于 7 个能力分类）
- **验证分级**：L3 实机产物 17 · L2 隔离协议/构建验证 16（L2+L3 合计 **33** 项）· L1 源码/Schema 核验 22 · L0 链接/索引核验 11
- **整合源码锚点**：9 个已验证项目源码已收纳在本仓库 `packages/` 目录（详见 [FORKS.md](FORKS.md)）
- **外链核验**：— / — 可达（截至 2026-12-25）
- **验证候选池**：覆盖 AI 画图、线描线稿、视频生成、专业电路、桌面操控、个人高效与通用效率 7 个方向；在前期 135 个公开仓库去重候选基础上，新增扩展批次 26 个去重公开候选目标（另筛除重复或不合规项）

**这个仓库和 Krittof 名下的那批 Fork 是什么关系？** 日常翻阅、搜索、拿安装链接，你只需要收藏当前这一个清单仓库。其他 `Krittof` Fork 是把第三方上游代码固定到某个已验证 commit 的快照存档，作用是防止上游改动后链接内容对不上；平时不需要逐个进入它们管理。

## 为什么做这个清单

- **只给链接与证据，不托管来路不明的安装包**：优先官方仓库、官方文档与已锁定 commit 的 Fork。
- **三端机制分开写**：DSH 的插件/Cordis patch、Qoder 的 Skill/MCP/Deeplink、WorkBuddy 桌面的 `mcp.json` / 技能目录并不通用，本清单逐项标明兼容方式与已知坑。
- **验证等级不吹牛**：`L0` 链接/索引核实 → `L1` 源码或 Schema 审查 → `L2` 沙箱构建/离线测试/MCP 握手 → `L3` 真实本机产物生成。未真实调用付费 API 的项目绝不标 L3 生成成功。
- **下载与媒体不占网站带宽**：工具/插件/Skill 下载直连上游官方仓库或包源，安全安装器通过 GitHub Releases 附件直接下载，清单配图与演示视频通过 jsDelivr CDN 加载；静态分享页本身只输出轻量 HTML/CSS/JSON。

## 目录

- [按客户端快速上手](#按客户端快速上手)
- [精选预设组合](#精选预设组合)
- [按能力分类浏览](#按能力分类浏览)
  - [AI 画图](#ai-画图)
  - [线描线稿](#线描线稿)
  - [视频生成](#视频生成)
  - [专业电路](#专业电路)
  - [桌面操控](#桌面操控)
  - [个人高效](#个人高效)
  - [通用效率](#通用效率)
- [整合源码包与上游锚点](#整合源码包与上游锚点)
- [外部高质量清单导航](#外部高质量清单导航)
- [延伸工具箱：AI 自动化运维与托管](#延伸工具箱ai-自动化运维与托管)
- [安全与使用须知](#安全与使用须知)
- [FORKS.md：源码整合管理说明](FORKS.md)

## 按客户端快速上手

| 客户端 | 原生 + 可直接配置条目数 | 推荐优先查看 | 配置入口说明 |
|---|---|---|---|
| **DSH · DeepSeek Harness** | 38 项 | [阿里云百炼官方 CLI（bailian-cli / bl）](https://github.com/modelstudioai/cli)、[dsh-image-gen（DSH 原生多模型画图插件）](https://github.com/shanliuling/dsh-image-gen)、[mcp-image（多后端跨端生图 MCP）](https://github.com/shinpr/mcp-image)、[Remotion 官方 Agent Skills（程序化视频）](https://github.com/remotion-dev/skills)、[MiniMax 官方 MCP（海螺视频 + 图像 + 语音）](https://github.com/MiniMax-AI/MiniMax-MCP) | 原生插件 `dsh plugin add`；Skill 放 `.dsh/skills`；MCP 合并 profile `cordis.patch.yml`（区分 0.2.x 与 0.3.x） |
| **Qoder（CLI / IDE）** | 43 项 | [Qoder 内置 ImageGen](https://docs.qoder.com/zh/release-notes/qoder-cli)、[阿里云百炼官方 CLI（bailian-cli / bl）](https://github.com/modelstudioai/cli)、[mcp-image（多后端跨端生图 MCP）](https://github.com/shinpr/mcp-image)、[Remotion 官方 Agent Skills（程序化视频）](https://github.com/remotion-dev/skills)、[MiniMax 官方 MCP（海螺视频 + 图像 + 语音）](https://github.com/MiniMax-AI/MiniMax-MCP) | Skill 放 `.qoder/skills` 或 `.agents/skills`；MCP 写 `mcpServers` 或使用 IDE 官方 Deeplink 弹窗确认 |
| **WorkBuddy（桌面为主）** | 43 项 | [阿里云百炼官方 CLI（bailian-cli / bl）](https://github.com/modelstudioai/cli)、[mcp-image（多后端跨端生图 MCP）](https://github.com/shinpr/mcp-image)、[Remotion 官方 Agent Skills（程序化视频）](https://github.com/remotion-dev/skills)、[MiniMax 官方 MCP（海螺视频 + 图像 + 语音）](https://github.com/MiniMax-AI/MiniMax-MCP)、[tscircuit + 官方 Skill（TypeScript 电路即代码）](https://github.com/tscircuit/skill) | 桌面端读写 `~/.workbuddy/mcp.json`（不带点）与 `~/.workbuddy/skills`；内置生图可直接用宿主工具 |

配套深度手册（本仓库内直接阅读）：[三端配置与兼容指南](guides/配置方案与三端兼容指南.md) · [AI 自动化托管调研与选型](guides/AI自动化托管调研与选型.md)

## 精选预设组合

### 预设：国内三端省心起步

- **适合场景**：国内网络直连，覆盖画图、视频与日常架构图，兼顾宿主内置与官方跨端方案（客户端自带的内置生图可直接使用，不纳入跨端 MCP 自动勾选）
- **成本前提**：宿主机带基础额度 + 百炼/火山方舟/MiniMax 按量计费（中国站账号）
- **上手难度与工作量**：低–中：先用 --dry-run --and-activate=false 预览百炼配置；注意 bl 正式写入会在 headers 落盘明文 Key，勿提交 Git
- **包含项目**：[阿里云百炼官方 CLI（bailian-cli / bl）](https://github.com/modelstudioai/cli)、[Seedream_MCP（火山方舟豆包生图 MCP）](https://github.com/tengmmvp/Seedream_MCP)、[MiniMax 官方 MCP（海螺视频 + 图像 + 语音）](https://github.com/MiniMax-AI/MiniMax-MCP)、[next-ai-draw-io（可编辑 draw.io 架构与框图 MCP）](https://github.com/DayuanJiang/next-ai-draw-io)

### 预设：零 API Key 本地创作优先

- **适合场景**：尽量不花云端 API 费用：本地 GPU 生图 + Remotion 代码出片 + 本地电路/图表 + FFmpeg 剪辑
- **成本前提**：核心全部开源或本地免费（Remotion &gt;=4人公司需商业授权；ComfyUI 需自备独立 GPU）
- **上手难度与工作量**：中–高：纯脚本工具 5 分钟跑通，ComfyUI 需本地显卡与模型权重
- **包含项目**：[ComfyUI 官方本地 MCP（Comfy-Org/comfy-mcp）](https://github.com/Comfy-Org/comfy-mcp)、[Remotion 官方 Agent Skills（程序化视频）](https://github.com/remotion-dev/skills)、[ffmpeg-skill（本地音视频剪辑 / 字幕 / 转码，非文生视频）](https://github.com/kajisho5/ffmpeg-skill)、[Schemdraw（出版级 Python 矢量电路图）](https://github.com/cdelker/schemdraw)、[tscircuit + 官方 Skill（TypeScript 电路即代码）](https://github.com/tscircuit/skill)、[diagram-design（出版级 SVG 架构图 Skill + 几何校验）](https://github.com/cathrynlavery/diagram-design)

### 预设：专业电路工程闭环（拒绝 AI 画假电路）

- **适合场景**：可编辑原理图/PCB + kicad-cli 硬校验 + 纯 Python 审稿；附立创 EDA 路线可选
- **成本前提**：全部免费开源或免费桌面软件（无云端 API 费）
- **上手难度与工作量**：中–高：建议在 KiCad 栈与嘉立创 EasyEDA 栈之间按主力软件二选一或组合，先装 KiCad 10
- **包含项目**：[KiCad 10 官方桌面版 + kicad-cli（工程校验底座）](https://github.com/KiCad/kicad-source-mirror)、[tscircuit + 官方 Skill（TypeScript 电路即代码）](https://github.com/tscircuit/skill)、[KiCAD-MCP-Server（stable 稳定快照 · 开源 KiCad MCP）](https://github.com/mixelpixx/KiCAD-MCP-Server)、[kicad-happy（KiCad 审稿 / SPICE / EMC / 查料技能包）](https://github.com/aklofas/kicad-happy)、[SKiDL（Python 代码生成可编辑 KiCad 原理图）](https://github.com/devbisme/skidl)、[嘉立创 EDA 专业版官方内置 MCP / CLI](https://github.com/easyeda/eext-run-api-gateway)

### 预设：日常办公与可视化通用包

- **适合场景**：覆盖文档/PPT/表格、离线出版级架构图、流程图、科研统计图与可选 3D/浏览器
- **成本前提**：全部免费开源（装办公技能前请先与宿主内置去重）
- **上手难度与工作量**：低：纯技能与 npx/uvx 一行可用；Blender MCP 需本机 GUI 且保持高危审批
- **包含项目**：[Anthropic 官方办公文档技能集（PDF / DOCX / XLSX / PPTX）](https://github.com/anthropics/skills)、[diagram-design（出版级 SVG 架构图 Skill + 几何校验）](https://github.com/cathrynlavery/diagram-design)、[Mermaid 图表技能 + mermaid-cli（代码化流程图）](https://github.com/softaworks/agent-toolkit)、[next-ai-draw-io（可编辑 draw.io 架构与框图 MCP）](https://github.com/DayuanJiang/next-ai-draw-io)、[Matplotlib 科研数据可视化 Skill](https://github.com/K-Dense-AI/scientific-agent-skills)、[mcp-for-blender（Blender 3D 建模与渲染 MCP）](https://github.com/ahujasid/mcp-for-blender)

### 预设：个人日常高效工作流

- **适合场景**：把知识管理、个人检索、笔记阅读与日常自动化交给可审阅的 Skill / MCP，减少重复操作
- **成本前提**：以本地免费 Skill 为主，联网检索或第三方服务类按各自账号免费额度或付费套餐
- **上手难度与工作量**：低–中：纯 Skill 复制即用，MCP 填入对应配置即可
- **包含项目**：[QMD 本地知识库混合检索（CLI + MCP + Skill）](https://github.com/tobi/qmd)、[mcp-memory-service 本地长期记忆库（MCP）](https://github.com/doobidoo/mcp-memory-service)、[Obsidian 官方笔记技能组（obsidian-markdown / Bases / JSON Canvas）](https://github.com/obsidianmd/obsidian-skills)、[Fabric 个人提示词模式库与提炼工作流 CLI](https://github.com/danielmiessler/Fabric)、[MarkItDown MCP（本地多格式文件转 Markdown）](https://github.com/microsoft/markitdown)

### 预设：让 DSH 学会线描组合（默认面向 DSH 平台）

- **适合场景**：最简三条路线：离线照片转铅笔线稿 Skill、提示词生线稿规则、位图转矢量线稿 MCP；进阶雕刻/G-code 工具不默认勾选
- **成本前提**：本地离线转线稿零 API 费；云端生图提示词路线按所用图像模型计费
- **上手难度与工作量**：低：本地铅笔线稿只需 Pillow 与 NumPy；矢量转换使用隔离 uvx 环境
- **包含项目**：[pencil-lineart 离线铅笔素描与矢量轮廓 Skill](https://github.com/Krittof/awesome-creator-kit/tree/cbcd6c33109562ba3c0037c62a277d1ec2986c49/skills/pencil-lineart)、[coloring-book 分龄涂色页与简笔画提示词 Skill](https://github.com/riverventures/coloring-book)、[image2svg-mcp 本地位图转 SVG 矢量 MCP（vtracer 引擎）](https://github.com/botmonster/image2svg-mcp)、[line-illustrations 几何约束单色线条插画 Skill](https://github.com/batuhankarasakal/Skills)

## 按能力分类浏览

### AI 画图

本类共 11 项精选（完整字段与全部注意点见 [catalog.json](catalog.json)）。

| 项目 | 一句话简介 | 三端支持 | 链接与验证 |
|---|---|---|---|
| **Qoder 内置 ImageGen**<br>原生内置 | Qoder CLI 与 Cloud Agents 官方内置的图像生成工具，CLI 1.1.74 起同时支持文生图与图生图。无需额外配置 MCP 或第三方 Key，直接在… | DSH — · Qoder 原生 · WB — | [文档](https://docs.qoder.com/zh/release-notes/qoder-cli)<br>**L3** · Proprietary (Qoder 内置) |
| **阿里云百炼官方 CLI（bailian-cli / bl）**<br>CLI 工具 | 阿里云百炼官方开源 CLI（npm bailian-cli@2.28.0，Apache-2.0），同时提供 Qwen-Image / Wan 图像与视频命令行生成、官方… | DSH 原生 · Qoder 可配 · WB 可配 | [上游](https://github.com/modelstudioai/cli) · [文档](https://help.aliyun.com/zh/model-studio/cli/mcp-skill)<br>**L2** · Apache-2.0 |
| **dsh-image-gen（DSH 原生多模型画图插件）**<br>插件 | DeepSeek Harness 原生全功能 AI 图像与创意工作台插件，在对话内直接支持批量生图、多模型对比、500+ Prompt 灵感库、GIF 动图与可圈选涂鸦… | DSH 原生 · Qoder — · WB — | [上游](https://github.com/shanliuling/dsh-image-gen) · [本库源码](https://github.com/Krittof/awesome-creator-kit/tree/main/packages/image/dsh-image-gen) · [源 commit 3d734c3](https://github.com/shanliuling/dsh-image-gen/tree/3d734c39a3e88a3715551d6278a3b5c562ba7a09)<br>**L2** · Apache-2.0 |
| **mcp-image（多后端跨端生图 MCP）**<br>MCP | 轻量单工具多厂商 AI 图像生成与编辑 MCP 服务器，支持自动提示词增强与质量预设，可通过环境变量在 Google Gemini（默认）、OpenAI GPT Ima… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/shinpr/mcp-image) · [本库源码](https://github.com/Krittof/awesome-creator-kit/tree/main/packages/image/mcp-image) · [源 commit d42edd0](https://github.com/shinpr/mcp-image/tree/d42edd0ff86192fd5d0706f6472439d081b1d7cb)<br>**L2** · MIT |
| **nanobanana-mcp-server（Gemini 生图 + 费用护栏）**<br>MCP | 面向 Google Gemini 图像模型家族（Nano Banana 2/3、Pro 与 Flash）的进阶 MCP 服务器，具备持久化 image_id 句柄、4K… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/zhongweili/nanobanana-mcp-server) · [本库源码](https://github.com/Krittof/awesome-creator-kit/tree/main/packages/image/nanobanana-mcp-server) · [源 commit d75e304](https://github.com/zhongweili/nanobanana-mcp-server/tree/d75e3046dde58362fc33328036de806246f0aaed)<br>**L2** · MIT |
| **Seedream_MCP（火山方舟豆包生图 MCP）**<br>MCP | 专为国内火山引擎方舟 Doubao-Seedream（即梦）打造的中文优先图像生成 MCP 服务器，覆盖文生图、图文编辑、多图融合、连贯组图输出与本地参考图浏览，并内置… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/tengmmvp/Seedream_MCP) · [本库源码](https://github.com/Krittof/awesome-creator-kit/tree/main/packages/image/seedream-mcp) · [源 commit fb03e18](https://github.com/tengmmvp/Seedream_MCP/tree/fb03e18849beacde0a558ec3d0c0b9bc141e2aa1)<br>**L2** · MIT |
| **WorkBuddy 内置多模态生图与后处理**<br>原生内置 | WorkBuddy 桌面端通过内置插件 buddy-multimodal-generation 与 buddy-image-processing 原生集成文生图（Ima… | DSH — · Qoder — · WB 原生 | [文档](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)<br>**L1** · Proprietary (WorkBuddy 内置) |
| **ComfyUI 官方本地 MCP（Comfy-Org/comfy-mcp）**<br>MCP | Comfy 官方维护的本地 ComfyUI MCP 服务器，让 Agent 直接向本机 ComfyUI（127.0.0.1:8188）提交图像与开源视频工作流，完全不需… | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/Comfy-Org/comfy-mcp) · [文档](https://docs.comfy.org/agent-tools/mcp)<br>**L1** · AGPL-3.0-or-later / Commerc… |
| **Z-Image Studio（本地开源 Z-Image-Turbo MCP）**<br>MCP | 面向 Tongyi-MAI/Z-Image-Turbo 及量化权重的本地推理工具，集 CLI、WebUI 与 MCP 服务于一体。相比部署整套 ComfyUI 节点更轻… | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/iconben/z-image-studio)<br>**L0** · Apache-2.0 |
| **Black Forest Labs 官方 FLUX MCP**<br>MCP | Black Forest Labs 官方托管的远程 MCP 服务（https://mcp.bfl.ai），通过 OAuth 登录 BFL Studio 即可调用 FLU… | DSH 适配 · Qoder 可配 · WB 可配 | [上游](https://github.com/black-forest-labs/flux-mcp) · [文档](https://docs.bfl.ai/api_integration/mcp_integration)<br>**L0** · MIT（仓库清单/插件；托管服务闭源） |
| **SVGMaker MCP（真矢量 SVG 生成与编辑）**<br>MCP | 面向真实矢量 SVG 资产的 MIT 开源 MCP 服务，支持按提示词生成原生 SVG 路径、对已有 SVG 局部编辑以及将位图转换为矢量图，弥补常规扩散模型只输出位图… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/GenWaveLLC/svgmaker-mcp)<br>**L0** · MIT |

### 线描线稿

本类共 8 项精选（完整字段与全部注意点见 [catalog.json](catalog.json)）。

| 项目 | 一句话简介 | 三端支持 | 链接与验证 |
|---|---|---|---|
| **pencil-lineart 离线铅笔素描与矢量轮廓 Skill**<br>Skill | 离线铅笔线稿与线描参考 Skill（MIT，仅依赖 Pillow 与 NumPy，纯 CPU 零网络零 API Key）。一张照片即可本地转出铅笔素描、DoG 干净线稿… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/Krittof/awesome-creator-kit/tree/cbcd6c33109562ba3c0037c62a277d1ec2986c49/skills/pencil-lineart) · [文档](https://github.com/Krittof/awesome-creator-kit/blob/cbcd6c33109562ba3c0037c62a277d1ec2986c49/skills/pencil-lineart/SKILL.md)<br>**L3** · MIT |
| **image2svg-mcp 本地位图转 SVG 矢量 MCP（vtracer 引擎）**<br>MCP | botmonster/image2svg-mcp（Apache-2.0）把成熟的 Rust 开源追踪引擎 vtracer 封装为标准 stdio MCP 服务器，暴露 … | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/botmonster/image2svg-mcp) · [文档](https://pypi.org/project/image2svg-mcp/)<br>**L3** · Apache-2.0 |
| **line-illustrations 几何约束单色线条插画 Skill**<br>Skill | batuhankarasakal/Skills 仓库中的 skills/line-illustrations（MIT 许可）教模型输出受限 JSON 路径几何（或等距 … | DSH 适配 · Qoder 可配 · WB 可配 | [上游](https://github.com/batuhankarasakal/Skills) · [文档](https://github.com/batuhankarasakal/Skills/tree/d8a6fce388d52d30c88a4e5844d225111c826bb8/skills/line-illustrations)<br>**L3** · MIT |
| **penpath 笔绘机线描与一笔画 Skill（含 TSP 单线）**<br>Skill | sermelo/penpath 是专为笔绘机（pen plotter）、3D 打印机笔架与写字机设计的照片转线稿 Python CLI（PyPI 包 penpath==… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/sermelo/penpath) · [文档](https://pypi.org/project/penpath/)<br>**L3** · GPL-3.0-or-later |
| **vpype 矢量路径优化与物理尺寸排版 CLI**<br>CLI 工具 | abey79/vpype（MIT，999 星）是笔绘机与矢量线条艺术领域成熟的命令行后处理器。它不直接『生成』线稿，而是接收上游（image2svg/vtracer、p… | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/abey79/vpype) · [文档](https://vpype.readthedocs.io/en/latest/)<br>**L3** · MIT |
| **coloring-book 分龄涂色页与简笔画提示词 Skill**<br>Skill | riverventures/coloring-book 是一个仅 3 个文件（LICENSE、README.md、SKILL.md）的轻量涂色页生成 Skill（MIT… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/riverventures/coloring-book)<br>**L2** · MIT |
| **comfyui_controlnet_aux 线稿预处理节点包（搭配 ComfyUI）**<br>插件 | Fannovel16/comfyui_controlnet_aux（Apache-2.0）是 ComfyUI 生态最常用的 ControlNet 辅助预处理器节点包，收… | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/Fannovel16/comfyui_controlnet_aux) · [文档](https://docs.comfy.org/agent-tools/mcp)<br>**L1** · Apache-2.0 |
| **Anime2Sketch 二次元/插画神经线稿提取器**<br>CLI 工具 | Mukosame/Anime2Sketch（WACV 2021 论文配套代码，MIT 许可）是专门针对动漫、漫画与彩色插画训练的线稿提取网络，相比 Sobel/Cann… | DSH 适配 · Qoder 适配 · WB 待测 | [上游](https://github.com/Mukosame/Anime2Sketch)<br>**L1** · MIT |

### 视频生成

本类共 10 项精选（完整字段与全部注意点见 [catalog.json](catalog.json)）。

| 项目 | 一句话简介 | 三端支持 | 链接与验证 |
|---|---|---|---|
| **Remotion 官方 Agent Skills（程序化视频）**<br>Skill | Remotion 官方维护的 14 个 Agent Skills（10.2k★），指导 Agent 用 React + TypeScript 编写时间轴动画并由本地 R… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/remotion-dev/skills) · [文档](https://www.remotion.dev/docs/ai/skills)<br>**L3** · 无仓库 LICENSE；引擎专有许可（&lt;=3人免… |
| **ffmpeg-skill（本地音视频剪辑 / 字幕 / 转码，非文生视频）**<br>Skill | 高星 MIT 开源本地视频后处理 Skill + MCP（18.7k★），提供 41 个确定性 FFmpeg 音视频剪辑、混音、字幕烧录、响度标准（LUFS）与平台导出… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/kajisho5/ffmpeg-skill)<br>**L1** · MIT |
| **Qoder CLI 内置 VideoGen**<br>原生内置 | Qoder CLI 自 1.1.49 起内置的视频生成与查询工具对（VideoGen + VideoGenRetrieve），支持 text_to_video、firs… | DSH — · Qoder 原生 · WB — | [文档](https://docs.qoder.com/zh/release-notes/qoder-cli)<br>**L1** · Proprietary (Qoder CLI 内置) |
| **MiniMax 官方 MCP（海螺视频 + 图像 + 语音）**<br>MCP | MiniMax 官方维护的多模态 MCP 服务器（1.6k★，MIT），通过 uvx 一行拉起即可提供海螺视频生成、图像生成、语音合成（TTS）与声音克隆，支持 MIN… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/MiniMax-AI/MiniMax-MCP) · [文档](https://github.com/MiniMax-AI/cli)<br>**L1** · MIT |
| **火山方舟官方 CLI（Seedance 视频 + DSH 插件）**<br>CLI 工具 | 火山引擎方舟官方维护的 Apache-2.0 CLI 与技能仓（volcengine/ark-cli），提供 Seedance 视频生成、Seedream 图像及异步任… | DSH 原生 · Qoder 可配 · WB 可配 | [上游](https://github.com/volcengine/ark-cli) · [文档](https://github.com/volcengine/mcp-server)<br>**L1** · Apache-2.0 |
| **Runway 官方 MCP 与插件（托管远程服务）**<br>MCP | Runway 官方维护的远程 Creative MCP 与配套插件（runwayml/runway-mcp-plugin，MIT），支持通过 OAuth 接入 Runw… | DSH 适配 · Qoder 可配 · WB 可配 | [上游](https://github.com/runwayml/runway-mcp-plugin) · [文档](https://github.com/runwayml/skills)<br>**L0** · MIT（仓库清单/插件；托管服务闭源） |
| **Google Gemini Omni 1.2 Flash（官方 API 路线）**<br>组合包 | Gemini 开发者 API 中的 Veo 3.1 Preview 已于 2026-10-22 关停，当前官方主推模型为 gemini-omni-1.2-flash，通… | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/googleapis/python-genai) · [文档](https://aistudio.google.com/docs/video)<br>**L0** · Apache-2.0 (SDK) |
| **fal 官方托管 MCP（mcp-relay 多模型聚合）**<br>MCP | fal 官方提供的 Streamable HTTP 托管 MCP（https://mcp.fal.ai/mcp-relay），通过 OAuth 登录即可搜索并运行上千个… | DSH 适配 · Qoder 可配 · WB 可配 | [上游](https://github.com/fal-ai/fal) · [文档](https://fal.ai/mcp)<br>**L0** · Apache-2.0 (SDK) |
| **通义万相 Wan 2.2（开源本地视频模型底座）**<br>组合包 | 通义实验室开源的 Wan 2.2 视频生成模型仓（20.8k★，Apache-2.0），涵盖文生视频与图生视频权重。它本身不是 Agent 插件，而是“零 API Ke… | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/Wan-Video/Wan2.2)<br>**L0** · Apache-2.0 |
| **WorkBuddy 官方市场视频连接器合集（可灵 / 秘塔 H3 / 开拍）**<br>插件 | 汇总 WorkBuddy 官方连接器市场中已索引的主流国内视频入口（可灵 AI kling-ai-plugin、秘塔 H3 metaso-h3-video、美图开拍口播… | DSH — · Qoder — · WB 原生 | [文档](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/MCP-Guide)<br>**L0** · Proprietary (WorkBuddy 市场连接… |

### 专业电路

本类共 10 项精选（完整字段与全部注意点见 [catalog.json](catalog.json)）。

| 项目 | 一句话简介 | 三端支持 | 链接与验证 |
|---|---|---|---|
| **tscircuit + 官方 Skill（TypeScript 电路即代码）**<br>Skill | tscircuit 官方 Agent Skill，封装 100+ 内置 React/TypeScript 电路元件文档、原理图分区分页规范、PCB 布局布线检查流与 t… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/tscircuit/skill) · [本库源码](https://github.com/Krittof/awesome-creator-kit/tree/main/packages/circuit/tscircuit) · [源 commit a3e7a6a](https://github.com/tscircuit/skill/tree/a3e7a6aa89c3521c1ac1fd0f32230f03e4bba95b) · [文档](https://docs.tscircuit.com)<br>**L3** · MIT |
| **Schemdraw（出版级 Python 矢量电路图）**<br>CLI 工具 | 纯 Python 矢量电路绘图库（MIT，v0.23），直接由代码精确摆放运放、阻容、电源轨与标注并导出出版级 SVG/PNG/PDF，零幻觉引脚错位。本机已实测绘制 … | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/cdelker/schemdraw) · [文档](https://schemdraw.readthedocs.io/)<br>**L3** · MIT |
| **KiCAD-MCP-Server（stable 稳定快照 · 开源 KiCad MCP）**<br>MCP | 面向 KiCad 9/10 的开源（MIT）全功能 PCB 与原理图自动化 MCP 服务器，提供 260 个工具覆盖原理图绘制、分层设计、元件布局、布线、KiCad 1… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/mixelpixx/KiCAD-MCP-Server) · [本库源码](https://github.com/Krittof/awesome-creator-kit/tree/main/packages/circuit/kicad-mcp-server) · [源 commit 069e08b](https://github.com/mixelpixx/KiCAD-MCP-Server/tree/069e08bf48f44dc8ff648841eb76273d059b7e5d) · [文档](https://github.com/Krittof/awesome-creator-kit/tree/main/packages/circuit/kicad-mcp-server)<br>**L2** · MIT |
| **kicad-happy（KiCad 审稿 / SPICE / EMC / 查料技能包）**<br>Skill | 面向 KiCad 5–10 工程的开源硬件设计评审技能包（11 个子 Skill，推荐先装 kicad/spice/bom/lcsc 核心 4 件套）。内置纯 Pyth… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/aklofas/kicad-happy) · [本库源码](https://github.com/Krittof/awesome-creator-kit/tree/main/packages/circuit/kicad-happy) · [源 commit 84dd153](https://github.com/aklofas/kicad-happy/tree/84dd153ff6bb4f9489d8d2d1876bdc94b338bda1) · [文档](https://github.com/aklofas/kicad-happy/blob/main/install-guidance.md)<br>**L2** · MIT |
| **easyeda-agent（嘉立创 EDA 专业版开源自动化）**<br>MCP | 面向嘉立创 EDA 专业版（EasyEDA Pro）的开源 AI 自动化工具链，包含 Go CLI/daemon、15 工具受控 stdio MCP 适配层与配套 Ag… | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/zhoushoujianwork/easyeda-agent) · [本库源码](https://github.com/Krittof/awesome-creator-kit/tree/main/packages/circuit/easyeda-agent) · [源 commit add9e80](https://github.com/zhoushoujianwork/easyeda-agent/tree/add9e801a3351d8d56f85c3bb6a3749bca8f22c3)<br>**L2** · MIT（含 extension/src/beautif… |
| **KiCad 10 官方桌面版 + kicad-cli（工程校验底座）**<br>CLI 工具 | 开源电子 EDA 行业标准 KiCad 10（GPL-3.0）及其官方命令行工具 kicad-cli。无论原理图来自 SKiDL、tscircuit 还是 KiCad … | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/KiCad/kicad-source-mirror) · [文档](https://docs.kicad.org/10.0/zh/cli/cli.html)<br>**L1** · GPL-3.0-or-later |
| **SKiDL（Python 代码生成可编辑 KiCad 原理图）**<br>CLI 工具 | 老牌活跃的 Python 电路描述库（1.8k★，MIT，v3.1.0）。现代版本早已不只吐网表，而是能直接调用 KiCad 6–10 符号库生成可编辑的 .kicad… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/devbisme/skidl) · [文档](https://devbisme.github.io/skidl/)<br>**L1** · MIT |
| **kicad-tools（kct CLI + 9 个随包 Agent Skills）**<br>CLI 工具 | 原 rjwalters/kicad-tools（已迁至 2AMLogic/kicad-tools，MIT），提供独立 Python 解析器、JSON 输出的 kct C… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/2AMLogic/kicad-tools)<br>**L1** · MIT |
| **嘉立创 EDA 专业版官方内置 MCP / CLI**<br>MCP | 嘉立创 EDA 专业版桌面客户端（V4.1.70+）官方内置的 CLI 与 MCP 服务器（lceda-pro --mcp stdio），官方建议桌面用户优先使用内置通… | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/easyeda/eext-run-api-gateway) · [文档](https://prodocs.lceda.cn/cn/api/guide/cli.html)<br>**L1** · Proprietary（客户端闭源；官方扩展/格式技能… |
| **kicad-mcp-pro（默认只读 + 权限分级的 KiCad MCP）**<br>MCP | 强调工程安全门禁的 KiCad MCP 服务器（328★，AGPL-3.0）。默认以 readonly 模式暴露 25 个审查工具（ERC/DRC/DFM/BOM 分析… | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/oaslananka/kicad-mcp-pro) · [文档](https://github.com/oaslananka/kicad-mcp-pro/blob/main/docs/client-configuration.md)<br>**L0** · AGPL-3.0-only |

### 桌面操控

本类共 6 项精选（完整字段与全部注意点见 [catalog.json](catalog.json)）。

| 项目 | 一句话简介 | 三端支持 | 链接与验证 |
|---|---|---|---|
| **MiniSkydive**<br>MCP | 开源实时语音桌面助手，支持键鼠操作并自带 MCP/Skill 插件；Windows 端目前为预览版。 | DSH 待测 · Qoder 待测 · WB 待测 | [上游](https://github.com/MiG-NJU/MiniSkydive) · [文档](https://github.com/MiG-NJU/MiniSkydive/tree/main/plugin/skydive-computer-use)<br>**L1** · Apache-2.0 |
| **Freefall**<br>MCP | 人气较高的开源语音桌面平替，语音实时操控电脑，支持本地模型与 MCP 接入。 | DSH 待测 · Qoder 待测 · WB 待测 | [上游](https://github.com/walidboulanouar/freefall) · [文档](https://github.com/walidboulanouar/freefall/blob/main/README.md)<br>**L1** · MIT |
| **Opensky**<br>独立应用 | 独立运行的语音桌面操控软件，覆盖桌面办公操作；非三端插件，适合单独体验。 | DSH — · Qoder — · WB — | [上游](https://github.com/saadkamal/opensky) · [文档](https://github.com/saadkamal/opensky/tree/main/docs)<br>**L1** · MIT |
| **agent-desktop**<br>MCP | 面向 AI Agent 的命令行桌面操控工具，读取系统无障碍树定位控件并执行点击输入。 | DSH 待测 · Qoder 待测 · WB 待测 | [上游](https://github.com/vercel-labs/agent-desktop) · [文档](https://github.com/vercel-labs/agent-desktop/tree/main/skills/agent-desktop)<br>**L1** · Apache-2.0 |
| **DeskDive**<br>MCP | Rust 编写的轻量桌面操控工具，体积小巧并带 MCP 接口；需严格人工确认高危操作。 | DSH 待测 · Qoder 待测 · WB 待测 | [上游](https://github.com/lymvista/DeskDive) · [文档](https://github.com/lymvista/DeskDive/blob/main/docs/windows.md)<br>**L1** · Apache-2.0 OR MIT |
| **browser-use**<br>MCP | 专注浏览器网页操作的 Agent 工具，适合自动填表与网页信息整理；非整桌面控制。 | DSH 待测 · Qoder 待测 · WB 待测 | [上游](https://github.com/browser-use/browser-use) · [文档](https://github.com/browser-use/browser-use/tree/main/skills/browser-use)<br>**L1** · MIT |

### 个人高效

本类共 12 项精选（完整字段与全部注意点见 [catalog.json](catalog.json)）。

| 项目 | 一句话简介 | 三端支持 | 链接与验证 |
|---|---|---|---|
| **QMD 本地知识库混合检索（CLI + MCP + Skill）**<br>MCP | Tobi Lütke 开源的本地 Markdown 知识检索工具 @tobilu/qmd（tobi/qmd，32.3k★，MIT），专为个人笔记库、知识库与会议记录检索… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/tobi/qmd) · [文档](https://github.com/tobi/qmd/tree/efce8a2f0e4a4e0a7de00757e1dd4c786691d779/skills/qmd)<br>**L3** · MIT |
| **mcp-memory-service 本地长期记忆库（MCP）**<br>MCP | doobidoo/mcp-memory-service（Apache-2.0，2.2k★，2026-12-25 仍在更新）提供自托管、本地优先的持久记忆 MCP 服务。… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/doobidoo/mcp-memory-service)<br>**L3** · Apache-2.0 |
| **MarkItDown MCP（本地多格式文件转 Markdown）**<br>MCP | 微软 markitdown（microsoft/markitdown，MIT，204k★）配套官方 MCP 服务 markitdown-mcp。提供单一工具 conve… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/microsoft/markitdown) · [文档](https://github.com/microsoft/markitdown/blob/3ad018d01cdd2227f8e0942c18b199df547503b5/packages/markitdown-mcp/README.md)<br>**L3** · MIT |
| **个人磁盘存储分析助手（storage-analyzer 洁癖清理向）**<br>Skill | 卡兹克开源技能集 KKKKhazix/khazix-skills（MIT，24.7k★）中的 storage-analyzer 子技能，专治「C 盘满了 / 硬盘不够 … | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/KKKKhazix/khazix-skills/tree/main/storage-analyzer) · [文档](https://github.com/KKKKhazix/khazix-skills/blob/d7d6b2b20e6372e9be012d57897b7113d49b4f96/storage-analyzer/SKILL.md)<br>**L3** · MIT |
| **Fetch MCP 官方网页正文抓取（mcp-server-fetch）**<br>MCP | Model Context Protocol 官方参考服务器中的网页抓取组件（modelcontextprotocol/servers 仓库 src/fetch 独立 … | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/modelcontextprotocol/servers/tree/main/src/fetch) · [文档](https://github.com/modelcontextprotocol/servers/blob/27190e142ff46b7795382ebdb54bff916d751726/src/fetch/README.md)<br>**L3** · MIT |
| **Excel 对照表批量重命名（python-office 精选子技能）**<br>Skill | 按 Excel 对照表（原文件名 → 新文件名）批量重命名本地文件的 Python 单文件模块（Apache-2.0）。适合整理照片、下载资料与归档文档；支持 dry_… | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/CoderWanFeng/python-office/tree/main/skills/file/batch_rename_by_excel) · [文档](https://github.com/CoderWanFeng/python-office/blob/8284598c4c503f9abb2d1a19e354dc76872c8653/skills/file/batch_rename_by_excel/SKILL.md)<br>**L3** · Apache-2.0 |
| **Obsidian 官方笔记技能组（obsidian-markdown / Bases / JSON Canvas）**<br>Skill | Obsidian 官方维护的开源技能集（obsidianmd/obsidian-skills，原 kepano/obsidian-skills 重定向至此，59.9k★… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/obsidianmd/obsidian-skills) · [文档](https://github.com/obsidianmd/obsidian-skills/tree/43d0e1faa2c671b07264cfd5e2406d6f5745eba5/plugins/obsidian/skills)<br>**L2** · MIT |
| **Fabric 个人提示词模式库与提炼工作流 CLI**<br>CLI 工具 | danielmiessler/Fabric（MIT，45k★，2026-12-25 活跃更新）是一个个人日常 AI 增强 CLI，核心资产是仓库内 data/patte… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/danielmiessler/Fabric) · [文档](https://github.com/danielmiessler/Fabric/tree/e94b4448b8d4bdb5491373b856ed4df34b5974eb/data/patterns)<br>**L2** · MIT |
| **Todoist 官方任务与待办 MCP**<br>MCP | Todoist 官方开源 MCP 服务器（todoist/todoist-mcp，MIT，原 doist 组织包已迁移为 @todoist/mcp@26.4.0）。提供… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/todoist/todoist-mcp) · [文档](https://github.com/todoist/todoist-mcp/blob/66f63139e2efaf5a36d42d0b281fe06a4e518fc9/docs/mcp-server.md)<br>**L2** · MIT |
| **公众号剪藏与观点提炼技能（wechat-article-ingest）**<br>Skill | 来自开源中文技能合集 chubbyguan/chubbyskills（MIT，1.39k★）的自包含子技能 wechat-article-ingest。它将微信公众号公… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/chubbyguan/chubbyskills/tree/main/wechat-article-ingest) · [文档](https://github.com/chubbyguan/chubbyskills/blob/d066d7694d23045a39f8c3efc1b51ebb9ca7f867/wechat-article-ingest/SKILL.md)<br>**L2** · MIT |
| **Google Calendar 日历日程 MCP（@cocal/google-calendar-mcp）**<br>MCP | nspady/google-calendar-mcp（MIT，1.2k★，npm 包 @cocal/google-calendar-mcp@2.8.1）是专注 Goog… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/nspady/google-calendar-mcp)<br>**L2** · MIT |
| **个人决策复盘与追问技能组（grilling 等）**<br>Skill | 来自 mattpocock/skills（MIT，357k★ 热门技能仓库）productivity 目录的三个纯文本个人效率子技能。核心技能 grilling 把你的… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/mattpocock/skills) · [文档](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/productivity)<br>**L2** · MIT |

### 通用效率

本类共 9 项精选（完整字段与全部注意点见 [catalog.json](catalog.json)）。

| 项目 | 一句话简介 | 三端支持 | 链接与验证 |
|---|---|---|---|
| **mcp-for-blender（Blender 3D 建模与渲染 MCP）**<br>MCP | 社区最流行的 Blender 3D MCP 插件（原 blender-mcp 已 301 重定向至 mcp-for-blender，41.3k★）。本机已在隔离 Ble… | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/ahujasid/mcp-for-blender)<br>**L3** · GPL-3.0-or-later |
| **diagram-design（出版级 SVG 架构图 Skill + 几何校验）**<br>Skill | 面向技术文档与出版级表达的跨端 Agent 图表设计 Skill，覆盖 54 种图表类型，输出自包含 HTML + 内联 SVG，并内置纯 Python 几何防重叠门禁… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/cathrynlavery/diagram-design) · [本库源码](https://github.com/Krittof/awesome-creator-kit/tree/main/packages/general/diagram-design) · [源 commit aadb033](https://github.com/cathrynlavery/diagram-design/tree/aadb0331b392a43329d6bae45f5976e22a519a24)<br>**L3** · MIT |
| **next-ai-draw-io（可编辑 draw.io 架构与框图 MCP）**<br>MCP | 最受欢迎的开源 draw.io 对话绘图生态（37.7k★，Apache-2.0），提供钉版 MCP 服务器 @next-ai-drawio/mcp-server@0.… | DSH 原生 · Qoder 可配 · WB 可配 | [上游](https://github.com/DayuanJiang/next-ai-draw-io)<br>**L2** · Apache-2.0 |
| **Anthropic 官方办公文档技能集（PDF / DOCX / XLSX / PPTX）**<br>Skill | Anthropic 公开的 Agent Skills 参考仓库（212k★），其中 pdf、docx、xlsx、pptx 与 internal-comms 均为 Apa… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/anthropics/skills)<br>**L1** · Apache-2.0（已逐目录核验） |
| **Mermaid 图表技能 + mermaid-cli（代码化流程图）**<br>Skill | 来自 softaworks/agent-toolkit（2.8k★，MIT）的纯指令 SKILL.md，无任何可执行脚本或外网请求，指导 Agent 编写高质量 Mer… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/softaworks/agent-toolkit) · [文档](https://github.com/mermaid-js/mermaid-cli)<br>**L1** · MIT |
| **Microsoft Playwright CLI & MCP（浏览器自动化与截图）**<br>MCP | 微软官方维护的浏览器自动化双形态方案：轻量 playwright-cli Skill（16.2k★）与标准 @playwright/mcp 服务（41.5k★），均为 … | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/microsoft/playwright-mcp) · [文档](https://github.com/microsoft/playwright-cli)<br>**L1** · Apache-2.0 |
| **Matplotlib 科研数据可视化 Skill**<br>Skill | 出自 K-Dense-AI/scientific-agent-skills（61.7k★，MIT）的 matplotlib 专业绘图技能，涵盖出版级字体、误差棒、色盲友… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/K-Dense-AI/scientific-agent-skills)<br>**L1** · MIT |
| **blender-skills（纯 SKILL.md 驱动 Blender · MIT）**<br>Skill | MIT 开源的 Blender 5.x Agent Skills 合集（7.5k★），通过本地脚本直接调用本机 Blender 执行建模、材质、灯光与渲染，无需安装常驻… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/EL4CTEO/blender-skills)<br>**L0** · MIT |
| **text-to-cad（参数化 3D 机械结构 CAD · STEP / STL）**<br>Skill | 热门 MIT 开源参数化 CAD 技能（29.3k★），基于 Python build123d 建模并导出工业标准 STEP、STL、3MF、GLB 与 DXF，适合为… | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/earthtojake/text-to-cad)<br>**L0** · MIT |

## 整合源码包与上游锚点

原先分散的 9 个已验证项目已按分类收纳进本仓库 `packages/<分类ID>/<项目>/` 目录（纯源码快照，保留各自 LICENSE）。日常只维护这一个仓库；完整分类标记与来源 SHA 见 [packages/README.md](packages/README.md)、[FORKS.md](FORKS.md) 和 [SOURCES.json](SOURCES.json)。

| 条目 | 上游仓库 | 本库源码目录 | 原始锁定 Commit | 验证级别 |
|---|---|---|---|---|
| `dsh-image-gen` | [shanliuling/dsh-image-gen](https://github.com/shanliuling/dsh-image-gen) | [点入浏览源码](https://github.com/Krittof/awesome-creator-kit/tree/main/packages/image/dsh-image-gen) | [3d734c39a3e8](https://github.com/shanliuling/dsh-image-gen/tree/3d734c39a3e88a3715551d6278a3b5c562ba7a09) | L2 |
| `mcp-image` | [shinpr/mcp-image](https://github.com/shinpr/mcp-image) | [点入浏览源码](https://github.com/Krittof/awesome-creator-kit/tree/main/packages/image/mcp-image) | [d42edd0ff861](https://github.com/shinpr/mcp-image/tree/d42edd0ff86192fd5d0706f6472439d081b1d7cb) | L2 |
| `nanobanana-mcp-server` | [zhongweili/nanobanana-mcp-server](https://github.com/zhongweili/nanobanana-mcp-server) | [点入浏览源码](https://github.com/Krittof/awesome-creator-kit/tree/main/packages/image/nanobanana-mcp-server) | [d75e3046dde5](https://github.com/zhongweili/nanobanana-mcp-server/tree/d75e3046dde58362fc33328036de806246f0aaed) | L2 |
| `seedream-mcp` | [tengmmvp/Seedream_MCP](https://github.com/tengmmvp/Seedream_MCP) | [点入浏览源码](https://github.com/Krittof/awesome-creator-kit/tree/main/packages/image/seedream-mcp) | [fb03e18849be](https://github.com/tengmmvp/Seedream_MCP/tree/fb03e18849beacde0a558ec3d0c0b9bc141e2aa1) | L2 |
| `tscircuit-skill` | [tscircuit/skill](https://github.com/tscircuit/skill) | [点入浏览源码](https://github.com/Krittof/awesome-creator-kit/tree/main/packages/circuit/tscircuit) | [a3e7a6aa89c3](https://github.com/tscircuit/skill/tree/a3e7a6aa89c3521c1ac1fd0f32230f03e4bba95b) | L3 |
| `kicad-mcp-server` | [mixelpixx/KiCAD-MCP-Server](https://github.com/mixelpixx/KiCAD-MCP-Server) | [点入浏览源码](https://github.com/Krittof/awesome-creator-kit/tree/main/packages/circuit/kicad-mcp-server) | [069e08bf48f4](https://github.com/mixelpixx/KiCAD-MCP-Server/tree/069e08bf48f44dc8ff648841eb76273d059b7e5d) | L2 |
| `kicad-happy` | [aklofas/kicad-happy](https://github.com/aklofas/kicad-happy) | [点入浏览源码](https://github.com/Krittof/awesome-creator-kit/tree/main/packages/circuit/kicad-happy) | [84dd153ff6bb](https://github.com/aklofas/kicad-happy/tree/84dd153ff6bb4f9489d8d2d1876bdc94b338bda1) | L2 |
| `easyeda-agent` | [zhoushoujianwork/easyeda-agent](https://github.com/zhoushoujianwork/easyeda-agent) | [点入浏览源码](https://github.com/Krittof/awesome-creator-kit/tree/main/packages/circuit/easyeda-agent) | [add9e801a335](https://github.com/zhoushoujianwork/easyeda-agent/tree/add9e801a3351d8d56f85c3bb6a3749bca8f22c3) | L2 |
| `diagram-design` | [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) | [点入浏览源码](https://github.com/Krittof/awesome-creator-kit/tree/main/packages/general/diagram-design) | [aadb0331b392](https://github.com/cathrynlavery/diagram-design/tree/aadb0331b392a43329d6bae45f5976e22a519a24) | L3 |

## 外部高质量清单导航

社区已有不少优秀的垂直清单，适合作为扩展阅读（收录不代表逐条审计其中所有第三方包；安装前请自行审阅源码与许可证）。

| 清单 | 方向标签 | 一句话说明 | 许可说明 |
|---|---|---|---|
| [anthropics/skills](https://github.com/anthropics/skills) | Agent Skills、SKILL.md 规范、Anthropic 官方、技能模板 | Anthropic 官方 Agent Skills 仓库，含 SKILL.md 规范说明、模板与官方技能示例，是编写跨端技能的参考基准。 | 各子目录独立 LICENSE.txt（根目录无统一 LICENSE） |
| [VoltAgent/claude-code-skills](https://github.com/VoltAgent/claude-code-skills) | Agent Skills、人工精选链接目录、多客户端兼容 | 原 awesome-agent-skills（已重定向至本仓库），人工精选官方团队与社区 Agent Skills 链接目录，兼容 Claude Code、Codex、Cursor 等。 | MIT |
| [sickn33/agentic-awesome-skills](https://github.com/sickn33/agentic-awesome-skills) | Agent Skills、技能合集、CLI/MCP 检索、需自行审阅 | 大规模可安装技能合集（3900+ SKILL.md），提供 CLI、MCP 与插件包及按版本安装/预览机制；条目庞大需自行甄别质量。 | MIT |
| [modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers) | MCP、官方参考实现、协议生态 | MCP 官方参考服务器实现与第三方/官方集成索引（仓库正由 MIT 向 Apache-2.0 迁移，文档 CC-BY-4.0），适合查协议标准实现。 | MIT / Apache-2.0 过渡中；文档 CC-BY-4.0 |
| [punkpeye/awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers) | MCP、MCP Servers 导航、分类检索 | 社区最大型 MCP Server 分类导航之一（与 Glama 生态联动），按领域归类并标注语言、本地/云端与系统图标，适合选型检索。 | MIT |
| [awesome-dsh-plugin/awesome-dsh-plugin](https://github.com/awesome-dsh-plugin/awesome-dsh-plugin) | DSH、DeepSeek Harness、插件列表、插件市场索引 | DeepSeek Harness 社区插件大列表（要求声明 dsh.bundle、可 dsh plugin add），提供 npm 索引源供 DSH 内置发现页使用；自动收录为主、非逐个安全审查。 | CC0-1.0 |
| [Dominic789654/awesome-deepseek-harness](https://github.com/Dominic789654/awesome-deepseek-harness) | DSH、DeepSeek Harness、MCP、Agent Skills、双语目录 | DSH 生态双语精选导航，覆盖插件、Skills、MCP Servers、patch/profile 层、编排器与桌面/TUI 界面，条目规模约万级。 | CC0-1.0 |
| [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | Claude Code、官方插件市场、Plugin Marketplace | Anthropic 官方管理的 Claude Code 插件市场仓库（.claude-plugin/marketplace.json），第三方插件钉死 commit SHA，结构可直接作为插件市场索引范本。 | Apache-2.0 |
| [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code) | Claude Code、Hooks、Plugins、Skills、仅外链导航 | 高人气人工精选 Claude Code 生态资源导航（Skills、Agents、Hooks、插件、状态栏与工具链）；许可是 CC BY-NC-ND 4.0，严禁直接搬运改写内容，只放外链（许可 CC BY-NC-ND 4.0：NC 禁止商用、ND 禁止演绎改写，仅作外链导航。） | CC-BY-NC-ND-4.0 |
| [reacher-z/Awesome-CUA](https://github.com/reacher-z/Awesome-CUA) | Computer Use、GUI Agent、CUA 模型与工具、数据集与基准 | 持续更新的 Computer-Use 开放目录，覆盖 CUA 智能体、GUI 模型、数据集、基准与工具，并附可复用 JSONL/SQLite 结构化数据（LICENSE 文件已核实为 MIT）。 | MIT |
| [ZJU-REAL/Awesome-GUI-Agents](https://github.com/ZJU-REAL/Awesome-GUI-Agents) | GUI Agent、Computer Use、开发框架、论文与基准 | 面向 GUI Agent 开发的研究与框架资源清单，整理代表性 Agent 系统、训练/部署框架（如 ClawGUI）、数据集与评测基准；根目录无 LICENSE，仅作导航链接。 | 根目录无统一 LICENSE（仅作外链导航，使用前请查看具体子目录协议） |
| [awesome-selfhosted/awesome-selfhosted](https://github.com/awesome-selfhosted/awesome-selfhosted) | 自托管、开源服务、运维部署、隐私本地化 | 全球最知名的开源自托管网络服务与 Web 应用清单（含中文镜像链接与机器可读数据源），适合本地私有化部署与效率工具扩展选题。 | CC-BY-SA-3.0 |
| [awesome-foss/awesome-sysadmin](https://github.com/awesome-foss/awesome-sysadmin) | 运维、Sysadmin、自动化、开源工具 | 活跃维护的开源系统运维工具清单（接替长期未更新的 kahun/awesome-sysadmin），覆盖监控、备份、自动化、网络与基础设施管理。 | CC-BY-SA-4.0 |

## 延伸工具箱：AI 自动化运维与托管

针对“将来上线网站与机器后，怎样让 AI 受控地协助托管和运维”：核心结论是优先用 **GitOps PR 门禁 + 预写 Runbook（Ansible 等）+ 异机监控告警**，AI 负责根因摘要与生成修复 PR，**不要直接给 LLM 裸 root SSH**。

完整方案对比、三阶段落地路线与安全护栏见 [AI 自动化托管调研与选型](guides/AI自动化托管调研与选型.md)。

| 工具 | 角色 | 形态 | 许可证 | 定位与合规注意 |
|---|---|---|---|---|
| [Uptime Kuma](https://github.com/louislam/uptime-kuma) | 监控告警 | 开源 | MIT | 轻量易用的自托管黑盒监控面板，支持 HTTP(s)、TCP、Ping、关键字、证书到期等检查及 Telegram/飞书/Webhook 等通知渠道，适合作为个人网站与 VPS 的第一层外部探活。<br>注意：自托管软件免费（MIT），但仍需一台与被监控目标故障域分离的常开机器运行；它只做外部探活与告警触发，不做主机内部指标与根因诊断，告警回调 webhook 必须校验签名/密钥以防被伪造触发动作。 |
| [Healthchecks](https://github.com/healthchecks/healthchecks) | 监控告警 | 开源 | BSD-3-Clause | 通过任务完成后主动 HTTP 上报 ping 来判断任务是否按时运行、超时或失败，能发现普通端口探活看不到的‘进程活着但逻辑卡死/定时器未触发’问题；支持自托管或使用官方托管服务。<br>注意：自托管版开源免费；官方托管 healthchecks.io Hobbyist 免费档为 $0/月、限 20 个监控任务，付费 Business 约 $20/月（100 个任务并含短信/电话额度），价格与免费额度以官网 healthchecks.io/pricing 为准。ping URL 本身相当于‘证明任务活着’的凭据，需防泄露与伪造上报。 |
| [Ansible](https://github.com/ansible/ansible) | 自动化执行 | 开源 | GPL-3.0 | 基于 SSH（Windows 可配 WinRM/OpenSSH）的无代理自动化工具，把补丁、配置、容器部署和重启封装成幂等 playbook，让 AI 的建议映射到预测试、固定版本的动作，而不是让模型直接拼 shell 命令。<br>注意：社区版开源免费；AI 运维中必须配合非 root 账号、sudoers 白名单包装脚本和 --check/--diff 预检使用。它负责确定性执行，本身不做监控判断，也不防止 playbook 内容本身写错造成的误变更（需 code review 与 staging 预演）。 |
| [n8n](https://github.com/n8n-io/n8n) | 自动化执行 | 源码可见（非 OSI） | Sustainable Use License 1.0（fair-code，非 OSI 开源；.ee. 文件另受商业许可） | 节点式工作流自动化平台，擅长把 Uptime Kuma/Prometheus Webhook、HTTP 请求、消息通知（Telegram/Slack/邮件）、审批等待节点和 AI 调用串成可视化流程，也可将流程暴露给 Agent。<br>注意：源码可见但非 OSI 开源：自托管 Community Edition 许可费为 $0，仅限个人/非商业或企业内部用途，不可转售托管；Git 版本控制、多环境、SSO 等在付费档。n8n Cloud 无永久免费档（仅试用），官网年付标价 Starter 20 欧元/月（含 2,500 次执行/月）、Pro 50 欧元/月（含 10,000 次/月），月付或美元结算价不同，以官网 n8n.io/pricing 为准。 |
| [Coolify](https://github.com/coollabsio/coolify) | GitOps/部署 | 开源 | Apache-2.0 | 在自有 VPS 上提供类 Vercel/Heroku 的部署体验，支持静态站、Docker Compose、全栈应用与数据库的 Git 集成自动部署、反向代理/TLS、部署前检查与历史版本回滚，减少手工登服务器改配置。<br>注意：自托管全功能免费（Apache-2.0）；Coolify Cloud 托管控制面约 $5/月基础价（含连接 2 台服务器，额外服务器约 $3/月/台），以官网 coolify.io/pricing 为准。面板与 Docker 守护进程权限很高，只能监听内网/Tailscale 或置于强认证之后；不要与 Dokploy 同时装在争抢 80/443 端口的同一台机器上。 |
| [Kamal](https://github.com/basecamp/kamal) | GitOps/部署 | 开源 | MIT | 无重型 Web 控制面的部署工具，通过配置声明镜像、主机、健康检查与反向代理（Traefik/Kamal Proxy），经 SSH 在自有 VPS 上滚动替换容器并保留历史版本用于快速回滚，适合 GitOps CI 流水线。<br>注意：开源免费（MIT）；它管理容器部署而非整机安全补丁或复杂有状态数据库迁移，应用回滚不等于数据库 schema 自动回滚（数据库变更需向后兼容迁移）。CI/执行端仍需持有受限 SSH 凭据，务必固定镜像 tag/digest，避免 :latest 导致无法精确回滚。 |
| [HolmesGPT](https://github.com/HolmesGPT/holmesgpt) | AI SRE | 开源 | Apache-2.0 | Apache-2.0 的 Agentic SRE 调查代理，内置 Prometheus、Grafana、Loki、Kubernetes、Docker、Zabbix、多种数据库与云厂商/MCP 等工具集，支持 CLI 按需调查告警或问题，且官方说明无需 Kubernetes 也能用于 VM/裸机/容器环境。<br>注意：Agent 引擎 Apache-2.0，但官方明确区分了 Robusta 商业平台提供的 Slack/Teams 机器人、Web UI 与托管模型服务（部分通知集成标注为 Available via Robusta）；24/7 Operator Mode 的 Operator 本体需在 Kubernetes 中运行。默认强调只读与遵循 RBAC，但仓库同时列出可选的 Kubernetes Remediation MCP（扩缩容/回滚/改资源），生产接入必须禁用写工具集并只给只读凭据，LLM API 推理费用另计且随调查轮数增长。 |
| [K8sGPT](https://github.com/k8sgpt-ai/k8sgpt) | AI SRE | 开源 | Apache-2.0 | 先用内置 SRE 规则分析器（Pod、Service、Deployment、PVC、Node 等）扫描 K8s 集群异常，再按需调用 LLM 解释与给建议（--explain），也支持匿名化（--anonymize）和 MCP server 模式（k8sgpt serve --mcp）。<br>注意：仅面向 Kubernetes 场景，不适合纯 Docker Compose 的普通 VPS；官方 README 明确提示匿名化不覆盖 Events 与日志等部分分析器，且本地配置文件 k8sgpt.yaml 会明文保存模型 API Key（需收紧文件权限）。持续监控需另配 k8sgpt-operator；默认只诊断解释，自动修复需自行评估额外组件。 |
| [Grafana MCP Server](https://github.com/grafana/mcp-grafana) | MCP 工具 | 开源 | Apache-2.0 | Grafana Labs 官方开源 MCP 服务，支持 Prometheus/Loki/Alerting/Dashboard 等多类工具，提供 --disable-write 只读模式、--enabled-tools 分类开关、--max-loki-log-limit（默认 100 行）限制日志上下文以及 HTTP Bearer token 认证。<br>注意：开源免费（Apache-2.0），适用于自托管 Grafana 和 Grafana Cloud；MCP 只是工具协议，安全仍依赖后端 Grafana 服务账号最小 RBAC 权限（建议 Viewer 而非 Editor/Admin）与 --disable-write 双保险。--disable-write 下部分原始 datasource/SQL 查询默认也受限，需按 README 明确开放范围；Grafana Cloud 侧若调用 Assistant 工具会消耗 Grafana AI tokens（具体额度以 Grafana 定价页为准）。 |
| [Cloudflare API MCP Server](https://github.com/cloudflare/mcp) | MCP 工具 | 开源 | Apache-2.0 | Cloudflare 官方推荐的广域 API MCP，使用 Code Mode 将约 2,500 个 API 端点收敛为少量搜索/执行工具（README 示例约 3 个工具、约 1.1k tokens 工具定义），用于查询或管理 Pages/Workers、DNS、分析等 Cloudflare 资源。<br>注意：服务器代码 Apache-2.0，但调用的是 Cloudflare 云服务（Pages/Workers/DNS 等资源费用按 Cloudflare 官方套餐）。Code Mode 会执行模型生成的 API 调用代码，因此最大安全边界是 Cloudflare API Token/OAuth scope：AI 巡检必须单独签发最小只读 Token（如指定 Zone 的 DNS Read/Analytics Read），绝不复用全局管理员 Token；若关闭 Code Mode 改用全量工具 schema，官方测算工具定义可达数十万 tokens。 |

## 安全与使用须知

1. **警惕恶意 Skill 供应链投毒**：近期曾出现针对 `skills` 生态热门榜单的窃密投毒事件（LeaderboardCoup）。不要仅凭排行榜一键安装陌生技能；本清单优先给出 `owner/repo` 与 40 位 commit SHA，安装前请核对仓库归属与代码。
2. **DSH 凭据引用**：DSH 的 stdio MCP 子进程会清洗继承环境中的 `*_API_KEY` 等变量，建议在 DSH 凭据库中配置引用名并使用 `${credential:REF}`，不要把明文 Key 写进可分享的 patch 文件。
3. **WorkBuddy 桌面路径**：桌面端读写 `~/.workbuddy/mcp.json`（不带点）与 `~/.workbuddy/skills`，不要与 CodeBuddy CLI 的 `.mcp.json`（带点）混淆。
4. **Qoder 根目录 Skill 安装**：部分 Qoder CLI 版本对根目录直接放 `SKILL.md` 的 Git 仓库裸装会生成随机目录名；建议使用子目录 `--path`、固定 commit 的 skills 工具或手动放入对应技能目录。
5. **桌面操控 Agent 的屏幕提示注入风险**：屏幕截图、网页和聊天文本都可能夹带恶意指令诱导 Agent 误操作；涉及支付、发送、删除或执行命令时请保持人工逐条确认。
6. **许可证边界**：本清单整理文字、元数据与随附参考脚本采用 MIT 许可证；**清单所链接的各第三方项目遵循其各自原始许可证**（含 MIT、Apache-2.0、GPL-3.0、AGPL-3.0、fair-code 及专有条款等），商用或再分发前请以各项目 LICENSE 正文为准。
7. 机器可读完整数据见本仓库 [catalog.json](catalog.json)；随附的安全合并安装器位于 [installer/](installer/)。
