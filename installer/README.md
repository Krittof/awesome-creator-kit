# 安全配置合并与 Skill 安装器（makerkit_install.py）

单文件 Python 脚本，默认 **dry-run（只预览差异，不写任何文件）**，正式写入必须显式加 `--apply`（与 `--dry-run` 互斥）。

## 依赖

- **MCP JSON 合并（`mcp-json`）**：零第三方依赖，仅需 Python 3.10+ 标准库，开箱即用。
- **Skill 安装（`skills`）与 DSH YAML 合并（`dsh-mcp`）**：需要解析 YAML，请先安装 PyYAML：
  `python -m pip install pyyaml`（缺少 PyYAML 时脚本会给出明确提示而非堆栈崩溃）。

## 快速开始（把本文件与下载的配置片段放在同一目录运行）

```powershell
# 1. 合并 Qoder / WorkBuddy MCP JSON（默认 dry-run，安全预览脱敏差异）
python makerkit_install.py mcp-json --input ./qoder-mcp.snippet.json --target ./demo-settings.json --dry-run

# 2. 确认预览无误并备份原配置后，把 --dry-run 替换为 --apply（只保留一个）
# python makerkit_install.py mcp-json --input ./qoder-mcp.snippet.json --target "C:/path/to/settings.json" --apply

# 3. 合并 DSH Cordis patch 片段
python makerkit_install.py dsh-mcp --input ./dsh-cordis-patch.yml --output-fragment ./dsh-new-fragment.yml --dry-run
```

安全特性：默认 dry-run、写前自动备份、严格 JSON/YAML 解析（拒绝重复键、`!!python` 标签与 YAML merge 键）、原子写入、拦截符号链接、拦截高危安装命令与 `allowed-tools` 预授权（默认剥离）。
