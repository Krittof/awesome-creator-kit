# Awesome Creator Kit · 造物插件与 Skill 清单

> 面向 **DSH（DeepSeek Harness）**、**Qoder**、**WorkBuddy** 三类客户端的画图、视频生成、专业电路、个人高效、桌面操控、线描线稿等能力精选清单。社区非官方整理，持续核验更新。

- **精选条目**：40 项（分布于 4 个能力分类）
- **验证分级**：L3 实机产物 6 · L2 隔离协议/构建验证 9（L2+L3 合计 **15** 项）· L1 源码/Schema 核验 14 · L0 链接/索引核验 11
- **锁定版本 Fork**：9 个 `Krittof` 已验证 Fork（详见 [FORKS.md](FORKS.md)，全部核对并锁定 commit SHA）
- **外链核验**：— / — 可达（截至 2026-12-25）
- **验证候选池**：覆盖 AI 画图、视频生成、专业电路与通用效率四个方向的公开候选库去重统计（共 135 个独立 GitHub 仓库）

## 为什么做这个清单

- **只给链接与证据，不托管来路不明的安装包**：优先官方仓库、官方文档与已锁定 commit 的 Fork。
- **三端机制分开写**：DSH 的插件/Cordis patch、Qoder 的 Skill/MCP/Deeplink、WorkBuddy 桌面的 `mcp.json` / 技能目录并不通用，本清单逐项标明兼容方式与已知坑。
- **验证等级不吹牛**：`L0` 链接/索引核实 → `L1` 源码或 Schema 审查 → `L2` 沙箱构建/离线测试/MCP 握手 → `L3` 真实本机产物生成。未真实调用付费 API 的项目绝不标 L3 生成成功。

## 目录

- [精选预设组合](#精选预设组合)
- [按能力分类浏览](#按能力分类浏览)
- [Krittof 已验证 Fork 锚点](#krittof-已验证-fork-锚点)
- [外部高质量清单导航](#外部高质量清单导航)
- [延伸工具箱：AI 自动化运维与托管](#延伸工具箱ai-自动化运维与托管)
- [安全与使用须知](#安全与使用须知)

## 精选预设组合

配套深度手册：[三端配置与兼容指南](guides/配置方案与三端兼容指南.md) · [AI 自动化托管调研与选型](guides/AI自动化托管调研与选型.md)

| 方案 | 适合人群与目标 | 成本 / 上手 | 包含项目 |
|---|---|---|---|
| **国内三端省心起步** | 国内网络直连，覆盖画图、视频与日常架构图，兼顾宿主内置与官方跨端方案 | 宿主机带基础额度 + 百炼/火山方舟/MiniMax 按量计费（中国站账号） / 低–中：先用 --dry-run --and-activate=false 预… | [阿里云百炼官方 CLI（bailian-cli / bl）](https://github.com/modelstudioai/cli)、[Qoder 内置 ImageGen](https://docs.qoder.com/zh/release-notes/qoder-cli)、[WorkBuddy 内置多模态生图与后处理](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)、[Seedream_MCP（火山方舟豆包生图 MCP）](https://github.com/tengmmvp/Seedream_MCP)、[MiniMax 官方 MCP（海螺视频 + 图像 + 语音）](https://github.com/MiniMax-AI/MiniMax-MCP)、[next-ai-draw-io（可编辑 draw.io 架构与框图 MCP）](https://github.com/DayuanJiang/next-ai-draw-io) |
| **零 API Key 本地创作优先** | 尽量不花云端 API 费用：本地 GPU 生图 + Remotion 代码出片 + 本地电路/图表 + FFmpeg 剪辑 | 核心全部开源或本地免费（Remotion >=4人公司需商业授权；ComfyU… / 中–高：纯脚本工具 5 分钟跑通，ComfyUI 需本地显卡与模型权重 | [ComfyUI 官方本地 MCP（Comfy-Org/comfy-mcp）](https://github.com/Comfy-Org/comfy-mcp)、[Remotion 官方 Agent Skills（程序化视频）](https://github.com/remotion-dev/skills)、[ffmpeg-skill（本地音视频剪辑 / 字幕 / 转码，非文生视频）](https://github.com/kajisho5/ffmpeg-skill)、[Schemdraw（出版级 Python 矢量电路图）](https://github.com/cdelker/schemdraw)、[tscircuit + 官方 Skill（TypeScript 电路即代码）](https://github.com/tscircuit/skill)、[diagram-design（出版级 SVG 架构图 Skill + 几何校验）](https://github.com/cathrynlavery/diagram-design) |
| **专业电路工程闭环（拒绝 AI 画假电路）** | 可编辑原理图/PCB + kicad-cli 硬校验 + 纯 Python 审稿；附立创 EDA 路线可选 | 全部免费开源或免费桌面软件（无云端 API 费） / 中–高：建议在 KiCad 栈与嘉立创 EasyEDA 栈之间按主力软件二选一… | [KiCad 10 官方桌面版 + kicad-cli（工程校验底座）](https://github.com/KiCad/kicad-source-mirror)、[tscircuit + 官方 Skill（TypeScript 电路即代码）](https://github.com/tscircuit/skill)、[KiCAD-MCP-Server（stable 稳定快照 · 开源 KiCad MCP）](https://github.com/mixelpixx/KiCAD-MCP-Server)、[kicad-happy（KiCad 审稿 / SPICE / EMC / 查料技能包）](https://github.com/aklofas/kicad-happy)、[SKiDL（Python 代码生成可编辑 KiCad 原理图）](https://github.com/devbisme/skidl)、[嘉立创 EDA 专业版官方内置 MCP / CLI](https://github.com/easyeda/eext-run-api-gateway) |
| **日常办公与可视化通用包** | 覆盖文档/PPT/表格、离线出版级架构图、流程图、科研统计图与可选 3D/浏览器 | 全部免费开源（装办公技能前请先与宿主内置去重） / 低：纯技能与 npx/uvx 一行可用；Blender MCP 需本机 GUI… | [Anthropic 官方办公文档技能集（PDF / DOCX / XLSX / PPTX）](https://github.com/anthropics/skills)、[diagram-design（出版级 SVG 架构图 Skill + 几何校验）](https://github.com/cathrynlavery/diagram-design)、[Mermaid 图表技能 + mermaid-cli（代码化流程图）](https://github.com/softaworks/agent-toolkit)、[next-ai-draw-io（可编辑 draw.io 架构与框图 MCP）](https://github.com/DayuanJiang/next-ai-draw-io)、[Matplotlib 科研数据可视化 Skill](https://github.com/K-Dense-AI/scientific-agent-skills)、[mcp-for-blender（Blender 3D 建模与渲染 MCP）](https://github.com/ahujasid/mcp-for-blender) |

## 按能力分类浏览

### AI 画图（11）

| 项目 | 形态 | 简介与核心注意 | 三端支持 | 链接 | 验证 |
|---|---|---|---|---|---|
| **Qoder 内置 ImageGen** | 原生内置 | Qoder CLI 与 Cloud Agents 官方内置的图像生成工具，CLI 1.1.74 起同时支持文生图与图生图。无需额外配置 MCP 或第三方 Key，直接在对话中出图落盘；本站首屏视觉与分类封面均由其直接生…<br>注意：仅限 Qoder 宿主内部使用，无法直接迁移给 DSH 或 WorkBuddy | DSH — · Qoder 原生 · WB — | [文档](https://docs.qoder.com/zh/release-notes/qoder-cli) | **L3** · Proprietary (Qoder 内置) |
| **阿里云百炼官方 CLI（bailian-cli / bl）** | CLI 工具 | 阿里云百炼官方开源 CLI（npm bailian-cli@2.28.0，Apache-2.0），同时提供 Qwen-Image / Wan 图像与视频命令行生成、官方 Skill 以及 bl mcp connect …<br>注意：bl mcp connect 默认 --and-activate=true 会自动开通未启用服务并可能产生订单，公开方案务必显式加 --a… | DSH 原生 · Qoder 可配 · WB 可配 | [上游](https://github.com/modelstudioai/cli) · [文档](https://help.aliyun.com/zh/model-studio/cli/mcp-skill) | **L2** · Apache-2.0 |
| **dsh-image-gen（DSH 原生多模型画图插件）** | 插件 | DeepSeek Harness 原生全功能 AI 图像与创意工作台插件，在对话内直接支持批量生图、多模型对比、500+ Prompt 灵感库、GIF 动图与可圈选涂鸦的 AI 无限画布，兼容 Gemini、OpenA…<br>注意：强绑定 DeepSeek Harness Web Profile 与 Cordis 宿主架构，Qoder 与 WorkBuddy 无法使用… | DSH 原生 · Qoder — · WB — | [上游](https://github.com/shanliuling/dsh-image-gen) · [Fork](https://github.com/Krittof/dsh-image-gen) · [锁定 3d734c3](https://github.com/Krittof/dsh-image-gen/tree/3d734c39a3e88a3715551d6278a3b5c562ba7a09) | **L2** · Apache-2.0 |
| **mcp-image（多后端跨端生图 MCP）** | MCP | 轻量单工具多厂商 AI 图像生成与编辑 MCP 服务器，支持自动提示词增强与质量预设，可通过环境变量在 Google Gemini（默认）、OpenAI GPT Image 与 BytePlus Seedream 之间…<br>注意：IMAGE_PROVIDER=seedream 面向海外 BytePlus ModelArk 亚太端点（ark.ap-southeast.… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/shinpr/mcp-image) · [Fork](https://github.com/Krittof/mcp-image) · [锁定 d42edd0](https://github.com/Krittof/mcp-image/tree/d42edd0ff86192fd5d0706f6472439d081b1d7cb) | **L2** · MIT |
| **nanobanana-mcp-server（Gemini 生图 + 费…** | MCP | 面向 Google Gemini 图像模型家族（Nano Banana 2/3、Pro 与 Flash）的进阶 MCP 服务器，具备持久化 image_id 句柄、4K/8K 放大、分层 SVG/PNG 输出以及内置 …<br>注意：0.6.0 彻底重构并替换了 0.4/0.5 的全部旧工具名与参数（如 upload_file、mode="edit"、file_id 已… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/zhongweili/nanobanana-mcp-server) · [Fork](https://github.com/Krittof/nanobanana-mcp-server) · [锁定 d75e304](https://github.com/Krittof/nanobanana-mcp-server/tree/d75e3046dde58362fc33328036de806246f0aaed) | **L2** · MIT |
| **Seedream_MCP（火山方舟豆包生图 MCP）** | MCP | 专为国内火山引擎方舟 Doubao-Seedream（即梦）打造的中文优先图像生成 MCP 服务器，覆盖文生图、图文编辑、多图融合、连贯组图输出与本地参考图浏览，并内置模型能力查询。<br>注意：仅适用于中国区火山引擎方舟 ARK_API_KEY（ark.cn-beijing.volces.com），与海外 BytePlus Mod… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/tengmmvp/Seedream_MCP) · [Fork](https://github.com/Krittof/Seedream_MCP) · [锁定 fb03e18](https://github.com/Krittof/Seedream_MCP/tree/fb03e18849beacde0a558ec3d0c0b9bc141e2aa1) | **L2** · MIT |
| **WorkBuddy 内置多模态生图与后处理** | 原生内置 | WorkBuddy 桌面端通过内置插件 buddy-multimodal-generation 与 buddy-image-processing 原生集成文生图（ImageGen）、通用视频（VideoGen）、模板图…<br>注意：仅限在已安装并登录 WorkBuddy 桌面客户端的环境中使用，不能跨端移植到 DSH 或 Qoder | DSH — · Qoder — · WB 原生 | [文档](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) | **L1** · Proprietary (WorkBuddy … |
| **ComfyUI 官方本地 MCP（Comfy-Org/comfy-mc…** | MCP | Comfy 官方维护的本地 ComfyUI MCP 服务器，让 Agent 直接向本机 ComfyUI（127.0.0.1:8188）提交图像与开源视频工作流，完全不需要云端 API Key；并内置 confirm_s…<br>注意：许可证为 AGPL-3.0-or-later 或商业授权（非 MIT），商业二次分发或对外提供网络服务前需评估合规 | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/Comfy-Org/comfy-mcp) · [文档](https://docs.comfy.org/agent-tools/mcp) | **L1** · AGPL-3.0-or-later / Com… |
| **Z-Image Studio（本地开源 Z-Image-Turbo M…** | MCP | 面向 Tongyi-MAI/Z-Image-Turbo 及量化权重的本地推理工具，集 CLI、WebUI 与 MCP 服务于一体。相比部署整套 ComfyUI 节点更轻量，适合有本地显卡且希望零 API Key 中文文…<br>注意：首次运行需下载数 GB 模型权重并依赖本机 GPU / PyTorch 环境 | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/iconben/z-image-studio) | **L0** · Apache-2.0 |
| **Black Forest Labs 官方 FLUX MCP** | MCP | Black Forest Labs 官方托管的远程 MCP 服务（https://mcp.bfl.ai），通过 OAuth 登录 BFL Studio 即可调用 FLUX 模型进行文生图、变体生成、扩图与图像编辑，无需…<br>注意：GitHub 仓库 black-forest-labs/flux-mcp 仅含清单与文档，真正服务在闭源托管端点 https://mcp.… | DSH 适配 · Qoder 可配 · WB 可配 | [上游](https://github.com/black-forest-labs/flux-mcp) · [文档](https://docs.bfl.ai/api_integration/mcp_integration) | **L0** · MIT（仓库清单/插件；托管服务闭源） |
| **SVGMaker MCP（真矢量 SVG 生成与编辑）** | MCP | 面向真实矢量 SVG 资产的 MIT 开源 MCP 服务，支持按提示词生成原生 SVG 路径、对已有 SVG 局部编辑以及将位图转换为矢量图，弥补常规扩散模型只输出位图 PNG 的短板。<br>注意：需自备 SVGMaker 云端 API Key 并按量计费 | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/GenWaveLLC/svgmaker-mcp) | **L0** · MIT |

### 视频生成（10）

| 项目 | 形态 | 简介与核心注意 | 三端支持 | 链接 | 验证 |
|---|---|---|---|---|---|
| **Remotion 官方 Agent Skills（程序化视频）** | Skill | Remotion 官方维护的 14 个 Agent Skills（10.2k★），指导 Agent 用 React + TypeScript 编写时间轴动画并由本地 Remotion 4.0.551 渲染为 H.264…<br>注意：这是程序化代码渲染视频，不是 AI 扩散模型生成写实电影画面（如需写实镜头请搭配 MiniMax / Seedance / Gemini … | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/remotion-dev/skills) · [文档](https://www.remotion.dev/docs/ai/skills) | **L3** · 无仓库 LICENSE；引擎专有许可（<=3人… |
| **ffmpeg-skill（本地音视频剪辑 / 字幕 / 转码，非文生视…** | Skill | 高星 MIT 开源本地视频后处理 Skill + MCP（18.7k★），提供 41 个确定性 FFmpeg 音视频剪辑、混音、字幕烧录、响度标准（LUFS）与平台导出工具。明确用于成片后处理与剪辑，而非 AI 扩散文…<br>注意：这是音视频剪辑/转码后处理工具，不会凭空生成 AI 画面（需要 AI 视频生成请选 MiniMax / Seedance / Gemini… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/kajisho5/ffmpeg-skill) | **L1** · MIT |
| **Qoder CLI 内置 VideoGen** | 原生内置 | Qoder CLI 自 1.1.49 起内置的视频生成与查询工具对（VideoGen + VideoGenRetrieve），支持 text_to_video、first_frame_to_video 和 refere…<br>注意：仅限 Qoder CLI 内部使用（官方 IDE 工具文档页未将其列为 IDE 内置工具，桌面工作台另有 Qoder Video） | DSH — · Qoder 原生 · WB — | [文档](https://docs.qoder.com/zh/release-notes/qoder-cli) | **L1** · Proprietary (Qoder CLI … |
| **MiniMax 官方 MCP（海螺视频 + 图像 + 语音）** | MCP | MiniMax 官方维护的多模态 MCP 服务器（1.6k★，MIT），通过 uvx 一行拉起即可提供海螺视频生成、图像生成、语音合成（TTS）与声音克隆，支持 MINIMAX_API_RESOURCE_MODE=lo…<br>注意：国内站与国际站 API Key 严格分池，MINIMAX_API_HOST 填错会直接 401 | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/MiniMax-AI/MiniMax-MCP) · [文档](https://github.com/MiniMax-AI/cli) | **L1** · MIT |
| **火山方舟官方 CLI（Seedance 视频 + DSH 插件）** | CLI 工具 | 火山引擎方舟官方维护的 Apache-2.0 CLI 与技能仓（volcengine/ark-cli），提供 Seedance 视频生成、Seedream 图像及异步任务管理技能，同时配套官方 DSH 插件 @volc…<br>注意：需火山方舟中国站账号与 ARK_API_KEY（切勿与国际站 BytePlus Key 混用），按视频秒数/分辨率计费 | DSH 原生 · Qoder 可配 · WB 可配 | [上游](https://github.com/volcengine/ark-cli) · [文档](https://github.com/volcengine/mcp-server) | **L1** · Apache-2.0 |
| **Runway 官方 MCP 与插件（托管远程服务）** | MCP | Runway 官方维护的远程 Creative MCP 与配套插件（runwayml/runway-mcp-plugin，MIT），支持通过 OAuth 接入 Runway 官方视频生成与任务查询流程，并在官方文档中明…<br>注意：需海外可访问网络与 Runway 付费账号/额度 | DSH 适配 · Qoder 可配 · WB 可配 | [上游](https://github.com/runwayml/runway-mcp-plugin) · [文档](https://github.com/runwayml/skills) | **L0** · MIT（仓库清单/插件；托管服务闭源） |
| **Google Gemini Omni 1.2 Flash（官方 API…** | 组合包 | Gemini 开发者 API 中的 Veo 3.1 Preview 已于 2026-10-22 关停，当前官方主推模型为 gemini-omni-1.2-flash，通过官方 google-genai SDK 的 In…<br>注意：截至 2026-12-25 Google 未提供该视频模型的官方托管 MCP，需通过官方 SDK + 薄 Skill 脚本调用；Veo 3… | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/googleapis/python-genai) · [文档](https://aistudio.google.com/docs/video) | **L0** · Apache-2.0 (SDK) |
| **fal 官方托管 MCP（mcp-relay 多模型聚合）** | MCP | fal 官方提供的 Streamable HTTP 托管 MCP（https://mcp.fal.ai/mcp-relay），通过 OAuth 登录即可搜索并运行上千个视频、图像与音频模型（含 Kling、Wan、LT…<br>注意：旧地址 https://mcp.fal.ai/mcp 已返回 401，务必改用 https://mcp.fal.ai/mcp-relay | DSH 适配 · Qoder 可配 · WB 可配 | [上游](https://github.com/fal-ai/fal) · [文档](https://fal.ai/mcp) | **L0** · Apache-2.0 (SDK) |
| **通义万相 Wan 2.2（开源本地视频模型底座）** | 组合包 | 通义实验室开源的 Wan 2.2 视频生成模型仓（20.8k★，Apache-2.0），涵盖文生视频与图生视频权重。它本身不是 Agent 插件，而是“零 API Key 本地视频路线”的核心底座，配合 ComfyUI…<br>注意：模型推理底座而非现成 Agent 插件，需自行准备高显存 GPU（通常建议 >=16–24GB VRAM 或量化版本）与 ComfyUI … | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/Wan-Video/Wan2.2) | **L0** · Apache-2.0 |
| **WorkBuddy 官方市场视频连接器合集（可灵 / 秘塔 H3 / …** | 插件 | 汇总 WorkBuddy 官方连接器市场中已索引的主流国内视频入口（可灵 AI kling-ai-plugin、秘塔 H3 metaso-h3-video、美图开拍口播 meitu-kaipai）及团队市场 Remot…<br>注意：仅限在已安装并登录的 WorkBuddy 桌面端使用，无法导出给 DSH 或 Qoder | DSH — · Qoder — · WB 原生 | [文档](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/MCP-Guide) | **L0** · Proprietary (WorkBuddy … |

### 专业电路（10）

| 项目 | 形态 | 简介与核心注意 | 三端支持 | 链接 | 验证 |
|---|---|---|---|---|---|
| **tscircuit + 官方 Skill（TypeScript 电路即…** | Skill | tscircuit 官方 Agent Skill，封装 100+ 内置 React/TypeScript 电路元件文档、原理图分区分页规范、PCB 布局布线检查流与 tsci CLI 指南，让 AI 用代码编写电路并调…<br>注意：上游 SKILL.md 声明了 allowed-tools: Read, Write, Grep, Glob, Bash，在 Qoder … | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/tscircuit/skill) · [Fork](https://github.com/Krittof/tscircuit-skill) · [锁定 a3e7a6a](https://github.com/Krittof/tscircuit-skill/tree/a3e7a6aa89c3521c1ac1fd0f32230f03e4bba95b) · [文档](https://docs.tscircuit.com) | **L3** · MIT |
| **Schemdraw（出版级 Python 矢量电路图）** | CLI 工具 | 纯 Python 矢量电路绘图库（MIT，v0.23），直接由代码精确摆放运放、阻容、电源轨与标注并导出出版级 SVG/PNG/PDF，零幻觉引脚错位。本机已实测绘制 TL072 非反相有源低通滤波器原理图及解析频响曲…<br>注意：属于 B 类出版级电路示意图工具，不能导出可打板制造的 .kicad_sch / PCB / Gerber，也不执行工程级 ERC/DRC | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/cdelker/schemdraw) · [文档](https://schemdraw.readthedocs.io/) | **L3** · MIT |
| **KiCAD-MCP-Server（stable 稳定快照 · 开源 K…** | MCP | 面向 KiCad 9/10 的开源（MIT）全功能 PCB 与原理图自动化 MCP 服务器，提供 260 个工具覆盖原理图绘制、分层设计、元件布局、布线、KiCad 10 装配变体、DRC/ERC 与 Gerber/B…<br>注意：强依赖本机安装 KiCad 9 或 KiCad 10（含捆绑 Python / pcbnew / kicad-cli），本验证机未安装 K… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/mixelpixx/KiCAD-MCP-Server) · [Fork](https://github.com/Krittof/KiCAD-MCP-Server) · [锁定 069e08b](https://github.com/Krittof/KiCAD-MCP-Server/tree/069e08bf48f44dc8ff648841eb76273d059b7e5d) · [文档](https://github.com/Krittof/KiCAD-MCP-Server/tree/stable) | **L2** · MIT |
| **kicad-happy（KiCad 审稿 / SPICE / EMC …** | Skill | 面向 KiCad 5–10 工程的开源硬件设计评审技能包（11 个子 Skill，推荐先装 kicad/spice/bom/lcsc 核心 4 件套）。内置纯 Python 离线解析脚本，可对 .kicad_sch/.…<br>注意：定位是硬件设计审阅、SPICE 测试平台、降额/EMC 预合规与器件选型工具包，不是从零画原理图或交互式布线工具 | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/aklofas/kicad-happy) · [Fork](https://github.com/Krittof/kicad-happy) · [锁定 84dd153](https://github.com/Krittof/kicad-happy/tree/84dd153ff6bb4f9489d8d2d1876bdc94b338bda1) · [文档](https://github.com/aklofas/kicad-happy/blob/main/install-guidance.md) | **L2** · MIT |
| **easyeda-agent（嘉立创 EDA 专业版开源自动化）** | MCP | 面向嘉立创 EDA 专业版（EasyEDA Pro）的开源 AI 自动化工具链，包含 Go CLI/daemon、15 工具受控 stdio MCP 适配层与配套 Agent Skill。通过官方 eda.* 桥接插件…<br>注意：未发布至 npm（mcp/package.json 标记 private: true），无法使用 npx 一键拉起，必须手动克隆固定提交仓… | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/zhoushoujianwork/easyeda-agent) · [Fork](https://github.com/Krittof/easyeda-agent) · [锁定 add9e80](https://github.com/Krittof/easyeda-agent/tree/add9e801a3351d8d56f85c3bb6a3749bca8f22c3) | **L2** · MIT（含 extension/src/bea… |
| **KiCad 10 官方桌面版 + kicad-cli（工程校验底座）** | CLI 工具 | 开源电子 EDA 行业标准 KiCad 10（GPL-3.0）及其官方命令行工具 kicad-cli。无论原理图来自 SKiDL、tscircuit 还是 KiCad MCP，都必须用 kicad-cli 跑 ERC、…<br>注意：kicad-cli 负责校验与导出，本身不能从零交互画图或自动布线；需先从官网安装 KiCad 桌面版并将 bin 目录加入 PATH | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/KiCad/kicad-source-mirror) · [文档](https://docs.kicad.org/10.0/zh/cli/cli.html) | **L1** · GPL-3.0-or-later |
| **SKiDL（Python 代码生成可编辑 KiCad 原理图）** | CLI 工具 | 老牌活跃的 Python 电路描述库（1.8k★，MIT，v3.1.0）。现代版本早已不只吐网表，而是能直接调用 KiCad 6–10 符号库生成可编辑的 .kicad_sch 原理图、SVG、网表并运行内置 ERC(…<br>注意：需本机安装 KiCad 并在 Windows 配置 KICAD_SYMBOL_DIR 指向 KiCad 符号库目录，否则找不到器件符号 | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/devbisme/skidl) · [文档](https://devbisme.github.io/skidl/) | **L1** · MIT |
| **kicad-tools（kct CLI + 9 个随包 Agent S…** | CLI 工具 | 原 rjwalters/kicad-tools（已迁至 2AMLogic/kicad-tools，MIT），提供独立 Python 解析器、JSON 输出的 kct CLI（BOM、阻抗计算、JLCPCB 规则审核、布…<br>注意：上游 README 已将旧 MCP 标记为历史形态（former MCP server），不再作为主推入口，官方建议改用 kct CLI … | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/2AMLogic/kicad-tools) | **L1** · MIT |
| **嘉立创 EDA 专业版官方内置 MCP / CLI** | MCP | 嘉立创 EDA 专业版桌面客户端（V4.1.70+）官方内置的 CLI 与 MCP 服务器（lceda-pro --mcp stdio），官方建议桌面用户优先使用内置通道而非扩展桥；另配套 Apache-2.0 官方扩…<br>注意：必须安装嘉立创 EDA 专业版桌面客户端 V4.1.70+（浏览器在线版不支持 CLI/MCP 会话与本地桥接） | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/easyeda/eext-run-api-gateway) · [文档](https://prodocs.lceda.cn/cn/api/guide/cli.html) | **L1** · Proprietary（客户端闭源；官方扩展/… |
| **kicad-mcp-pro（默认只读 + 权限分级的 KiCad MC…** | MCP | 强调工程安全门禁的 KiCad MCP 服务器（328★，AGPL-3.0）。默认以 readonly 模式暴露 25 个审查工具（ERC/DRC/DFM/BOM 分析），只有显式切换 write/build 模式才允…<br>注意：许可证为 AGPL-3.0-only，商业闭源集成或托管部署前需评估合规 | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/oaslananka/kicad-mcp-pro) · [文档](https://github.com/oaslananka/kicad-mcp-pro/blob/main/docs/client-configuration.md) | **L0** · AGPL-3.0-only |

### 通用效率（9）

| 项目 | 形态 | 简介与核心注意 | 三端支持 | 链接 | 验证 |
|---|---|---|---|---|---|
| **mcp-for-blender（Blender 3D 建模与渲染 MC…** | MCP | 社区最流行的 Blender 3D MCP 插件（原 blender-mcp 已 301 重定向至 mcp-for-blender，41.3k★）。本机已在隔离 Blender 5.2.2 LTS 环境中通过完整 MC…<br>注意：高危安全边界：execute_blender_code 无沙箱执行任意 Python，且本地 TCP 9876 无鉴权无加密——务必仅绑 … | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/ahujasid/mcp-for-blender) | **L3** · GPL-3.0-or-later |
| **diagram-design（出版级 SVG 架构图 Skill + …** | Skill | 面向技术文档与出版级表达的跨端 Agent 图表设计 Skill，覆盖 54 种图表类型，输出自包含 HTML + 内联 SVG，并内置纯 Python 几何防重叠门禁（verify_geometry.py）与无障碍/…<br>注意：属于结构化矢量架构图/信息图工作流（HTML + SVG），不适用于照片写实、插画风格等扩散模型生图场景。 | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/cathrynlavery/diagram-design) · [Fork](https://github.com/Krittof/diagram-design) · [锁定 aadb033](https://github.com/Krittof/diagram-design/tree/aadb0331b392a43329d6bae45f5976e22a519a24) | **L3** · MIT |
| **next-ai-draw-io（可编辑 draw.io 架构与框图 M…** | MCP | 最受欢迎的开源 draw.io 对话绘图生态（37.7k★，Apache-2.0），提供钉版 MCP 服务器 @next-ai-drawio/mcp-server@0.4.16（已实测 16 个工具握手通过）以及 DS…<br>注意：这是系统架构图 / 流程图 / 框图工具，绝不是电气原理图或 PCB EDA 工具（无网表与 ERC/DRC） | DSH 原生 · Qoder 可配 · WB 可配 | [上游](https://github.com/DayuanJiang/next-ai-draw-io) | **L2** · Apache-2.0 |
| **Anthropic 官方办公文档技能集（PDF / DOCX / XL…** | Skill | Anthropic 公开的 Agent Skills 参考仓库（212k★），其中 pdf、docx、xlsx、pptx 与 internal-comms 均为 Apache-2.0 许可。提供结构化办公文档读写、公式…<br>注意：装前先去重：DSH 已内置 @deepseek-ai/dsh-skill-office，WorkBuddy 市场也自带办公插件，不要重复装… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/anthropics/skills) | **L1** · Apache-2.0（已逐目录核验） |
| **Mermaid 图表技能 + mermaid-cli（代码化流程图）** | Skill | 来自 softaworks/agent-toolkit（2.8k★，MIT）的纯指令 SKILL.md，无任何可执行脚本或外网请求，指导 Agent 编写高质量 Mermaid 流程图、时序图、状态机、ER 与甘特图；…<br>注意：仅用于软件/业务流程与系统框图，不能画专业电路原理图 | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/softaworks/agent-toolkit) · [文档](https://github.com/mermaid-js/mermaid-cli) | **L1** · MIT |
| **Microsoft Playwright CLI & MCP（浏览器自…** | MCP | 微软官方维护的浏览器自动化双形态方案：轻量 playwright-cli Skill（16.2k★）与标准 @playwright/mcp 服务（41.5k★），均为 Apache-2.0。支持真实 Chromium …<br>注意：网页内容与弹窗属于不可信外部输入，存在间接提示注入风险——严禁挂载日常已登录网银/邮箱的浏览器 profile | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/microsoft/playwright-mcp) · [文档](https://github.com/microsoft/playwright-cli) | **L1** · Apache-2.0 |
| **Matplotlib 科研数据可视化 Skill** | Skill | 出自 K-Dense-AI/scientific-agent-skills（61.7k★，MIT）的 matplotlib 专业绘图技能，涵盖出版级字体、误差棒、色盲友好配色、多子图排版与矢量 PDF/SVG 导出，完…<br>注意：不要整库克隆或 --all 全量安装 177 个技能（上下文会严重膨胀），只用 --skill matplotlib 单选抽取 | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/K-Dense-AI/scientific-agent-skills) | **L1** · MIT |
| **blender-skills（纯 SKILL.md 驱动 Blende…** | Skill | MIT 开源的 Blender 5.x Agent Skills 合集（7.5k★），通过本地脚本直接调用本机 Blender 执行建模、材质、灯光与渲染，无需安装常驻 TCP socket 的 GPL Blender…<br>注意：上游脚本引用了相对路径 skills/blender-core/scripts/run_in_blender.py，安装后需按实际目录路径… | DSH 可配 · Qoder 可配 · WB 可配 | [上游](https://github.com/EL4CTEO/blender-skills) | **L0** · MIT |
| **text-to-cad（参数化 3D 机械结构 CAD · STEP …** | Skill | 热门 MIT 开源参数化 CAD 技能（29.3k★），基于 Python build123d 建模并导出工业标准 STEP、STL、3MF、GLB 与 DXF，适合为硬件/PCB 配套设计 3D 打印外壳、支架和装配…<br>注意：属于机械结构 3D CAD，不能替代电子原理图/PCB 工具；产出图纸下发 CNC/加工厂前必须人工复核公差 | DSH 适配 · Qoder 适配 · WB 适配 | [上游](https://github.com/earthtojake/text-to-cad) | **L0** · MIT |

## Krittof 已验证 Fork 锚点

下列 Fork 与上游核验时 commit SHA 一致，作为稳定锚点；平时翻阅请优先看本清单，需要源码固定版本时访问对应 `tree/<commit>` 链接。完整说明见 [FORKS.md](FORKS.md)。

| 仓库 | 上游 | 已验证 Fork | 锁定 Commit | 验证级别 |
|---|---|---|---|---|
| `dsh-image-gen` | [shanliuling/dsh-image-gen](https://github.com/shanliuling/dsh-image-gen) | [Krittof/dsh-image-gen](https://github.com/Krittof/dsh-image-gen) | `3d734c39a3e8` | L2 |
| `mcp-image` | [shinpr/mcp-image](https://github.com/shinpr/mcp-image) | [Krittof/mcp-image](https://github.com/Krittof/mcp-image) | `d42edd0ff861` | L2 |
| `nanobanana-mcp-server` | [zhongweili/nanobanana-mcp-server](https://github.com/zhongweili/nanobanana-mcp-server) | [Krittof/nanobanana-mcp-server](https://github.com/Krittof/nanobanana-mcp-server) | `d75e3046dde5` | L2 |
| `seedream-mcp` | [tengmmvp/Seedream_MCP](https://github.com/tengmmvp/Seedream_MCP) | [Krittof/Seedream_MCP](https://github.com/Krittof/Seedream_MCP) | `fb03e18849be` | L2 |
| `tscircuit-skill` | [tscircuit/skill](https://github.com/tscircuit/skill) | [Krittof/tscircuit-skill](https://github.com/Krittof/tscircuit-skill) | `a3e7a6aa89c3` | L3 |
| `kicad-mcp-server` | [mixelpixx/KiCAD-MCP-Server](https://github.com/mixelpixx/KiCAD-MCP-Server) | [Krittof/KiCAD-MCP-Server](https://github.com/Krittof/KiCAD-MCP-Server) | `069e08bf48f4` | L2 |
| `kicad-happy` | [aklofas/kicad-happy](https://github.com/aklofas/kicad-happy) | [Krittof/kicad-happy](https://github.com/Krittof/kicad-happy) | `84dd153ff6bb` | L2 |
| `easyeda-agent` | [zhoushoujianwork/easyeda-agent](https://github.com/zhoushoujianwork/easyeda-agent) | [Krittof/easyeda-agent](https://github.com/Krittof/easyeda-agent) | `add9e801a335` | L2 |
| `diagram-design` | [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) | [Krittof/diagram-design](https://github.com/Krittof/diagram-design) | `aadb0331b392` | L3 |

## 外部高质量清单导航

持续补充中。

## 延伸工具箱：AI 自动化运维与托管

针对“将来上线网站与机器后，怎样让 AI 受控地协助托管和运维”：核心结论是优先用 **GitOps PR 门禁 + 预写 Runbook（Ansible 等）+ 异机监控告警**，AI 负责根因摘要与生成修复 PR，**不要直接给 LLM 裸 root SSH**。

完整方案对比、三阶段落地路线与安全护栏见 [AI 自动化托管调研与选型](guides/AI自动化托管调研与选型.md)。

| 工具 | 角色 | 形态 | 一句话定位 | 注意事项 |
|---|---|---|---|---|
| [Uptime Kuma](https://github.com/louislam/uptime-kuma) | 监控告警 | 开源 | 轻量易用的自托管黑盒监控面板，支持 HTTP(s)、TCP、Ping、关键字、证书到期等检查及 Telegram/飞书/Webhook 等通知渠道，适合作为个… | 自托管软件免费（MIT），但仍需一台与被监控目标故障域分离的常开机器运行；它只做外部探活与告警触发，不做主机内部指标与… |
| [Healthchecks](https://github.com/healthchecks/healthchecks) | 监控告警 | 开源 | 通过任务完成后主动 HTTP 上报 ping 来判断任务是否按时运行、超时或失败，能发现普通端口探活看不到的‘进程活着但逻辑卡死/定时器未触发’问题；支持自托… | 自托管版开源免费；官方托管 healthchecks.io Hobbyist 免费档为 $0/月、限 20 个监控任务… |
| [Ansible](https://github.com/ansible/ansible) | 自动化执行 | 开源 | 基于 SSH（Windows 可配 WinRM/OpenSSH）的无代理自动化工具，把补丁、配置、容器部署和重启封装成幂等 playbook，让 AI 的建议… | 社区版开源免费；AI 运维中必须配合非 root 账号、sudoers 白名单包装脚本和 --check/--diff… |
| [n8n](https://github.com/n8n-io/n8n) | 自动化执行 | 商业/闭源 | 节点式工作流自动化平台，擅长把 Uptime Kuma/Prometheus Webhook、HTTP 请求、消息通知（Telegram/Slack/邮件）、… | 源码可见但非 OSI 开源：自托管 Community Edition 许可费为 $0，仅限个人/非商业或企业内部用途… |
| [Coolify](https://github.com/coollabsio/coolify) | GitOps/部署 | 开源 | 在自有 VPS 上提供类 Vercel/Heroku 的部署体验，支持静态站、Docker Compose、全栈应用与数据库的 Git 集成自动部署、反向代理… | 自托管全功能免费（Apache-2.0）；Coolify Cloud 托管控制面约 $5/月基础价（含连接 2 台服务… |
| [Kamal](https://github.com/basecamp/kamal) | GitOps/部署 | 开源 | 无重型 Web 控制面的部署工具，通过配置声明镜像、主机、健康检查与反向代理（Traefik/Kamal Proxy），经 SSH 在自有 VPS 上滚动替换… | 开源免费（MIT）；它管理容器部署而非整机安全补丁或复杂有状态数据库迁移，应用回滚不等于数据库 schema 自动回滚… |
| [HolmesGPT](https://github.com/HolmesGPT/holmesgpt) | AI SRE | 开源 | Apache-2.0 的 Agentic SRE 调查代理，内置 Prometheus、Grafana、Loki、Kubernetes、Docker、Zabb… | Agent 引擎 Apache-2.0，但官方明确区分了 Robusta 商业平台提供的 Slack/Teams 机器… |
| [K8sGPT](https://github.com/k8sgpt-ai/k8sgpt) | AI SRE | 开源 | 先用内置 SRE 规则分析器（Pod、Service、Deployment、PVC、Node 等）扫描 K8s 集群异常，再按需调用 LLM 解释与给建议（-… | 仅面向 Kubernetes 场景，不适合纯 Docker Compose 的普通 VPS；官方 README 明确提… |
| [Grafana MCP Server](https://github.com/grafana/mcp-grafana) | MCP 工具 | 开源 | Grafana Labs 官方开源 MCP 服务，支持 Prometheus/Loki/Alerting/Dashboard 等多类工具，提供 --disab… | 开源免费（Apache-2.0），适用于自托管 Grafana 和 Grafana Cloud；MCP 只是工具协议，… |
| [Cloudflare API MCP Server](https://github.com/cloudflare/mcp) | MCP 工具 | 开源 | Cloudflare 官方推荐的广域 API MCP，使用 Code Mode 将约 2,500 个 API 端点收敛为少量搜索/执行工具（README 示例… | 服务器代码 Apache-2.0，但调用的是 Cloudflare 云服务（Pages/Workers/DNS 等资源… |

## 安全与使用须知

1. **警惕恶意 Skill 供应链投毒**：近期曾出现针对 `skills` 生态热门榜单的窃密投毒事件（LeaderboardCoup）。不要仅凭排行榜一键安装陌生技能；本清单优先给出 `owner/repo` 与 40 位 commit SHA，安装前请核对仓库归属与代码。
2. **DSH 凭据引用**：DSH 的 stdio MCP 子进程会清洗继承环境中的 `*_API_KEY` 等变量，建议在 DSH 凭据库中配置引用名并使用 `${credential:REF}`，不要把明文 Key 写进可分享的 patch 文件。
3. **WorkBuddy 桌面路径**：桌面端读写 `~/.workbuddy/mcp.json`（不带点）与 `~/.workbuddy/skills`，不要与 CodeBuddy CLI 的 `.mcp.json`（带点）混淆。
4. **Qoder 根目录 Skill 安装**：部分 Qoder CLI 版本对根目录直接放 `SKILL.md` 的 Git 仓库裸装会生成随机目录名；建议使用子目录 `--path`、固定 commit 的 skills 工具或手动放入对应技能目录。
5. **许可证边界**：本清单整理文字与元数据采用 MIT 许可证；**清单所链接的各项目遵循其各自原始许可证**（含 MIT、Apache-2.0、GPL-3.0、AGPL-3.0 及专有 source-available 条款等），商用或再分发前请以各项目仓库 LICENSE 正文为准。
6. 机器可读完整数据见本仓库 [catalog.json](catalog.json)。
