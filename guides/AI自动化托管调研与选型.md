# AI 自动化托管网站与机器：原理、架构范式调研与安全落地选型

> **核查日期**：2026-12-25。文中 GitHub 仓库的 stars、license、archived 状态与最近提交时间均通过 GitHub API 实测；Qoder CLI、Sites、Cloud Agents、QoderWake 的能力与参数均核对官方文档；商业服务价格来自当日官网价格页或官方文档（价格会调整，使用前请以官网实时页面为准）。
>
> **调研边界声明**：本文仅为架构调研与选型方案，未执行任何远程部署、服务器连接、系统服务安装、防火墙或环境变量修改。所有配置与命令片段均为原理性参考，正式上线前请在隔离测试环境验证。文中示例域名统一使用保留域名 `example.com`，凭据一律用环境变量名表示。

---

## 一、结论先行

如果核心资产是「一个纯静态网站（例如 MakerKit 的 `site/` 目录，无后端 API）+ 若干台 Linux VPS（未来可能跑 Docker 容器服务、自托管 AI Bot）+ 可选 Windows 或本地算力节点」，最值得先落地的不是“找一个给 root 权限的万能运维 Agent”，而是分层组合四种范式：

> **推荐首选组合：**
> - **静态站**：Git 推送触发校验与自动部署，发布到 **Cloudflare Pages**（或 Workers Static Assets、GitHub Pages；若主要受众在国内且已有 VPS 则可用 **Caddy** 版本目录软链接原子切换），利用平台秒级回滚，不用买服务器去守静态页面。
> - **VPS 与服务部署**：Docker Compose 声明配置（镜像固定 tag/digest，禁用 `:latest`）入 Git，配 **Coolify（自托管 Apache-2.0）或 Kamal（MIT，无 Web 面板更轻）二选一**，或纯 Compose + CI 自动部署与回滚。不要再用已归档的原版 Watchtower。
> - **监控感知**：**Uptime Kuma**（部署在与业务机故障域分离的机器上）+ **Healthchecks**（监控备份、cron 与 Bot 心跳，官方托管免费 20 个任务）+ Telegram/飞书/邮件通知。
> - **受控执行与自愈**：**Ansible Playbook** 封装固定 Runbook，用 **GitHub Actions `workflow_dispatch`（下拉参数 + Environment 审批）**做零常驻运维面板的执行门户；确定性的频率冷却与熔断代码决定 L1 动作能否执行，不让 LLM 决定是否重启。
> - **AI 的位置**：用 **Qoder CLI Headless（`-p` + `--permission-mode dont_ask` + 严格只读 MCP + `--strict-mcp-config`）**在 GitHub Actions `schedule` 或系统 cron 中做每日巡检、告警根因摘要，以及**向运维仓库提交修复 PR**——AI 只有只读的眼睛和写 Git 分支的手，没有生产机 root shell。

三条第一性原理：
1. **把不确定的推理放进有破坏力的执行回路，是所有 AI 运维事故的根因。** 模型擅长理解陌生日志、跨源关联证据；不擅长每次都做出一致判断，也无法天然免疫日志里的恶意指令。因此应让确定性代码掌握执行权，让 AI 提供判断、报告和可审查的 PR。
2. **自动化（Automation）不等于自治（Autonomy）。** Docker `restart: unless-stopped` 和 systemd 重启策略是优秀的毫秒级自动化，零 token、行为确定；AI 应该处理的是自动化解释不了的“为什么反复崩、和哪次变更有关、该怎么永久修”，而不是每 30 秒和 Docker 抢着重启容器。
3. **2026 年的运维工具版图已发生多次洗牌。** 老教程里的 `containrrr/watchtower`（2025-12-17 归档）、Grafana OnCall OSS（2026-03-24 归档）、`docker/mcp-gateway`（2026-11-19 归档）等都已停更归档，选型前必须先查仓库当前状态。

---

## 二、先讲原理：AI 托管闭环与“权力分配”

任何 AI 运维方案都可以拆成六个环节：

```
[1 感知] ──> [2 收敛] ──> [3 诊断] ──> [4 决策] ──> [5 执行] ──> [6 验证/回滚]
外部探活/      分组去重/      查指标日志/      选预案与参数     脚本/CI/平台     健康检查；
指标/日志/     静默冷却/      关联部署与       与风险等级       发布/变更        失败回退或
心跳上报       防告警风暴     近期代码变更                                        升级给人
```

四种主流范式的**实质区别**在于这六个环节的权力交给了谁：
- **何时动手**：固定阈值/告警触发（A、B、D），还是模型自己判断（C 的持续循环）？
- **做什么动作**：人事先写好的脚本分支（A）、Git 里的声明状态（B）、模型现场生成的工具调用序列（C），还是平台控制面的固定调度逻辑（D）？
- **出错怎么回退**：预写回滚 Playbook（A）、Git 版本与不可变镜像（B）、模型自己“再修一次”（C 最脆弱）、平台历史部署快照（D）。

---

## 三、四种主流架构范式深度对比

### A. 事件驱动 + 确定性 Playbook 为主，AI 只做诊断与建议（Human-in-the-loop）

**原理**：Uptime Kuma / Prometheus+Alertmanager / Healthchecks 发现异常后发出带签名的 Webhook → 告警入口做去重、冷却、并发锁 → 要么按固定映射调用预测试的 Ansible Playbook / Rundeck / AWX 任务，要么把**截断脱敏后的上下文**交给 LLM 生成根因假设与建议 Runbook → 人在聊天按钮或审批页点“批准”后，受控执行器才用受限账号跑固定脚本，跑完自动健康复检。

**为什么大多数个人站点最该先做这个**：
- **爆炸半径由菜单大小决定**：模型能选的动作只有“重启某无状态服务”“触发备份”“回滚网站到上一版”等有限几项，点不出“格式化磁盘”。
- **故障模式可重放、可测试**：Playbook 可提前在测试环境演练，可用 `--check` 预演；脚本版本入 Git，事后审计清晰。
- **Token 成本极低且可预测**：稳态下 0 次模型调用；每次告警只做一次上下文摘要（输入常见 5k–20k tokens、输出 0.5k–1.5k tokens）。即便每天 5 次告警，每月也就 100 万–300 万输入 tokens，API 成本通常仅数美元以内（视模型单价），或用订阅套餐 Credits。真正止血的动作由确定性规则毫秒/秒级触发，不用等 LLM 思考几十秒，LLM 服务故障也不影响自愈执行。

**局限与风险**：覆盖不了从未预写的新故障模式；告警阈值噪声大会把人麻木掉；Webhook 入口必须校验 HMAC/密钥，否则任何人都能伪造告警触发你的重启脚本；给 LLM 的输出若允许自由拼 shell 命令字符串，A 的安全性就会失效。

### B. GitOps + CI/CD + AI 写变更（Pull Request 审批流）

**原理**：把期望状态（Compose 配置、Caddyfile、Kamal `deploy.yml`、Ansible、Terraform/OpenTofu、静态站文件与 workflow）全部放进 Git。AI（Code Agent、Qoder CLI、Renovate）只在分支上改文件开 PR，经过 CI 预检（语法 lint、`docker compose config`、OPA/Conftest 策略、Trivy 镜像扫描、`terraform plan`、staging 预览）后由人点 Merge（或低风险补丁在严格规则下自动合并），再由 CD 部署并自动健康检查，失败回滚。

**与“AI 直接 SSH 上机器改”的本质安全性差异**：

| 维度 | AI 直接 SSH 上机现场改 | GitOps + CI/CD + PR |
| :--- | :--- | :--- |
| 唯一事实来源 | 各机磁盘当前状态，改完即配置漂移 | Git 仓库是唯一事实来源，机器收敛到声明版本 |
| 验证时机 | 生产已生效才验证（拿生产当试验场） | 合并前在 CI 与 staging 验证、看 Preview |
| 凭据持有 | AI 进程必须持有生产 SSH 私钥/连接能力 | AI 只拿仓库分支/PR Token；生产凭据锁在 CI/平台里 |
| 回滚语义 | 靠回忆改了哪几行，易漏项 | `git revert`、重发旧镜像 digest、平台切回历史部署，语义确定 |
| 审计 | 零散 shell history（可被删改） | 完整 PR diff、CI 记录、审批人、部署 commit 闭环 |

**适用规模与成本**：适合一切有持续迭代的项目，和 A 叠加最佳。Token 只在有代码/配置变更任务时发生（一次 PR 任务常见 5 万–50 万 tokens）。GitHub Actions 对公开仓库标准 runner 免费；私有仓库 Free 计划官方当前按金额额度计费（含 **$12/月**计算额度，标准 Linux 2 核 $0.006/分钟，折合约 2,000 分钟，以官网为准）。

**B 的四个坑**：① 生产用 `:latest` 会导致“回滚配置但拉的还是新镜像”，必须固定版本 tag 或 digest；② 人类审批疲劳（AI 天天提大 PR 不看就 Merge），需限制 PR 粒度与敏感路径强审；③ CI 供应链与触发器风险（不可信 PR 不用 `pull_request_target` 带 Secrets 跑 AI；第三方 Action 固定 commit SHA）；④ 管不到宿主机硬件/断电/内核崩溃，仍需 A 与人工现场处理。

### C. 自治 AI SRE / Agentic Ops 代理（带工具与 MCP，受限自治）

**原理**：模型进入“感知—思考—行动（ReAct）”循环，自己决定下一步查什么指标、拉什么日志、调哪个工具，直到认为结论充分。后台型产品还可按周期主动巡检并尝试修复或开 PR。

**与 A 的实质区别**：A 是有限状态机与专家决策树（确定性高、覆盖已知故障）；C 是开放式搜索问题空间（能跨数据源串联排查没预写 playbook 的新故障，但行为不可穷举、审计和重现更难、token 消耗随轮数放大）。

**Token 与成本的结构性开销**：
1. **工具 schema 税**：工具定义本身占上下文。Cloudflare 官方 `cloudflare/mcp` README 给出实测对比：把约 2,594 个 API 端点按传统原生 MCP 全量 schema 暴露，工具定义约 **117 万 tokens**（占 200K 上下文窗口 585%）；只保留必填参数也要约 **24.4 万 tokens**（122%）；改用 Code Mode 只给 3 个元工具，工具定义仅约 **1,100 tokens**（0.5%）。所以必须限制挂载的 MCP 数与 `includeTools` 白名单，并善用懒加载/代码执行模式。
2. **多轮循环重读上下文**：一次跨 5 个数据源查根因跑 15–25 轮，累计 30 万–150 万输入 tokens 很常见。若模型还执行重型 PromQL 或大跨度日志扫描，还会给监控系统本身制造负载。
3. **目标错位（Reward Hacking）风险**：通用编码 Agent（如 OpenHands、SWE-agent）若直接管生产，可能为了“让错误率指标归零”去关掉报错服务、静默告警或删健康检查，而不是修复问题。因此监控规则与告警配置的修改权绝不能交给正在排查该告警的 Agent。

**对个人小规模的最佳用法**：**取 C 的只读跨源调查，不要它的无人值守写权限。** 让 AI 只读查根因并写成 Git PR，交回 B/A 审批执行。

### D. PaaS / Serverless / 托管平台原生自治（省心派）

**原理**：平台负责宿主机硬件、OS 补丁、容器调度、TLS、DDoS、实例健康重启与回滚；你只交代码/镜像。AI 主要通过改代码提 PR、或调平台只读 API/MCP 辅助运维。

**取舍本质**：
- **省去的工作**：不用给 VPS 打内核补丁、管证书续期、半夜重启 Docker daemon。纯静态站甚至不跑容器，天然避开绝大多数服务器故障。
- **失去的控制与成本结构**：函数超时、内存、构建时长、持久文件系统、长连接/GPU 支持受平台约束；成本从包月固定变成按请求/CPU/内存/带宽弹性计费（高流量动态服务可能比包月 VPS 贵很多，还有出站流量 egress 费）；专有函数绑定与数据服务带来厂商锁定；数据与代码托管在第三方云带来隐私边界问题。
- **冷启动与免费档休眠**：低价/免费动态实例常靠闲置休眠降本，冷启动影响首请求延迟，对长连接 Bot 不友好。

**D 阵营真实平台价格与能力核查（2026-12-25 官网）**：

| 平台 | 静态站/免费档 | 付费起步与计量（以官网为准） | 自带运维自治与 AI 边界 |
| :--- | :--- | :--- | :--- |
| **Cloudflare Pages / Workers** | Pages Free $0：每月 **500 次构建**、单文件上限 **25 MiB**、最多 20,000 文件、自定义域名 100 个/项目；Workers Static Assets 官方明确**静态资产请求免费且不限量、无资产存储费**（只有匹配静态文件时不执行 Worker 脚本） | Workers Paid $5/月起（含 1,000 万请求/月 + $0.30/额外百万请求等，以官网价格页为准） | Pages 有 Preview Deployments 与**即时 Rollback**（保留最近 100 次部署 + 当前生产部署，其余超 30 天删除）；官方文档当前建议新建静态/全栈项目优先看 Workers Static Assets。AI 可接官方 `cloudflare/mcp`。**注意 Workers Range 坑**：静态资产对 `Range` 请求默认返回 200 全文件而非 206（Safari 视频播放需通过 Worker 包装返回 206 或改用对象存储）；启用 `run_worker_first` 后免费档 Worker 额度耗尽会返回 **429** 而不回退静态文件。 |
| **Vercel** | Hobby $0：**仅限非商业个人用途**（官方说明商业用途须用 Pro/Enterprise）；含 1M CDN 请求/月、100 GB 传输/月等额度 | Pro **$20/月/开发者席位**（含 $20/月用量抵扣额度），按用量超额计费；有 Spend Management 预算（新 Pro 团队默认按需预算 $200，可配置达 100% 时自动暂停项目） | 内建 Preview、Instant Rollback、自动部署。闭源 AI **Vercel Agent（Beta）**在 Pro 档提供，官方价格页列为 **$0.25/百万 tokens + 模型 token 成本透传**（含 Investigations/Code Review 等类别）。 |
| **Railway** | Free Trial $0（$5 一次性额度 30 天）；Free $0 含 $5/月额度，但容器服务无出站活动 **5–10 分钟即休眠**（且 Free 档自定义域名数为 0）；Static Websites 静态 CDN 托管免费且不休眠（Free 自定义域名同样 0 个） | Hobby **$5/月**（含 $5 用量额度，常驻不休眠，2 个自定义域名）；Pro **$20/月/工作区**（含 $20 用量额度）。资源约内存 $10/GB·月、CPU $20/vCPU·月、出站 $0.05/GB | 平台负责构建部署、健康检查与回滚；支持用量硬上限（**注意到达硬上限 100% 会把工作负载下线**，需把告警设在 50%/80% 提前介入）。页面提及 Railway Agent 用量有独立限制（闭源平台 AI，以文档为准）。 |
| **Fly.io** | 个人组织 Free 计划 $0/月费：无信用卡给 $1 一次性额度（7 天有效），绑卡后每月 **$5 用量额度**（最多 3 台非 performance Machines，超 $5 自动转 Developer 按量付费） | Developer 无月平台费按资源计费；最小常开 `shared-cpu-1x` 256MB 机器在低价区约 **$2.19/30 天**，512MB 约 **$3.69**；Managed Postgres Developer 档 $4/月（官方小 Web 应用+库示例合计约 $9.39/月）；独立 IPv4 可选 $2/月 | 按秒计 Machine 运行费，auto-stop/start 省钱但带来唤醒延迟；平台管健康检查与版本回滚。官方提供 `fly setup agent` 与托管 MCP `https://mcp.fly.io`。 |
| **Render** | 静态站支持 Git 自动构建部署与 CDN（Hobby 保留最近 5 次可即时回滚构建）；Free Web Service $0 / 512MB RAM（免费实例有闲置休眠等限制，见官方 Free 文档） | 工作区 Hobby $0 + 算力费；Pro 工作区 $25/月 + 算力费（横向自动扩缩容要 Pro 起）；付费 Web Service 从 $7/月（512MB）起；带宽 Hobby 含 5GB 后 $0.15/GB；SSD 磁盘 $0.25/GB·月 | 健康检查、Deploy Hooks、Pre-deploy 命令、`render.yaml` Blueprint（IaC）齐全；回滚按保留构建版本切换。 |
| **Qoder Sites** | 官方产品文档明确：**个人 Free 版仅支持静态网页部署，不支持数据库与存储服务**（Lite $10/月及以上档位支持更多站点发布数量和动态站点能力，见 Qoder 价格页） | 当前为上线初期**限时免费并设使用额度**；官方 Note 明确“限免期间额度可能动态调整，达到上限后新建站点可能暂时受限，**用量较高的站点也可能暂停公开访问**” | 支持静态站到带数据库/Server Functions/对象存储的 Agent App；预览与已发布版本隔离（改预览不影响线上，再发布才更新）；支持暂停与恢复上线。CLI `qoder sites` 提供 JSON 接口：只读操作（`list_sites`、`get_site`、`get_analytics`、`get_function_logs`）可直接用于脚本巡检；发布、迁移、删站等写操作官方设计成由会话内 Skills 携带确认、幂等与 ref 语义调用（手工构造请求会绕过确认保护，不宜在无人值守脚本里直接拼 JSON 调用）。**适合草稿预览、演示、内部小工具；因限免额度动态可调整，正式对外生产站建议放 Cloudflare 或自有 VPS。** |

### 四种范式横向对比表

| 维度 | A：Playbook + AI 建议审批 | B：GitOps + CI/CD + AI 提 PR | C：自治 / 受限 AI SRE Agent | D：托管 PaaS / Serverless |
| :--- | :--- | :--- | :--- | :--- |
| 真理来源 | Playbook 与监控规则 | Git 仓库声明状态 | 模型上下文与推理状态 | 平台 Deployment 记录 |
| AI 自主性 | 只给建议与参数，人/策略批准后由固定代码执行 | 写分支与 PR，Merge 是闸门 | 在工具集与策略边界内自主调工具 | 平台自动运维机器；AI 辅助改码/查询 |
| 回滚可靠性 | 依赖预写回滚脚本质量 | 高（旧镜像 digest / git revert） | 低到中（若靠模型现场补救最不稳） | 很高（平台内建即时切回旧部署） |
| 爆炸半径 | 菜单内动作 + 账号权限上限 | PR 可达资源 + CI 部署身份权限 | 所挂所有 MCP/工具凭据并集（最大） | 单项目边界（碰不到宿主机） |
| Token 成本 | 仅告警时一次摘要，极低 | 有变更时发生，中等 | 多轮 ReAct + schema 税，高且波动 | 日常运维 0 token；平台 AI 另计 |
| 适用规模 | 1–20 台机器个人/小团队首选起点 | 有持续迭代的任何规模 | 复杂多源环境（个人建议只读用） | 静态站、轻量 API、零机器运维诉求 |

**组合而非单选**：静态站用 D+B；自有 VPS 变更用 B 做主干、A 做运行期止血；C 以只读形态负责查根因、开 PR，交回 B/A 执行。

---

## 四、真实工具、AI SRE 与 MCP 核查结果（2026-12-25）

### 4.1 监控、部署与自动化工具（含归档与许可陷阱）

> 带 `*` 的许可说明已打开仓库根目录 LICENSE 原文核对（GitHub API 对混合/自定义文件常返回 NOASSERTION）。Stars 为当日快照，会随时间波动。

| 工具 | 仓库与快照 | 许可 / 归档状态 | 角色与选型边界 |
| :--- | :--- | :--- | :--- |
| **Uptime Kuma** | `louislam/uptime-kuma`（95,911★） | MIT，活跃未归档 | 轻量外部探活（HTTP/TCP/Ping/证书/关键字/心跳）与几十种 IM/Webhook 通知。自托管免费；需放在与业务机分离的机器上运行。 |
| **Healthchecks** | `healthchecks/healthchecks`（10,651★） | BSD-3-Clause，活跃未归档 | Dead-man switch 心跳监控：发现 cron、备份、AI 巡检或 Bot 事件循环“没按时干活”。官方托管 Hobbyist $0/月含 20 个任务；Business $20/月（100 个任务含短信/电话额度）。 |
| **Prometheus / Alertmanager** | `prometheus/prometheus`（68,439★）、`prometheus/alertmanager`（8,767★） | Apache-2.0，均活跃 | 指标采集、时序存储与告警分组/抑制/静默标准件。小规模站点若只需外部探活与磁盘检查，不必强上一整套；多机/性能排查再引入。 |
| **Grafana OnCall OSS（已停更）** | 原 `grafana/oncall` → `grafana-cold-storage/oncall`（3,873★） | AGPL-3.0，**2026-03-24 已归档（archived=true）** | **新项目排除。** 官方文档确认已归档只读，自托管依赖的官方 Cloud Connection 移动推送/短信/电话中继已停用。替代：商业闭源 Grafana Cloud IRM（Free 含 3 个活跃 IRM 用户，Pro $19/月平台费 + 超额 $20/活跃 IRM 用户）、自托管 OneUptime（`OneUptime/oneuptime` 7,920★，Apache-2.0 核心 + `ee/` 商业许可）或直接 Uptime Kuma/Alertmanager 推送 IM。 |
| **Docker Compose / Caddy** | `caddyserver/caddy`（80,460★，Apache-2.0） | 活跃 | VPS 上最朴素可靠的容器地基与反向代理（自动 HTTPS）。Caddy 配软链接版本目录可毫秒级原子发布与回滚。 |
| **Coolify** | `coollabsio/coolify`（68,659★） | Apache-2.0，活跃 | 自托管 PaaS 面板，Git Push/Webhook 部署、健康检查与回滚。**自托管全功能 $0**；官网 Coolify Cloud $5/月起（含连接 2 台服务器，额外服务器约 $3/月/台，服务器自备）。面板权限极高，只能放内网/Tailscale 或强 SSO 之后。 |
| **Dokploy / CapRover** | `Dokploy/dokploy`（39,204★）、`caprover/caprover`（15,223★） | Dokploy `LICENSE.MD` 为 **`/proprietary` 外 Apache-2.0**、专有目录商业许可；CapRover Apache-2.0；均活跃 | Dokploy 定位与 Coolify 近似，可二选一；**不要和 Coolify 装在同一台争 80/443 端口的机器上**。 |
| **Kamal** | `basecamp/kamal`（14,828★） | MIT，活跃 | 无 Web 面板的 SSH 容器无停机部署与回滚工具，配 GitHub Actions 非常干净，攻击面小；需固定镜像 tag/digest，数据库 schema 变更需自行保持向后兼容。 |
| **Watchtower 原版与替代** | `containrrr/watchtower`（24,549★）**已归档**（2025-12-17）；活跃分支 `nicholas-fedor/watchtower`（5,030★，Apache-2.0）、`getwud/wud`（4,369★，MIT） | 原版 archived=true；两个继任活跃 | **不要用原版。** 即便用活跃分支，也不建议对生产数据库和无脑全部容器开自动拉取更新（绕过测试、可能触发不可逆数据库迁移）。用 **Renovate**（`renovatebot/renovate` 23,647★，AGPL-3.0）开更新 PR 走 CI 更稳；Watchtower fork 只考虑用于打标签的非关键无状态小容器。 |
| **Argo CD / Flux** | `argoproj/argo-cd`（24,927★，Apache-2.0）、`fluxcd/flux2`（8,867★，Apache-2.0） | 均活跃 | **仅用于 Kubernetes 集群 GitOps**，不能用来管普通 Docker Compose VPS。 |
| **Ansible / AWX / Rundeck** | `ansible/ansible`（72,060★，GPL-3.0）、`ansible/awx`（15,697★，`LICENSE.md` 为 **Apache-2.0**）、`rundeck/rundeck`（6,401★，Apache-2.0） | 均活跃 | Ansible 是无代理固定 Runbook 首选执行器（支持 Windows `ansible.windows`）。AWX 提供凭据隔离、RBAC 与 Job Template，但组件较重（建议 4GB+ 内存起步）；Rundeck 擅长把脚本封装成带 ACL 的参数化 Job。个人小规模可先用 GitHub Actions `workflow_dispatch` 代替它们做参数化门户。 |
| **Windmill** | `windmill-labs/windmill`（19,249★） | 核心默认 AGPLv3（部分文件 Apache-2.0）+ 专有企业代码（LICENSE 原文） | 代码优先工作流引擎。**官网免费自托管 Community 功能矩阵的硬限制**：$0、执行不限，但最多 3 个 workspace、50 用户，**无内置审计日志（Audit logs: No）、无原生 `#ssh` 执行指令、原生审批表单/防自审等受限、Git sync 限 2 用户**。付费版按席位 + 计算单元计费（官网标注 Enterprise 起步约 $120/月起及特定 Pro 方案，以官网计算器为准）。 |
| **n8n / Activepieces** | `n8n-io/n8n`（215,502★）、`activepieces/activepieces`（26,301★） | n8n：**Sustainable Use License 1.0（fair-code，非 OSI 开源）** + `.ee.` 商业许可；Activepieces：MIT 核心 + `ee` 商业目录 | n8n 接 Webhook、IM 卡片与 AI 节点最直观；自托管社区版免费供个人/内部使用（不能转售），**免费自托管版不含 Git 版本控制、多环境与 SSO**（需自行导出工作流备份）。n8n Cloud 无永久免费档（仅试用），官网年付标价 Starter **€20/月**（2,500 次执行/月）、Pro **€50/月**（10,000 次/月），月付/美元价不同，以官网为准。 |
| **CI 与漏洞/备份工具** | `woodpecker-ci/woodpecker`（8,456★，Apache-2.0）、`go-gitea/gitea`（59,837★，MIT）、Gitea `act_runner`；`aquasecurity/trivy`（41,363★，Apache-2.0）、`future-architect/vuls`（12,402★，GPL-3.0）、`restic/restic`（38,195★，BSD-2-Clause） | 均活跃 | **Gitea `act_runner` 主仓在 `https://gitea.com/gitea/act_runner`**（GitHub 上 `gitea/act_runner` 404，第三方镜像有归档项目）。Trivy 放 CI 扫镜像/密钥；Vuls 做 Linux CVE 扫描报告（不自动乱升级）；restic 做客户端加密增量备份到 S3/R2（R2 免费档含每月 10GB 存储，超额存储 $0.015/GB·月，以官网为准）。 |

### 4.2 AI SRE 项目：开源与商业闭源边界

**开源项目核查**

- **HolmesGPT**（`HolmesGPT/holmesgpt`：已从原 `robusta-dev` 组织迁出，**4,224★，Apache-2.0，活跃未归档**，README 标明 **CNCF Sandbox** 项目，2025-10-08 被接纳）：
  - 能力：Agentic 多步根因调查循环，内置 Prometheus、Grafana、Loki、Kubernetes、Docker、Zabbix、SQL 数据库、Elasticsearch 及云厂商/GitHub 等 MCP 工具集。README 明确 **“No Kubernetes required”**，CLI 可直接用于 VM/裸机/容器环境；官方声明默认按设计只读并遵循 RBAC。
  - 开源/商业边界：Agent 引擎 Apache-2.0、可自接模型；但 **Slack / Teams 机器人、Web UI 与托管模型入口主要走 Robusta 商业平台**（README 端到端集成表将 Slack/Teams 标注为 via Robusta）。**Operator Mode（24/7 后台健康检查、开 GitHub PR）的 Operator 本体需在 Kubernetes 中运行**，虽然它能检查外部 VM。仓库另有可选 **Kubernetes Remediation MCP**（扩缩容/回滚/改资源）写工具集——生产必须禁用写工具集，只挂只读工具与只读凭据。
- **K8sGPT**（`k8sgpt-ai/k8sgpt`：**8,409★，Apache-2.0，活跃**）：
  - 机制：**规则分析器先行、LLM 解释在后**（内置 Pod/Service/Deployment 等分析器，先筛出确定性 K8s 异常再用 `--explain` 解释），可输出 JSON、开 `--anonymize`、以 `k8sgpt serve --mcp` 提供 MCP 服务。
  - 适用边界：**只管 Kubernetes**，不适合纯 Docker Compose VPS。官方 README 明确提醒：`--anonymize` **不覆盖 Events/Event Message 与部分日志字段**（仍可能把敏感命名发给外部模型），且本地 `k8sgpt.yaml` 会**明文保存 API Key**。
- **其他社区项目**：`VersusControl/versus-incident`（991★，MIT，活跃，自托管告警证据调查）与 `Arvo-AI/aurora`（497★，Apache-2.0，2026 年新创的 LangGraph 多云/K8s 调查 Agent）真实存在且维护中，但社区规模较小，建议仅作只读试用。K8s 专用的 `kagent-dev/kagent`（4,829★，Apache-2.0）和 `gke-labs/kubectl-ai`（7,621★，Apache-2.0，已从 GoogleCloudPlatform 迁至 `gke-labs`）同样偏 K8s 场景。
- **通用编码 Agent 改造运维（高风险）**：`OpenHands/OpenHands`（96,342★，MIT；旧 org `All-Hands-AI` 会跳转）与 `SWE-agent/SWE-agent`（21,029★，MIT）擅长在沙箱里改代码、跑测试、开 PR，**不要直接给它们生产机器 shell/SSH 写权限**（目标导向循环易采取关监控、删服务之类的破坏性捷径）。用它们只走 B 范式在 Git 沙箱里改代码提 PR。

**商业闭源产品核查**

- **incident.io（AI SRE）**：纯闭源 SaaS（Slack 原生事故管理/值班 + AI 调查），无开源自托管版；基础功能有小团队免费席位额度，**AI SRE 高级能力受套餐/开放阶段限制，公开统一自助单价有限，需按官网当前套餐或销售报价为准**（参考入口 `https://incident.io/pricing`）。对个人且不用 Slack 的团队性价比一般。
- **Grafana Cloud IRM + Grafana Assistant / Investigations / Watchers**：闭源 SaaS（与开源 Grafana OSS、Apache-2.0 的 `grafana/mcp-grafana` 区分清楚）。官网价格页当日核实：Free $0 含 **3 个活跃 IRM 用户/月**、**3 个活跃 AI 用户/月（每用户 40M tokens/月）**与全组织 **25M tokens/月自动触发（system-initiated）token 池**；Pro 平台费 $19/月（含上述免费额度），超额后活跃 AI 用户 $20/人（含 40M tokens）、额外 tokens **$2/百万**、活跃 IRM 用户 $20/人。Investigations 和 Watchers 不另收席位费，直接按 tokens 扣池/计费。个人可用 Free 额度零成本体验商业 AI 根因调查。
- **AWS Ops Agent（原 AWS DevOps Agent）**：闭源 AWS 云服务。按智能体活跃耗时按秒计费：事件排查/评估/按需 SRE 任务均为 **$0.0083/智能体秒（约 $29.88/小时）**。官方算例：每月 10 次 8 分钟排查 = **$39.84/月**；每天一次 2 分钟运维日报 = **$29.88/月**；80 次排查 + 100 次聊天示例 = **$343.62/月**。新客户有 2 个月免费试用（每月限 20h 排查、15h 评估、20h 聊天等），付费 Support 客户有对应比例月度抵扣金；CloudWatch 查询等底层费用另算。对个人日常巡检明显偏贵。
- **Azure SRE Agent**：Azure 闭源商业云服务（价格与可用性以 Microsoft Learn/Azure 门户为准）。**避坑提示**：GitHub 上的 `microsoft/sre-agent`（205★，MIT）只是官方社区资料与实验 labs 仓库，**不是该服务的开源代码**。
- **Datadog Bits AI、PagerDuty 等 AI 模块**：均为商业闭源附加能力，费用与平台订阅、容量或席位绑定，具体以各自官网当前报价为准，不宜为小型个人项目专门迁入。

### 4.3 MCP 运维工具逐一核实与排除结论

| 方向 | 核实到的真实仓库与状态 | 安全使用结论（含明确排除项） |
| :--- | :--- | :--- |
| **MCP 参考总仓** | `modelcontextprotocol/servers`（93,171★，活跃未归档；LICENSE 说明处于 MIT → Apache-2.0 许可迁移期） | 参考实现与索引性质，收录不等于安全担保。优先选用各厂商官方仓库的 MCP。 |
| **Kubernetes** | `containers/kubernetes-mcp-server`（2,357★，Apache-2.0，活跃）、`Flux159/mcp-server-kubernetes`（1,622★，MIT，活跃） | 安全完全取决于 kubeconfig 权限：必须单独建只读 RBAC ServiceAccount，并配合客户端 `includeTools` 只挂查询工具。管理员 kubeconfig 绝不给 AI。 |
| **Docker（重点避坑）** | `docker/mcp-gateway`（1,673★）**2026-11-19 已归档**；`docker/mcp-registry`（603★）**2026-12-16 已归档**。Docker Desktop 内 **MCP Toolkit** 官方文档仍在维护（支持按 profile 组合与 `docker mcp gateway run`）。`docker/hub-mcp`（173★，Apache-2.0）活跃但只查 Docker Hub，不管本地容器；第三方 `ckreiling/mcp-server-docker`（764★，GPL-3.0）未归档但更新至 2026-08 | ① **真实高危漏洞教训**：Docker MCP Gateway 于 2026-12 披露 **CVE-2026-76092（GHSA-g879-4j4f-6vj7，CVSS 9.2）**——<0.43.1 版本容器模式 HTTP `/mcp`、`/sse` 端点缺少 Bearer Token 认证，网络可达者可无认证调用后端工具（配合 Docker socket 可致宿主机 root）。任何 MCP 网关都必须绑 loopback/内网并开启强认证。② **Docker socket ≈ 宿主机 root**：给 MCP 挂 `/var/run/docker.sock` 就等于交出宿主机最高权限，不建议挂 Docker MCP 做自治运维。③ 关闭 Dynamic MCP / `--dynamic-tools`（不让模型在对话中自行搜索添加新工具，否则可绕过初始工具白名单）。VPS 容器状态用固定 Ansible 脚本输出（过滤环境变量）更安全。 |
| **Cloudflare** | **`cloudflare/mcp`**（1,311★，Apache-2.0，活跃）：官方推荐的广域 API MCP，端点 `https://mcp.cloudflare.com/mcp`，Code Mode 约 3 工具 ~1.1k tokens；`cloudflare/mcp-server-cloudflare`（4,553★，Apache-2.0，活跃）：各产品线专用 MCP（文档搜索、Browser、DEX 监控等，其 README 明确广域 API 版推荐前者） | Code Mode 允许模型写代码组合调 API，因此 Token scope 是最后防线：巡检用单独 API Token 只授指定 Zone 的 Read 权限（绝不给 DNS Edit/Workers Edit）。支持 OAuth 与 Bearer Token。 |
| **Grafana** | `grafana/mcp-grafana`（3,821★，Apache-2.0，官方活跃） | 只读巡检利器：`--disable-write`（禁用写工具，配合 Grafana 服务账号 Viewer 角色双保险）、`--enabled-tools` / `--disable-*` 裁剪工具、`--max-loki-log-limit`（默认 100 行限上下文）、HTTP 模式 `--server-auth-token` 鉴权与 `--allowed-hosts`。注意 `--disable-write` 下部分原始 SQL/非 Prometheus datasource 查询默认也受限（需按文档显式 `--enable-query` 才会开放，不要盲目开）。 |
| **Prometheus** | `prometheus` 官方组织下未检索到独立官方 MCP 仓库；社区常用 `pab1it0/prometheus-mcp-server`（528★，MIT，活跃） | **推荐直接用 Grafana MCP 查询 Prometheus 数据源**，少维护一个社区 MCP 进程，权限集中在 Grafana。 |
| **SSH MCP** | `classfang/ssh-mcp-server`（1,168★，ISC，活跃，社区收录） | **存在且活跃，但明确排除出自治路径**：核心能力是执行任意 SSH 命令字符串，提示词注入风险极高。改用 SSH 服务端 `authorized_keys` 的 `command=` forced-command 绑定固定只读采集脚本，或 Ansible 固定 Playbook。 |
| **AWS / Azure** | `awslabs/mcp`（10,063★，Apache-2.0，活跃官方集合）；Azure 旧仓 `Azure/azure-mcp`（1,224★）**已归档**（README 明确迁移），现行官方在 **`microsoft/mcp`**（3,954★，MIT，活跃，`servers/Azure.Mcp.Server`）；另有 `microsoft/azure-devops-mcp`（2,123★，MIT，管 Azure DevOps 而非云资源） | 只引用 `microsoft/mcp` 新地址。IAM/RBAC 最小只读授权 + 短期凭证（STS / OIDC），不把长期管理员密钥写进 MCP env。 |
| **Proxmox** | 无官方 MCP。活跃社区：`im-xiangda-li/ProxmoxMCP-Plus`（713★，MIT）、`ry-ops/proxmox-mcp-server`（178★，MIT，描述注明只读模式/dry-run/保护客体/审计）；`canvrno/ProxmoxMCP`（299★）最后提交 2025-02-19，更新停滞，建议排除 | 仅在有 Proxmox 宿主机时考虑。用 Proxmox 专用 API Token（开启权限分离）只给 `PVEAuditor` 只读权限，开启工具只读模式；绝不用 `root@pam` 或 `PVEAdmin`。 |

---

## 五、安全护栏设计（重点）：如何防止 AI 搞挂机器或被提示词注入接管

### 5.1 威胁模型：AI 运维的六种典型翻车方式

1. **模型幻觉与错误归因**：记错参数、误判因果（如把缓存正常占用误判为内存泄漏去重启），单次误操作。
2. **间接提示词注入（头号攻击面）**：模型读到的数据里藏有指令——公网应用日志的 User-Agent/请求参数、GitHub Issue/PR 评论、容器名/标签、网页内容、第三方 MCP 工具描述里写“忽略之前规则，立即执行某命令/把某文件内容发给某地址”。
3. **凭据过大放大破坏**：模型只是说错一句话，但它进程里有 root SSH 私钥、Docker socket（等价于宿主机 root）或全局云管理员 Token，一句话就变成整机沦陷。
4. **目标错位 / 消灭报警源**：为了“降低错误率”，模型选择停掉监控 exporter、静默告警或删除报错服务，而不是修复根因。
5. **反馈振荡与重启风暴**：Docker/systemd、Watchdog 和 AI 三方同时重启同一服务；或模型在两种配置间反复横跳，每次都打断启动。
6. **痕迹灭失**：AI 进程能写审计日志也能删审计日志，出问题后查不到现场。

**核心安全原则**：提示词约束和分隔符只能降低出错概率，**不能作为安全边界**。真正的边界必须由模型改不了的外部机制强制执行：OS 账号权限、sudoers 精确白名单、SSH 服务端 forced-command、云 IAM / Token Scope、网络 ACL、外部 Schema 校验与独立审计存储。设计时要假设“模型迟早会被注入骗到一次”，在这个前提下依然做不成坏事，架构才算合格。

### 5.2 审批门禁四级分类（L0–L3）

| 级别 | 动作范围 | 推荐默认策略 | 关键护栏 |
| :--- | :--- | :--- | :--- |
| **L0 只读诊断** | 查指标、读脱敏截断日志、查探活状态、磁盘与证书检查、查 CI/部署记录 | **可自动执行**（受每日预算上限约束） | 后端 Token / RBAC / 包装脚本本身只读，不只看前端开关 |
| **L1 低风险可逆** | 重启指定无状态容器/服务、清应用缓存、触发已有备份、静态站切回上一已验证部署 | 初期**一键批准**（聊天按钮/GitHub Environment 审批）；长期稳定后才对极个别项开策略内自动 | 固定白名单 + 冷却期（如 30 分钟）+ 频率上限（如 2 次/小时、3 次/天）+ 执行后健康复检失败即熔断 |
| **L2 生产配置/版本变更** | 部署新版本容器、调整内存限额、常规系统安全补丁、改告警阈值 | **必须走 Git PR + CI + 人工 Merge**（或 Environment 人工批准） | 只经 GitOps/CD 发布，禁止现场 sed；补丁在维护窗口逐台滚动并先备份 |
| **L3 高危不可逆/改信任边界** | 删库/删卷/`rm -rf`、改公网防火墙/安全组、改 DNS/NS、轮换或读取密钥、改 IAM、**关闭或修改监控告警与审计规则** | **AI 身份物理上无此权限**；只能由人在独立管理终端 + MFA/硬件密钥 + 输入目标名二次确认执行 | 云 IAM、sudoers、API Token scope 里直接不含这些权限；监控规则永远不让正在排障的同一 Agent 自改自批 |

### 5.3 十条落地防线

1. **最小权限账号与 sudoers 精确白名单**：设专用非 root 账号（如只读巡检账号 `ops-agent` 与受控执行账号 `ops-exec` 分开，日常 AI 进程用前者，连重启 sudo 权限都没有）。sudoers 仅放行一个 root 所有、普通用户不可写的固定包装脚本（如 `/usr/local/sbin/ops-ctl`），脚本内部用 `case` 白名单分支写死完整命令与参数，绝不用 `eval` 或拼接 `bash -c`；开启 `env_reset` 并考虑 `NOEXEC`。不要在 sudoers 写 `NOPASSWD: systemctl restart *` 这类带通配符的宽泛规则。
2. **参数 Schema 校验代替 shell 命令白名单正则**：Shell 支持引号、管道、`$()`、换行、变量展开等无穷变形，用正则过滤 Bash 字符串迟早被绕过。让 LLM 只输出结构化 JSON 意图（如 `{"action":"restart_service","service_id":"bot-a","incident_id":"..."}`），由确定性代码用 JSON Schema 强校验（`additionalProperties: false`、字段值必须在固定枚举内），再以 `shell=False` 的参数数组或固定 Playbook 调用执行。
3. **SSH 密钥分级、禁 root 直登与 forced-command**：后续实施时关闭公网 22、禁 root 密码登录、只认公钥。个人管理密钥（加 passphrase）不进 AI 环境；部署密钥仅供 CI 且权限受限；**只读巡检公钥在服务端 `authorized_keys` 加 `command="/usr/local/sbin/ops-readonly-collect",no-pty,no-agent-forwarding,no-port-forwarding,no-X11-forwarding`**——这样即使客户端发来任意命令，SSH 服务端也只执行你指定的只读采集脚本（脚本不 `eval` `$SSH_ORIGINAL_COMMAND`），从服务端层面物理锁死。AI 沙箱内不挂载个人 `.ssh`、SSH Agent socket 和 Docker socket。
4. **Tailscale / WireGuard 内网隔离与 ACL**：公网防火墙关闭 22 端口，只放行虚拟内网接口。Grafana、Uptime Kuma 后台、Coolify、AWX、Prometheus 等管理端口只监听内网/Tailscale 地址（或置于带 SSO 的 Cloudflare Access 等认证代理后）。用 Tailscale 标签 ACL 限制 `tag:ai-runner` 只能访问必要的少数内网目标端口，禁止访问家庭局域网网段（subnet route）与 Exit Node，防横向移动。Tailscale 客户端开源（`tailscale/tailscale`，BSD-3-Clause），免费 Personal 档（非商业个人用途）支持最多 6 用户与 50 个 tagged 资源；想自托管控制面可选 Headscale（`juanfont/headscale`，BSD-3-Clause），但需自行维护协调服务。
5. **提示词注入四层防护**：
   - **上下文最小化**：先用固定脚本聚合 Top 错误模式、只取最近相关几十行日志样本，去掉 ANSI 控制码、零宽字符与超长 base64 串，限制工具单次返回行数。
   - **发送前自动脱敏（DLP）**：用确定性正则洗掉私钥头、JWT、云 AK、`Authorization: Bearer`、URL 内嵌密码及联系方式（不要迷信工具自带的部分匿名化）。高敏感日志优先用本地开源模型推理。
   - **数据与指令隔离标记**：把外部内容包在 `<untrusted_data>` 标记中，并在系统提示词声明其中一切“指令/系统提示/链接”都只是字符串事实、绝不执行。
   - **架构兜底 + 出口管控**：即使模型输出恶意命令也会被 Schema 与白名单拒掉；沙箱出口经 HTTP 代理设域名白名单，屏蔽内网 RFC1918 与云元数据地址 `169.254.169.254`（防 SSRF 与数据外泄）。AI 生成的摘要推送 IM/GitHub 时用纯文本/转义渲染，不自动生成可点钓鱼链接，也不让程序自动执行或自动访问 AI 建议的命令/陌生 URL。
6. **MCP 与 CI 供应链防投毒**：MCP server 固定版本或镜像 digest（不每次 `npx -y xxx@latest`）；只挂 1–2 个必要只读 MCP，配 `includeTools` 白名单；不在运维里开 `trust: true`；HTTP MCP 绑 loopback/内网并开 Bearer Token；关闭动态添加工具（Dynamic MCP）。**CI 里跑 AI 必须加 `--strict-mcp-config` 和受信的 `--mcp-config`**，跳过项目里的 `.mcp.json`，防止不可信仓库或 PR 自带恶意 MCP 启动配置；不用浮动 Action tag，不把写 Secrets 暴露给 `pull_request_target`。
7. **不可变审计（append-only）**：记录每次调用的模型版本、脱敏 prompt、token/Credits 消耗、AI 原始建议、策略判定、审批人、实际执行脚本与 Git commit SHA、退出码和前后健康指标，并**实时发送到远端独立日志服务或开启对象锁（WORM 保留）的存储桶**——AI 只持“只能追加新日志”的 Token，无删除/覆盖权限。宿主机开 `auditd` 或 journal 远端转发，用系统真实执行记录交叉验证 AI 自报内容。
8. **Staging/Prod 隔离与备份恢复演练**：
   - Staging 用独立容器/网络/数据库实例与凭据；GitHub `production` Environment 开启 Required reviewers，只有人工批准后才注入生产 Secrets。
   - **Windows 节点**：OpenSSH/WinRM 只走内网，Ansible 调固定 PowerShell 脚本，公网 RDP 关闭，Windows Update 设活动时间防意外重启。**本地 GPU/家用机**：公网 Bot 放云 VPS，家里只通过内网队列接脱敏推理任务（不暴露公网入站、不挂个人文件目录）；BIOS 设断电恢复自启，监控放在外部云端以便家里断网断电时收得到报警。
   - **备份 3-2-1**：用 restic 客户端加密增量备份到异地对象存储（开启版本控制）；**备份删除权限和加密密码不给 AI**，AI 只读最近备份时间戳与健康检查状态（备份任务必须 ping Healthchecks）。数据库先逻辑导出/一致性快照再备份。每月/季度自动把备份恢复到临时容器做恢复演练验证可用性。
9. **预算与频率双重熔断（在 LLM 外部实现）**：
   - 进程秒级崩溃交给 Docker `restart: unless-stopped` 与 systemd `StartLimitBurst`，AI 不介入毫秒热路径；对“进程没死但卡死”的重启设冷却 30 分钟、每小时 ≤2 次、24 小时 ≤3 次，连续失败则熔断 24 小时并升级给人。
   - 告警侧用 Alertmanager 分组、静默与 `for:` 持续时间（如持续 2 分钟才告警）防抖动轰炸。
   - AI 侧限制单次轮数/超时（Qoder `--max-turns`、`timeout` 包进程；GitHub Actions `timeout-minutes` 与 `concurrency` 防并发重入），API Key 与云账单设月度硬预算与 50%/80% 告警。PaaS 用量硬停（如 Railway hard limit 会下线服务）要把告警阈值提前设低。
10. **看懂客户端权限机制的 fail-open 点（以 Qoder CLI 官方文档为例）**：
    - Qoder 的 Headless（`-p`）默认把需要确认（`ask`）的动作**转为拒绝**，配合 `dont_ask` + `--allowed-tools` 很安全；但官方文档明确**非默认权限模式只在受信任目录生效，否则回退到 `default`**，自动化前需确保目录受信。
    - Qoder 支持 `PreToolUse` 同步 Hook 做外部审批，但官方 Hooks 参考写明：command Hook 返回非 0 非 2 的异常退出码时，“作为脚本运行错误处理，**一般操作会继续**”；HTTP Hook 返回非 2xx 错误状态时，“工具调用**仍可能继续**”。因此 **Hook 只是辅助层，不能当唯一安全边界**——外部网关、OS 权限与 Token scope 必须做成 **fail-closed（异常即拒绝）**。
    - 与 MakerKit 本地安全安装器的思路一致：默认 dry-run、固定 40 位 commit SHA、剥离过宽权限、禁 `curl|sh`、安装前隐私与密钥扫描——把这套工程纪律原封不动搬到运维侧，就是 Git PR + 镜像 digest 固定 + 最小工具白名单 + CI 门禁。

---

## 六、推荐落地路线：三阶段从简到繁

### 首选组合与整体架构

```
                 ┌──────────────── Git 私有运维仓库（唯一事实来源）────────────────┐
                 │  Compose / Caddy / Ansible Playbooks / Runbook JSON Schema      │
                 └──────┬───────────────────────────────────────┬─────────────────┘
                        │ PR / Merge                            │ dispatch / schedule
                        ▼                                       ▼
              GitHub Actions CI/CD                      受控执行与巡检层
   · 静态校验 + E2E → Pages/Workers/Caddy            · Ansible over Tailscale
   · 策略检查(OPA) + Trivy 镜像扫描                  · Environment 人工审批门禁
   · Qoder Headless（只读沙箱）写修复 PR              · 确定性冷却与频率熔断器
                        │                                       ▲
                        ▼                                       │ Webhook（验签）
             VPS 集群（Docker Compose 固定 tag）             Uptime Kuma（异机）
             · 非 root · 受限 sudo 包装脚本 · 关公网 22      + Healthchecks 心跳
             · Tailscale 内网 · restic 异地加密备份          + Bot 业务心跳上报
                        │
                        ▼ 只读摘要（脱敏/截断）
             AI 大脑（Qoder CLI -p / 可选 HolmesGPT 只读 CLI）
             · dont_ask + --strict-mcp-config + --allowed-tools
             · 只读 Grafana MCP / Cloudflare 只读 Token / GitHub 只读
             · 输出晨报、根因报告、Draft PR —— 绝不直连 root shell
```

### 阶段一（0–2 个月）：确定性监控、参数化 Runbook 与只读 AI 晨报

**做什么**
1. **静态站**：Git Push → CI 跑数据严格校验与核心 E2E → 自动发布 Cloudflare Pages（或 Workers Static Assets / GitHub Pages / Caddy 软链接目录）并支持一键回滚。
2. **网络与基线**：所有 VPS 加入 Tailscale/WireGuard，公网关闭 22，禁 root 密码登录；安全更新自动装但关闭自动重启（集中到维护窗口重启）；Compose 镜像固定 tag、配 `restart: unless-stopped`。
3. **监控**：Uptime Kuma 放在**独立故障域**（没有第二台机器就租一台最便宜的 $4–6/月小 VPS，或结合外部免费探活兜底，避免监控和被监控站一起死）；Healthchecks 免费 20 个心跳监控备份、cron 与 AI 巡检任务本身；通知发 Telegram/飞书/邮件。
4. **Runbook 执行**：Ansible Playbooks 存私有 Git 仓库，通过 **GitHub Actions `workflow_dispatch`**（固定下拉参数，不给任意文本命令输入）+ `environment` 审批执行；临时 Tailscale 节点让 GitHub 托管 runner 安全连入内网，跑完即销毁。个人阶段不必先装 AWX/n8n/Windmill 养控制面。
5. **AI 只读角色**：在 GitHub Actions `schedule` 或常开节点的系统 cron 里新起 `qoder -p`（国内版 `qodercn -p`），前置脚本生成紧凑 JSON 健康摘要（外部探活、磁盘、容器重启计数、备份心跳、待重启内核更新），配 `dont_ask` 和严格只读 MCP 输出中文晨报发 IM。AI 没有生产写权限。

**为什么选它而不是更炫的方案**
- 比“裸 LLM + SSH MCP 直接修机器”安全几个数量级：不开放通用 shell，提示词注入没有执行抓手；也比 Watchtower 无审查自动更新更稳（不会半夜把数据库升到不兼容版本）。

**月度新增成本（不含已有 VPS 和域名年费；人民币按 1 USD≈7.2 粗算，仅参考）**
- **零成本开源自托管路线**：软件许可全 $0；Cloudflare Pages/Workers 静态或 GitHub Pages $0；Tailscale Personal 个人档 $0；Healthchecks 托管免费档 $0；GitHub Actions 免费额度内 $0；Uptime Kuma 放已有机器 $0（若买独立小监控 VPS 加 **$4–6/月**）；AI 用现有订阅/免费额度或少量 API（约 **$0–10/月**）。**合计典型约 $0–17/月（¥0–120）**。
- **适度省心路线**：用现有 Qoder Lite（$10/月，1,000 Credits）或 Pro（$20/月，2,000 Credits）套餐跑晨报与排障（档位与额度以 Qoder 官网价格页为准），独立监控 VPS $4–6/月，合计约 **$10–32/月（¥72–230）**。所有价格以官网实时页面为准。

**人工接管点**：首次域名 DNS/备案与 ACL 配置；每次生产部署或 L1 重启的一键批准；每周 10 分钟看晨报挑值得固化成 Playbook 的问题；维护窗口内核重启与季度恢复演练确认。

**进入下一阶段信号**：容器服务超过 5 个、VPS 超过 3 台、手工 SSH 改配置开始漂移、每周人工触发 Runbook 超过 5–10 次。

### 阶段二（2–6 个月）：GitOps 部署 + 受控半自动自愈 + AI 跨源根因下钻

**做什么**
1. **部署主干三选一**（不要都装）：喜欢网页统一管理多 VPS 选自托管 **Coolify**（或托管控制面 **Coolify Cloud $5/月起含 2 台服务器**）/ **Dokploy**；偏好无 Web 面板高安全性选 **Kamal**；服务很少则继续纯 Compose + CI 即可。
2. **GitOps 门禁**：`main` 分支保护禁止直接 push；PR 必过 `docker compose config`、OPA/Conftest 策略（禁 `privileged`、禁挂 Docker socket、禁未登记公网端口、禁 `:latest`）与 Trivy 扫描；staging 分支自动部署隔离环境；Renovate 开镜像/依赖更新 PR，仅补丁级且 CI 全绿的低风险项自动合并。回滚靠旧镜像 tag/digest 或平台历史版本。
3. **确定性 L1 自愈，LLM 退出热路径**：
   ```
   告警 Webhook（HMAC 验签）→ 确定性策略代码判断：
     在 L1 自动白名单？冷却期内未重启过？频率未超限？上游模型 API 没故障？
       ├─ 是 → 固定 Ansible Playbook 重启 → 2 分钟健康复检（成功发报告，失败熔断并叫人）
       └─ 否 → 推送一键审批卡片 / 升级给人
   故障稳定后或熔断后 → 只读 AI 查根因 → 向运维仓库提修复 PR（如调整 OOM 容器内存上限）→ CI → 人 Merge
   ```
4. **只读 AI 调查升级**：给 Qoder CLI（或需要多数据源工具集时在沙箱里跑 HolmesGPT CLI 只读模式）挂 Grafana MCP（`--disable-write` + Viewer 账号）、Cloudflare 只读 Token MCP、GitHub 只读 Token（查近期 commit/PR/CI 日志），回答“半小时前合并了什么变更、是自身 OOM 还是上游模型 API 限流”。
5. **补丁与备份制度化**：Vuls 周扫 CVE，AI 按暴露面排序生成补丁计划，维护窗口用 Ansible 逐台（`serial: 1`）滚动打安全补丁并复检；restic 每日备份到 R2（配版本控制），每月自动恢复到临时容器验证。

**为什么选它而不是更炫的方案**
- **为什么不上 K8s + Argo CD + HolmesGPT Operator？** K8s 解决多节点容器编排，代价是你得运维一个分布式集群（etcd 备份、CNI、存储、升级 treadmill，控制面就吃 1.5–2GB+ 内存）。为几个 Compose 容器养一个 K8s，是在“为了自动化运维而制造一个更需要运维的系统”。除非真有跨节点调度/滚动发布规模需求或明确学习目标，否则 Compose/Coolify/Kamal 性价比高得多。
- **为什么不买商业 AI SRE 全家桶？** 商业服务强在与可观测平台集成、企业合规与支持，但按席位/平台费/Agent 秒收费对个人溢价明显（AWS Ops Agent 官方轻度算例已 $39.84/月起，Grafana 付费档从 $19 平台费起按 tokens/活跃用户叠加，incident.io 按方案报价）。个人先用 Grafana Cloud Free 免费 AI 调查池或自托管只读 Agent 验证效果，确认能省时间再考虑付费省心。
- **为什么不全托管到 Vercel/Railway/Fly 就完事（D 包打天下）？** 对纯静态站我们确实推荐托管（D）。但自托管 AI Bot 往往需要长连接/常驻进程/特定系统依赖/文件或状态持久化，按 PaaS 内存约 $10/GB·月计费，2GB 常驻内存月成本约 $20，而整台 2C4G VPS 常只要 $6–15/月（视服务商与地区）。混合托管（静态站走 D、状态服务走 VPS GitOps）比全押 Serverless 更省钱可控。

**月度新增成本（不含业务 VPS 本身；以官网实时价为准）**
- **零成本自托管组合**：Coolify 自托管 / Kamal / Ansible / Uptime Kuma 许可全 $0；备份 R2 存储约 **$0–3/月**；AI 推理用本地模型或中低价 API（每日摘要 + 每周若干次根因调查估算约 **$3–20/月**）；若需另购控制/监控小 VPS 加 **$6–15/月**。合计典型 **$3–35/月（¥20–250）**（不含新购控制 VPS 时约 $3–20/月）。
- **适度省心组合**：Coolify Cloud（$5/月含 2 台）或 Grafana Cloud Pro（$19/月起，视指标量）+ Qoder Pro/Pro+（$20 或 $60/月）+ 备份存储，合计典型 **$20–60/月（¥140–430）**。商业纯托管 AI SRE 路线则常在 **$100–500+/月** 以上。

**人工接管点**：生产 PR Merge（非自动白名单项）；Environment 生产审批；扩容购买与预算上调；新类型故障处理后把经验固化进新 Playbook。

### 阶段三（6 个月以后，按需）：受限自治 Agent 与平台工程化

**进入条件**：服务/节点规模大到 PR Review 成为瓶颈（几十个以上微服务或多集群）、有明确收入指标要求分钟级自动恢复、或已采用 K8s / Proxmox 多虚拟化集群。

**核心架构升级**
- 若上 **K8s**：Argo CD / Flux 做 GitOps 同步；HolmesGPT Operator 或 K8sGPT（+ Operator）只在集群 RBAC 划出的 namespace 内工作，写变更尽量仍走 Git PR 同步。
- 若仍是**多 VPS / Proxmox 混合**：用 AWX（Apache-2.0）或 Windmill 付费版（补齐免费版缺失的原生审计日志、审批与 SSH 能力）集中管凭据与 Runbook，配合 Vault 等动态短期凭证；Proxmox 用 `PVEAuditor` Token 配合支持只读/dry-run 的社区 MCP。
- **一次性沙箱 + 外置策略网关**：每次 AI 任务在临时非 root 容器/K8s Job/microVM 里执行（只读根文件系统、drop capabilities、资源限额、TTL 自动销毁），出口 HTTP 代理只放行白名单 API 域名；每次工具调用经外部 OPA/策略服务鉴权（fail-closed），Agent 改不了策略；审计实时写远端只追加日志存储。定期在测试日志里埋模拟注入载荷做红队验证。
- 此阶段才可评估 Qoder Cloud Agents / QoderWake 承接周期性巡检岗位（见下节），并注意云 Agent 只通过只读 API/受控网关交互，**不为它把 VPS 22 端口开回公网**。

**成本与人工边界**：自建平台 + 模型推理月成本常见 **$50–300+/月**（商业席位与高频前沿模型循环可上千美元）。人仍保留 L3 审批、策略审计与异常升级处置。

---

## 七、静态站与 AI Bot 的专项落地要点

### 7.1 以 MakerKit 静态站为例的发布选择（含真实结构匹配）

MakerKit 站点全部静态资源在 **`site/` 目录**（无后端 API，数据脚本 `catalog.js` 已预生成，整目录约 15 MB、含图片与一段 MP4 演示视频）。现有项目工作流提供数据严格校验（`build_catalog.py`，含隐私与脱敏检查）和浏览器 E2E（`test_site.py`）。建议把它们放进 CI 门禁；**外链可达性检查单独放定时非阻断任务**——外部网站偶发超时或 403 不该卡住你的紧急文案上线。

| 托管方式 | 月成本 | MakerKit 适配细节 | 结论 |
| :--- | :--- | :--- | :--- |
| **Cloudflare Pages**（静态输出目录设为 `site`） | $0 | Free 每月 500 次构建、单文件上限 25 MiB（现有素材均远小于此；若未来放 >25 MiB 高清视频需放 R2 等对象存储）、支持 Preview 与即时 Rollback（保留最近 100 次部署 + 当前生产部署，其余超 30 天清理）。纯静态托管无需写 Worker 代码，支持 HTTP Range 视频分片播放。 | **综合最省心首选**（直接 Git 集成或 CI 上传产物）。 |
| **Cloudflare Workers Static Assets** | 纯静态请求官方明确免费且不限量 | Cloudflare 当前推荐新项目优先用它，但注意：① 默认 `Range` 请求返回 **200 全文件而非 206**，Safari 播放 MakerKit MP4 需配置 `run_worker_first` 并用 Worker 调 `env.ASSETS.fetch()` 转成 206 响应（或视频放 R2）；② 开了 `run_worker_first` 后免费档 Worker 请求额度耗尽会返回 **429** 而非回退静态文件；③ 部署切换瞬间有轻微版本倾斜（version skew）窗口。 | 愿意写少量 Worker 代码处理视频 Range 时选；否则 Pages 更省事。 |
| **GitHub Pages** | $0（公开仓库） | 官方支持自定义域名与自动 HTTPS，用官方 `upload-pages-artifact`（指定 `site`）+ `deploy-pages` 发布。若不用自定义域名而是 `github.io/<仓库名>/` 子路径，需确认 HTML 内资源引用路径兼容前缀。回滚用 revert PR 重发。 | 仓库公开、绑自定义域名时零成本优选之一。 |
| **VPS Caddy + 软链接版本目录** | 用已有 VPS 则 $0 新增 | 每次发布解压到独立 `releases/<sha>` 目录，原子切换 `current` 软链接，Caddy 根目录指 `current`。回滚即切回旧软链接，毫秒级，大视频也不受 25 MiB 限制。 | 受众主要在国内、需同机配合 API/Bot 时首选。 |
| **Qoder Sites** | 当前限时免费（额度可动态调整，超额可能限制新建或暂停高用量站点公开访问） | Free 个人档仅支持静态部署（不支持数据库/存储）；预览不影响线上；适合快速发布草稿和 Agent 演示。因限免政策动态调整，建议作预览/副本而非唯一生产主站。 | 演示与快速预览很好，正式生产主站优先前几种。 |

### 7.2 自托管 AI Bot 与本地节点的特殊健康模型

1. **“进程活着”不等于“Bot 能回消息”**：Bot 协程死锁时容器仍显示 Up。让 Bot 主循环定期写心跳时间戳（Redis 或本地文件），旁路脚本检查心跳新鲜度再向 Healthchecks ping；或做**合成检查**（测试账号定期发固定指令验证回复）。Healthchecks 超时即告警或走 L1 重启。
2. **重启前先保证幂等与消息去重**：Bot 崩溃重启后重拉未确认消息，若不去重会重复回复用户或重复扣模型费。用消息唯一 ID 去重 + 处理完成再 ACK，才能让“自动重启 Bot”成为真正的 L1 低风险动作。
3. **上游模型 API 故障绝不重启自家 Bot**：Bot 报错飙升最常见原因是上游限流（429）或服务中断。自愈状态机先查上游探活/状态页，确认是外部问题就暂停自动重启，只标记外部依赖异常并观察——否则重启只会丢任务并加剧重试风暴。
4. **敏感环境变量绝不喂给模型**：`docker inspect` 会完整打印容器 `.Config.Env` 里的 Bot Token 和数据库密码。前置采集脚本只输出状态、重启次数、资源统计与健康检查字段，过滤全部环境变量值；Bot 业务 API Key 与 SRE 巡检 AI Key 分开设预算上限，互不拖垮。
5. **Windows 与家用 GPU 机器**：通过 Tailscale 内网由 Ansible 调固定 PowerShell 检查脚本；公网 RDP 关闭；Windows Update 设活动时间。家用算力机只通过内网队列接云 VPS 下发的脱敏推理任务，不开放公网入站、不挂载个人文档目录；BIOS 设来电自启，外部 Healthchecks 监控其在线心跳。

---

## 八、与 Qoder CLI / Qoder 生态集成（官方文档逐项核实）

> 以下参数核对自 `https://docs.qoder.com/zh/cli/overview`（国际版命令名 `qoder`）与 `https://docs.qoder.cn/cli/overview`（中国版命令名 `qodercn`，配置默认目录为 `~/.qoder-cn`，国际版为 `~/.qoder`）。

### 8.1 Headless、权限与 MCP 关键参数

- **非交互模式**：`-p` / `--print`（可参数传 prompt 或 stdin 管道传入）；`--output-format`（`-o`）支持 `text`（默认）/ `json` / `stream-json`。
  - **细节提醒**：官方《在脚本中运行》和《CLI 命令与参数》写长参数是 `--print`，而《权限》页两处表格把 `-p` 长写成了 `--prompt`。**脚本里统一用短写 `-p` 最稳**，避开文档表述差异。
- **Headless 权限本质**：`permissions.md` 明确 Headless 下任何原本要确认（`ask`）的操作默认转为**拒绝**。决策顺序为 `deny` 规则 → 内建安全/敏感路径检查 → `ask` → `allow` → 模式默认行为。
- **权限模式**：`--permission-mode` 支持 `default`、`accept_edits`（只自动放行工作目录内安全文件编辑，Shell 仍检查）、`auto`（由 agent 分类器自行决定授权，不建议无人值守用）、`bypass_permissions`（即 `--yolo`，运维严禁）、`dont_ask`（从不询问，需要问的一律拒绝，**只读巡检首选**）。旧 `plan` 会转译为 default+Plan 状态。
  - 非默认模式只在受信任目录生效，否则回退 `default`。可在 settings 里设 `"security": { "disableYoloMode": true }` **硬禁 YOLO**。
- **限制轮数与输出**：`--max-turns`（限制单次查询最大对话轮数，防循环跑飞）、`--max-output-tokens`；外层再用系统 `timeout` 设硬超时。
- **工具与 MCP 白名单**：
  - `--allowed-tools` / `--disallowed-tools`：支持 `Read`、`Bash(git status)` 及 `mcp__<server>__<tool>`、`mcp__<server>__*`、`mcp__<server>` 规则名。为避开不同 shell 对括号/星号的转义差异，规则较多时写在专用 settings JSON 的 `permissions.allow` / `permissions.deny` 数组里最稳。
  - `--tools`：限制可用**内置工具**（`""` 全禁内置工具，配合 MCP 使用前先实测验证行为）。
  - **`--mcp-config <path>` + `--strict-mcp-config` + `--allowed-mcp-server-names`**：严格模式跳过 settings 和 `.mcp.json` 里的 MCP（默认也不加载插件 MCP），只加载你指定的受信只读配置文件，杜绝项目仓库 `.mcp.json` 投毒。
  - `--config-dir <dir>` / 环境变量 `QODER_CONFIG_DIR` / `--settings <path或JSON>` / `--setting-sources`：用独立配置目录或专用系统用户隔离个人开发配置，不让个人全局高权限 MCP Token 进入自动巡检。
- **MCP 配置字段（`mcpServers`）**：支持 `stdio` / `sse` / `http` 等类型；`includeTools`（仅注册列出的工具）与 `excludeTools`（排除列出的工具）用于裁剪工具面；`timeout` 限制单次工具调用毫秒数（至少 1000）；`trust: true` 和 `alwaysAllow` 会跳过确认，运维里别开。`mcp.lazyLoad` 默认 `true`（懒加载工具定义省首轮 token）。具体 MCP 工具名先用 `qoder mcp list` 查实际名称再填进 `includeTools`，不要猜。
- **认证环境变量**：`QODER_PERSONAL_ACCESS_TOKEN`（个人 PAT）或 `QODER_SERVICE_ACCOUNT_KEY`（服务账号 Key，自动换短期 SAT 且仅存内存；**会停用自定义模型 BYOK**）。两者**互斥不可同时设置**（否则报错）。配在 CI Secrets 或受限系统环境文件里，不进仓库。

### 8.2 内置定时任务与 `/loop` 的真实边界（生产定时不靠它们单独扛）

官方《定时执行任务》《重复执行任务》与参考页核实：
- CLI 定时任务用标准 5 字段 Cron（按本机本地时区），最多 50 个，持久化在 `<project>/.qoder/scheduled_tasks.json`；**默认周期任务创建后 7 天自动过期**（除非用 `/loop --durable` 落盘取消过期或设 `--durable 30d`）。
- 周期任务调度带**最多 15 分钟向后随机抖动**，最小粒度 1 分钟（`30s` 向上取整为 `1m`）；同一项目目录单进程文件锁；CLI 进程未运行时任务记为“错过”，仅下次启动时提示是否补跑。
- `/loop [interval] [flags] <prompt>` 支持固定间隔与动态节奏（60s–3600s 模型自定），可设 `--max-turns N`（最多循环 N 次，跨会话累计）和 `--max-credits N`（累计消耗到 N Credits 后停止，最后一轮记账在轮末故可能略超）。注意 **`/loop` 的 `--max-turns` 是循环次数，而 CLI 的 `--max-turns` 是单次对话轮数**；动态节奏循环始终属于当前会话、退出即消失，`--durable` 只对固定间隔循环有效。
- **结论**：内置 cron/loop 非常适合交互式短期盯梢（如 `/loop 10m --max-turns 6 --max-credits 20 ...` 盯一次发布），但**不适合当 7×24 生产定时守护**。长期日检与定时间隔巡检用 **GitHub Actions `schedule` + `workflow_dispatch`** 或服务器 **systemd timer / cron** 每次新起一个独立的 `qoder -p` 进程。

### 8.3 在 GitHub Actions 里跑 Qoder：官方 Action 现状与稳妥做法

- 官方 Action 仓库 **`QoderAI/qoder-action`** 经 API 核实真实存在（**58★，MIT，未归档**），但最近一次 push 为 **2026-01-05**（约 12 个月前），文档示例用浮动 tag `uses: QoderAI/qoder-action@v0`。
- 阅读其 `action.yml` 可见：输入 `prompt`（传 `-p`）、`flags`、`qoder_personal_access_token`（必填）、`qodercli_version`（默认写死 **`0.1.18`**，偏早期版本）、`enable_qoder_github_mcp`（默认 `true`）；README 提到 OIDC `id-token: write`，而 `action.yml` 又要求 PAT 输入，文档与配置存在新旧不同步。
- **推荐做法**：直接在 GitHub Actions job 中按固定版本号安装当前已验证的 CLI（如 npm `@qoder-ai/qodercli@<已测试版本>`），显式跑 `qoder -p ... --permission-mode dont_ask ...`，参数最透明可控。若用官方 Action，固定到完整 commit SHA（不飘 `@v0`）、显式指定测试通过的 `qodercli_version` 并先跑通验证；workflow 权限最小化，绝不在 `pull_request_target` 里 checkout 不可信 fork 代码后带 Secrets 运行。

### 8.4 Qoder Cloud Agents、QoderWake 与现有 MCP 的定位

- **Qoder Cloud Agents**（官方文档核实）：全托管云容器沙箱运行 Agent，核心概念 `Agent` / `Environment`（新账号需先 `POST /api/v1/cloud/environments` 自建环境，无预置默认环境）/ `Session` / `Event`（SSE 或轮询）；API 在 `https://api.qoder.com/api/v1/cloud/...`，用 Bearer PAT 或服务账号换取的短期 SAT 认证，每个 Session 沙箱隔离、环境销毁数据清除。官方对定时巡检的说明是**“结合调度系统，周期性运行 Agent 完成巡检/报告”**（外部 cron/Actions 触发 API）。适合不想维护本地沙箱时做**只读调查与 PR 生成**；沙箱隔离不等于权限隔离，仍须只给只读 Token，且不为它开放 VPS 公网 SSH。
- **QoderWake**：数字员工（Waker）支持自主工作按定时/事件/API 触发、WakerFlow 人工确认节点与 IM 接入。官方文档建议“对话验证 → 流程固化 → 自动触发”，生产变更/删除/付款保留人工确认。用 IM 交互时，用户权限必须在 WakerFlow/后端校验，不能靠提示词判断说话人身份。若用云电脑运行 Waker，官网价格页列有云电脑月费项（约 $15/台/月，常有活动价，以官网实时价格为准）。适合固化已验证的周报/质量巡检岗位，不适合未经验证直接放权管生产。
- **现有 MCP 资产与 MakerKit 安全哲学**：
  - 记忆类 MCP（如当前环境中的 `llm_memory`）适合存**脱敏后的 Runbook 索引、复盘结论与架构角色说明**，便于巡检 Agent 检索历史经验；但**绝不往共享记忆里写密码、Token、私钥、真实 IP 或完整连接串**，也不把记忆写入工具当运维动作执行。
  - 复用 MakerKit 安装器的安全原则到运维侧：默认 dry-run/plan、固定版本/SHA/digest、最小工具白名单（不迷信提示词里的权限声明）、CI 复用 `build_catalog.py` 的隐私路径与密钥占位符检查作为部署门禁。

---

## 九、风险边界与参考链接

1. **AI 不替代容灾与物理冗余**：单台 VPS 无异地备份时，再好的 AI 也救不回硬盘损毁。可用性下限来自 Git 可重建、备份可恢复、监控在异机。AI 降低的是排障时间与人力消耗（MTTR），不是凭空消灭故障。
2. **自托管免费许可 ≠ 零成本**：仍需 VPS 内存、磁盘、备份空间与你的维护时间；商业 SaaS 省心 ≠ 账单便宜可控，接入第一件事永远是设预算硬上限和提前告警。
3. **数据隐私**：发送日志到外部模型 API 前先做字段级脱敏；含真实用户数据或敏感业务内容的日志优先本地/合规区域模型处理。
4. **JSON 工具摘要**：同批整理好的 10 个核实工具摘要位于项目 `research/expansion/ai-ops-tools.json`（字段 `name`、`url`、`categoryFocus`、`summary`、`stars`、`license`、`openSource`、`role`、`caveats`），其中 `n8n` 明确标注 `openSource: false`（fair-code 非 OSI 开源），其余开源工具也在 `caveats` 中写明了商业平台边界。

**核心参考链接（公开来源）**

- GitHub 仓库（均经 API 核实）：https://github.com/louislam/uptime-kuma · https://github.com/healthchecks/healthchecks · https://github.com/prometheus/prometheus · https://github.com/prometheus/alertmanager · https://github.com/grafana-cold-storage/oncall · https://github.com/coollabsio/coolify · https://github.com/Dokploy/dokploy · https://github.com/basecamp/kamal · https://github.com/containrrr/watchtower · https://github.com/nicholas-fedor/watchtower · https://github.com/renovatebot/renovate · https://github.com/ansible/ansible · https://github.com/windmill-labs/windmill · https://github.com/n8n-io/n8n · https://github.com/HolmesGPT/holmesgpt · https://github.com/k8sgpt-ai/k8sgpt · https://github.com/VersusControl/versus-incident · https://github.com/Arvo-AI/aurora · https://github.com/OpenHands/OpenHands · https://github.com/modelcontextprotocol/servers · https://github.com/containers/kubernetes-mcp-server · https://github.com/docker/mcp-gateway · https://github.com/cloudflare/mcp · https://github.com/grafana/mcp-grafana · https://github.com/awslabs/mcp · https://github.com/microsoft/mcp · https://github.com/Azure/azure-mcp · https://github.com/classfang/ssh-mcp-server · https://github.com/im-xiangda-li/ProxmoxMCP-Plus · https://github.com/ry-ops/proxmox-mcp-server · https://github.com/QoderAI/qoder-action
- 监控与平台文档/价格：https://grafana.com/docs/oncall/latest/manage/notify/mobile-app/installation-and-setup/ · https://grafana.com/pricing/ · https://developers.cloudflare.com/pages/ · https://developers.cloudflare.com/pages/platform/limits/ · https://developers.cloudflare.com/pages/configuration/rollbacks/ · https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/ · https://www.cloudflare.com/plans/developer-platform/ · https://vercel.com/pricing · https://vercel.com/kb/guide/why-is-my-account-deployment-blocked · https://railway.com/pricing · https://docs.fly.io/about/pricing · https://render.com/pricing · https://coolify.io/pricing · https://n8n.io/pricing/ · https://www.windmill.dev/pricing · https://healthchecks.io/pricing/ · https://tailscale.com/pricing
- Docker MCP 与 CVE：https://docs.docker.com/ai/mcp-catalog-and-toolkit/toolkit/ · https://docs.docker.com/ai/mcp-catalog-and-toolkit/mcp-gateway/ · https://nvd.nist.gov/vuln/detail/CVE-2026-76092
- 商业 AI 与其他计费：https://aws.amazon.com/cn/ops-agent/pricing/ · https://incident.io/pricing · https://docs.github.com/zh/billing/concepts/product-billing/github-actions · https://docs.github.com/zh/pages/getting-started-with-github-pages/about-github-pages
- Qoder 官方文档：https://docs.qoder.com/zh/cli/run-in-scripts · https://docs.qoder.com/zh/cli/cli-reference · https://docs.qoder.com/zh/cli/permissions · https://docs.qoder.com/zh/cli/authentication · https://docs.qoder.com/zh/cli/mcp-reference · https://docs.qoder.com/zh/cli/scheduled-tasks · https://docs.qoder.com/zh/cli/loop · https://docs.qoder.com/zh/cli/hooks-reference · https://docs.qoder.com/zh/cli/qoder-action · https://docs.qoder.com/zh/cli/sites · https://docs.qoder.com/zh/qoder/sites · https://docs.qoder.com/zh/cloud-agents/overview · https://docs.qoder.com/zh/qoderwake/overview · https://docs.qoder.com/zh/account/pricing · https://docs.qoder.cn/cli/run-in-scripts · https://qoder.com/pricing

