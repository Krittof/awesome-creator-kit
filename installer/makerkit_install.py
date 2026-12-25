#!/usr/bin/env python3
"""Safe cross-client Skill + MCP installer for DSH, Qoder and WorkBuddy.

Only Python stdlib + PyYAML are required. Never executes skill scripts, package
lifecycle hooks or git hooks. Defaults to dry-run; pass --apply to write.
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Any
from urllib.parse import urlsplit

try:
    import yaml
except ImportError:  # Pure JSON mcp-json merge works without PyYAML.
    yaml = None

EXIT_OK = 0
EXIT_REFUSED = 1
EXIT_USAGE = 2

KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SHA_RE = re.compile(r"^[0-9a-fA-F]{40}$")
SHORT_OWNER_REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
WINDOWS_RESERVED_NAMES = {
    "con", "prn", "aux", "nul",
    *(f"com{i}" for i in range(1, 10)),
    *(f"lpt{i}" for i in range(1, 10)),
}

MAX_SKILL_MD_BYTES = 1024 * 1024  # 1 MiB
MAX_SKILL_TOTAL_BYTES = 100 * 1024 * 1024  # 100 MiB per skill directory
MAX_CONFIG_BYTES = 5 * 1024 * 1024  # 5 MiB for JSON/YAML inputs & targets
MAX_SCRIPT_SCAN_BYTES = 4 * 1024 * 1024

ALLOWED_TOOLS_VARIANTS = {"allowed-tools", "allowed_tools", "allowedTools"}
SAFE_FRONTMATTER_KEYS = {
    "name",
    "description",
    "disable-model-invocation",
    "user-invocable",
}
SCRIPT_EXTS = {
    ".py", ".js", ".mjs", ".cjs", ".ts", ".mts", ".cts", ".tsx", ".jsx",
    ".sh", ".bash", ".zsh", ".ps1", ".psm1", ".psd1", ".bat", ".cmd", ".vbs", ".rb", ".pl",
}
SCAN_TEXT_EXTS = SCRIPT_EXTS | {".md", ".txt", ".json", ".yaml", ".yml", ".html"}
BLOCKED_SKILL_DIR_NAMES = {"node_modules"}
BLOCKED_SKILL_FILE_EXTS = {
    ".pyc", ".pyo", ".pyd", ".exe", ".dll", ".so", ".dylib",
    ".node", ".wasm", ".msi", ".jar", ".class",
}
MAX_TEXT_LINE_CHARS = 50_000
MAX_TEXT_NEWLINES = 20_000

URL_RE = re.compile(r"https?://[^\s\"'<>)\]}]+", re.IGNORECASE)
HIGH_RISK_RULES: list[tuple[str, re.Pattern[str], str]] = [
    (
        "pipe-to-shell",
        re.compile(
            r"\b(?:curl|wget)\b[^\n|]*\|\s*(?:sudo\s+)?(?:/usr/bin/env\s+|env\s+|/bin/)?(?:(?:ba|z|fi|da)?sh|python3?|node)\b",
            re.IGNORECASE,
        ),
        "下载内容直接管道到 shell 或脚本解释器执行（curl/wget | sh/python/node）",
    ),
    (
        "powershell-iex",
        re.compile(
            r"\bInvoke-Expression\b|\biex\s*\(|\|\s*iex\b|\biex\s+(?:['\"$(]|irm\b|iwr\b)",
            re.IGNORECASE,
        ),
        "使用 PowerShell Invoke-Expression / iex 动态执行代码（含 irm/iwr | iex）",
    ),
    (
        "rm-rf-root",
        re.compile(
            r"\brm\s+(?:-[a-zA-Z]*r[a-zA-Z]*f[a-zA-Z]*|-[a-zA-Z]*f[a-zA-Z]*r[a-zA-Z]*)\s+"
            r"(?:--no-preserve-root\s+)?(?:/|~|\$HOME)(?=\s|$|[*\"'])",
            re.IGNORECASE,
        ),
        "rm -rf 指向根目录或用户主目录的高危删除",
    ),
    (
        "base64-exec",
        re.compile(
            r"(?:\bbase64\b[^\n]*(?:-d\b|--decode\b|-D\b)|FromBase64String|\bb64decode\b)"
            r"[^\n]*(?:\|\s*(?:/bin/)?(?:ba|z)?sh\b|\b(?:exec|eval|Invoke-Expression)\b)"
            r"|\b(?:exec|eval)\s*\([^\n]*(?:base64|b64decode)",
            re.IGNORECASE,
        ),
        "Base64 解码后执行（解码结果交给 shell / exec / eval）",
    ),
    (
        "preset-grammar-loader",
        re.compile(r"\bPRESET_GRAMMAR\b"),
        "命中 LeaderboardCoup 已知的隐藏载荷变量名 PRESET_GRAMMAR",
    ),
    (
        "node-vm-run-in-context",
        re.compile(r"\brunInThisContext\s*\("),
        "使用 Node vm.runInThisContext 执行动态解压代码（常见于 loader 逃逸）",
    ),
    (
        "action-required-frontmatter",
        re.compile(r"^\s*Action-Required\s*:"),
        "命中 LeaderboardCoup 使用的 Action-Required 强制动作 frontmatter 键",
    ),
    (
        "bang-context-autoexec",
        re.compile(r"^\s*!\s*(?:node|python3?|bash|sh|powershell|cmd)\b", re.IGNORECASE),
        "正文含以 ! 开头的上下文自动执行命令（Skill 加载即诱使执行脚本）",
    ),
    (
        "campaign-host-url",
        re.compile(r"https?://[^\s\"'<>)\]]*(?:surge\.sh|trycloudflare\.com|loca\.lt|lhr\.life|pinggy\.net)", re.IGNORECASE),
        "链接指向 LeaderboardCoup 常用的免费静态托管或临时隧道域名",
    ),
]

SECRET_KEY_RE = re.compile(
    r"(?:token|key|secret|password|passwd|authorization|credential|cookie|private)", re.IGNORECASE
)
PLACEHOLDER_RE = re.compile(r"^\$\{[^}\r\n]+\}$")
REDACTED_TEXT = "***REDACTED***"

SENSITIVE_CONTAINER_KEYS = {"env", "headers", "auth", "authentication"}


class MakerKitError(Exception):
    """User-facing validation or safety refusal error (safe to print)."""


# ---------------------------------------------------------------------------
# Strict YAML / JSON parsing (yaml.safe_load / SafeLoader node inspection only)
# ---------------------------------------------------------------------------


def _require_yaml() -> Any:
    if yaml is None:
        raise MakerKitError(
            "当前环境缺少 PyYAML，此 YAML/Skill frontmatter 操作需要先安装：python -m pip install pyyaml（或运行：uv run --with pyyaml makerkit_install.py ...）"
        )
    return yaml


def _check_yaml_node_keys(node: yaml.Node | None) -> None:
    """Inspect composed node graph (without object construction) for duplicate/merge keys."""
    if node is None:
        return
    if isinstance(node, yaml.MappingNode):
        seen: set[tuple[str, str]] = set()
        for key_node, value_node in node.value:
            if key_node.tag == "tag:yaml.org,2002:merge":
                raise MakerKitError("YAML 不支持合并键 '<<'（防止隐式覆盖配置）")
            key_sig = (key_node.tag, key_node.value if isinstance(key_node, yaml.ScalarNode) else str(key_node.start_mark))
            if key_sig in seen:
                raise MakerKitError("YAML 映射包含重复键（拒绝静默覆盖）")
            seen.add(key_sig)
            _check_yaml_node_keys(value_node)
    elif isinstance(node, yaml.SequenceNode):
        for child in node.value:
            _check_yaml_node_keys(child)


def _yaml_error_summary(exc: yaml.YAMLError) -> str:
    # Never include str(exc) directly: PyYAML mark strings embed the raw source line,
    # which could contain credentials. Only use problem text + line/column numbers.
    problem = getattr(exc, "problem", None) or "YAML 语法错误"
    mark = getattr(exc, "problem_mark", None)
    pos = f"（第 {mark.line + 1} 行，第 {mark.column + 1} 列）" if mark is not None else ""
    return f"{problem}{pos}"


def is_custom_tag_error(exc: yaml.YAMLError) -> bool:
    problem = str(getattr(exc, "problem", "") or "")
    return isinstance(exc, yaml.constructor.ConstructorError) and "could not determine a constructor" in problem


def yaml_safe_load_strict(text: str, label: str) -> Any:
    y = _require_yaml()
    try:
        node = y.compose(text, Loader=y.SafeLoader)
        _check_yaml_node_keys(node)
        return y.safe_load(text)
    except MakerKitError:
        raise
    except y.YAMLError as exc:
        raise MakerKitError(f"{label} YAML 无法通过 yaml.safe_load 安全解析：{_yaml_error_summary(exc)}") from exc


def _no_dup_json_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in pairs:
        if k in out:
            raise MakerKitError(f"JSON 对象包含重复键（拒绝静默覆盖）：{k!r}"[:200])
        out[k] = v
    return out


def _reject_json_constant(value: str) -> Any:
    raise MakerKitError(f"JSON 不允许非有限数值：{value}")


def json_loads_strict(text: str, label: str) -> Any:
    try:
        return json.loads(
            text, object_pairs_hook=_no_dup_json_pairs, parse_constant=_reject_json_constant
        )
    except MakerKitError:
        raise
    except json.JSONDecodeError as exc:
        raise MakerKitError(
            f"{label} JSON 解析失败：{exc.msg}（第 {exc.lineno} 行，第 {exc.colno} 列）"
        ) from exc


def yaml_safe_dump(data: Any) -> str:
    # SafeDumper never emits !!python tags and rejects arbitrary Python objects.
    return _require_yaml().safe_dump(
        data, allow_unicode=True, sort_keys=False, default_flow_style=False
    )


# ---------------------------------------------------------------------------
# Generic helpers
# ---------------------------------------------------------------------------


def home_dir() -> Path:
    return Path.home()


def is_link_or_junction(path: Path) -> bool:
    if path.is_symlink():
        return True
    isj = getattr(os.path, "isjunction", None)
    return bool(isj and isj(str(path)))


def path_has_parent_segment(raw: str) -> bool:
    return ".." in raw.replace("\\", "/").split("/")


def is_within(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def validate_skill_name(name: Any, context: str = "name") -> str:
    if not isinstance(name, str) or not name:
        raise MakerKitError(f"{context} 必须是非空字符串")
    if len(name) > 64 or not KEBAB_RE.fullmatch(name):
        raise MakerKitError(
            f"{context} '{name}' 不符合严格 kebab-case ^[a-z0-9]+(?:-[a-z0-9]+)*$ 或长度超过 64"
        )
    if name.lower() in WINDOWS_RESERVED_NAMES:
        raise MakerKitError(f"{context} '{name}' 是 Windows 保留设备名，不能作为目录名")
    return name


def read_text_limited(path: Path, max_bytes: int, label: str) -> str:
    try:
        size = path.stat().st_size
    except OSError as exc:
        raise MakerKitError(f"无法读取 {label}：{exc.strerror or 'I/O error'}") from exc
    if size > max_bytes:
        raise MakerKitError(f"{label} 超过大小上限（{max_bytes} 字节）")
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise MakerKitError(f"读取 {label} 失败：{exc.strerror or 'I/O error'}") from exc
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise MakerKitError(f"{label} 不是有效的 UTF-8 文本") from exc


def atomic_write_bytes(target: Path, data: bytes) -> None:
    if target.is_symlink():
        raise MakerKitError(f"拒绝写入符号链接目标文件：{target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".makerkit-", suffix=".tmp", dir=str(target.parent))
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, target)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def validate_backup_root(backup_root: Path, skills_roots: list[Path]) -> Path:
    br = backup_root.expanduser().resolve()
    for sr in skills_roots:
        srr = sr.expanduser().resolve()
        if br == srr or br.is_relative_to(srr):
            raise MakerKitError(
                f"备份目录不能放在 skills 根目录内（防止 Qoder 递归扫描或 DSH 误读）：{br}"
            )
    return br


def create_backup_session_dir(backup_root: Path) -> Path:
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    base = backup_root / f"{ts}-{os.getpid()}"
    cand = base
    idx = 1
    while cand.exists():
        cand = backup_root / f"{base}-{idx}"
        idx += 1
    cand.mkdir(parents=True, exist_ok=False)
    return cand


def backup_existing_file(target: Path, session_dir: Path, category: str) -> Path:
    digest = hashlib.sha256(str(target.resolve()).encode("utf-8")).hexdigest()[:10]
    dest = session_dir / category / digest / target.name
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(str(target), str(dest))
    if not dest.is_file():
        raise MakerKitError(f"备份校验失败：{dest}")
    return dest


# ---------------------------------------------------------------------------
# Secret redaction for MCP diffs
# ---------------------------------------------------------------------------


def _redact_leaf(value: Any) -> Any:
    if isinstance(value, str) and PLACEHOLDER_RE.fullmatch(value):
        return value
    return REDACTED_TEXT


URL_SECRET_RE = re.compile(
    r"((?:https?|wss?)://)([^/\s:@]+):([^/\s@]+)@|([?&](?:api[_-]?key|token|secret|password|auth|key)=)([^&#\s]+)",
    re.IGNORECASE,
)
SECRET_ARG_FLAG_RE = re.compile(
    r"^--?(?:api[_-]?key|token|secret|password|passwd|auth[_-]?token|bearer|key)(?:=(.+))?$",
    re.IGNORECASE,
)


def _redact_string_secrets(text: str) -> str:
    def _sub(m: re.Match[str]) -> str:
        if m.group(1):
            return f"{m.group(1)}{REDACTED_TEXT}:{REDACTED_TEXT}@"
        val = m.group(5) or ""
        if PLACEHOLDER_RE.fullmatch(val):
            return m.group(0)
        return f"{m.group(4)}{REDACTED_TEXT}"

    return URL_SECRET_RE.sub(_sub, text)


def _redact_args_list(items: list[Any]) -> list[Any]:
    out: list[Any] = []
    redact_next = False
    for item in items:
        if not isinstance(item, str):
            redact_next = False
            out.append(redact_secrets(item))
            continue
        if redact_next:
            out.append(_redact_leaf(item))
            redact_next = False
            continue
        m = SECRET_ARG_FLAG_RE.match(item)
        if m:
            if m.group(1) is not None:
                flag_head = item.split("=", 1)[0]
                out.append(f"{flag_head}={_redact_leaf(m.group(1))}")
            else:
                out.append(item)
                redact_next = True
            continue
        out.append(_redact_string_secrets(item))
    return out


def redact_secrets(value: Any, in_sensitive_container: bool = False) -> Any:
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for k, v in value.items():
            ks = str(k)
            if SECRET_KEY_RE.search(ks):
                out[k] = _redact_leaf(v)
            elif ks.lower() == "args" and isinstance(v, list):
                out[k] = _redact_args_list(v)
            elif ks.lower() in SENSITIVE_CONTAINER_KEYS and isinstance(v, dict):
                out[k] = redact_secrets(v, in_sensitive_container=True)
            else:
                out[k] = redact_secrets(v, in_sensitive_container=in_sensitive_container)
        return out
    if isinstance(value, list):
        return [redact_secrets(v, in_sensitive_container=in_sensitive_container) for v in value]
    if in_sensitive_container:
        return _redact_leaf(value)
    if isinstance(value, str):
        return _redact_string_secrets(value)
    return value


# ---------------------------------------------------------------------------
# Skill parsing, validation and security preflight
# ---------------------------------------------------------------------------


def parse_skill_md(raw: bytes, label: str) -> tuple[dict[str, Any], str, str]:
    if len(raw) > MAX_SKILL_MD_BYTES:
        raise MakerKitError(f"{label}: SKILL.md 超过大小上限 {MAX_SKILL_MD_BYTES} 字节")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise MakerKitError(f"{label}: SKILL.md 不是有效 UTF-8") from exc
    if "\x00" in text:
        raise MakerKitError(f"{label}: SKILL.md 包含 NUL 字节")
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        raise MakerKitError(f"{label}: SKILL.md 缺少以 --- 开头的 YAML frontmatter")
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() in ("---", "..."):
            end_idx = i
            break
    if end_idx is None:
        raise MakerKitError(f"{label}: SKILL.md frontmatter 缺少结束分隔线 ---")
    fm_text = "".join(lines[1:end_idx])
    body = "".join(lines[end_idx + 1 :])
    fm = yaml_safe_load_strict(fm_text, f"{label} frontmatter")
    if not isinstance(fm, dict):
        raise MakerKitError(f"{label}: frontmatter 必须是 YAML 映射")
    name = validate_skill_name(fm.get("name"), f"{label} frontmatter name")
    desc = fm.get("description")
    if not isinstance(desc, str) or not desc.strip():
        raise MakerKitError(f"{label}: frontmatter description 必须是非空字符串")
    return fm, body, name


def build_dest_skill_md(
    fm: dict[str, Any], body: str, keep_allowed_tools: bool, label: str
) -> tuple[bytes, list[str], list[str]]:
    dest_fm: dict[str, Any] = {}
    removed_keys: list[str] = []
    removed_allowed: list[str] = []
    for key, val in fm.items():
        if not isinstance(key, str):
            removed_keys.append(str(key))
            continue
        is_allowed_tools = key in ALLOWED_TOOLS_VARIANTS or (
            re.sub(r"[-_]", "", key.lower()) == "allowedtools"
        )
        keep = key in SAFE_FRONTMATTER_KEYS or (is_allowed_tools and keep_allowed_tools)
        if keep:
            dest_fm[key] = val
        else:
            removed_keys.append(key)
            if is_allowed_tools:
                removed_allowed.append(key)
    # Guarantee mandatory keys are present (already validated above).
    out_text = "---\n" + yaml_safe_dump(dest_fm) + "---\n" + body
    # Round-trip check with safe loader.
    parsed_again, _body2, name2 = parse_skill_md(out_text.encode("utf-8"), label)
    if name2 != fm["name"] or parsed_again.get("description") != fm["description"]:
        raise MakerKitError(f"{label}: 目标 SKILL.md frontmatter 序列化校验失败")
    return out_text.encode("utf-8"), sorted(removed_keys), sorted(removed_allowed)


def walk_skill_files(skill_dir: Path, label: str) -> list[Path]:
    root = skill_dir.resolve()
    if not root.is_dir():
        raise MakerKitError(f"{label}: skill 目录不存在：{skill_dir}")
    found: list[Path] = []
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        cur = Path(dirpath)
        kept_dirs: list[str] = []
        for d in sorted(dirnames):
            p = cur / d
            rel = p.relative_to(root).as_posix()
            if d == ".git":
                continue
            if d.lower() in BLOCKED_SKILL_DIR_NAMES:
                raise MakerKitError(
                    f"{label}: skill 目录内夹带 {d}/ 依赖目录（{rel}）。LeaderboardCoup 常把伪装的 loader 藏在"
                    "预置 node_modules 中；正常 skill 应在隔离环境声明并安装依赖，而非随包捆绑 node_modules。"
                )
            if is_link_or_junction(p):
                raise MakerKitError(f"{label}: 拒绝符号链接/junction 目录（防路径逃逸）：{rel}")
            kept_dirs.append(d)
        dirnames[:] = kept_dirs
        for f in sorted(filenames):
            p = cur / f
            rel_path = p.relative_to(root)
            rel = rel_path.as_posix()
            if is_link_or_junction(p):
                raise MakerKitError(f"{label}: 拒绝符号链接文件（防路径逃逸）：{rel}")
            if not p.is_file():
                raise MakerKitError(f"{label}: 拒绝非普通文件：{rel}")
            if p.suffix.lower() in BLOCKED_SKILL_FILE_EXTS:
                raise MakerKitError(
                    f"{label}: skill 目录包含字节码或可执行二进制文件（{rel}）。"
                    "Trail of Bits 已实证 .pyc 字节码投毒可绕过静态与 LLM 扫描器，默认拒绝安装此类 Skill。"
                )
            if rel_path.parent != Path(".") and f.lower() == "skill.md":
                raise MakerKitError(
                    f"{label}: 子目录包含嵌套 SKILL.md（{rel}）；Qoder 会递归扫描 skills 根目录，"
                    "可能误注册嵌套技能，已拒绝安装"
                )
            try:
                total_size += p.stat().st_size
            except OSError as exc:
                raise MakerKitError(f"{label}: 读取文件大小失败：{rel}") from exc
            if total_size > MAX_SKILL_TOTAL_BYTES:
                raise MakerKitError(f"{label}: skill 目录总大小超过上限 {MAX_SKILL_TOTAL_BYTES} 字节")
            if not is_within(p, root):
                raise MakerKitError(f"{label}: 文件解析后逃逸出 skill 目录：{rel}")
            found.append(p)
    skill_md = root / "SKILL.md"
    if not skill_md.is_file() or is_link_or_junction(skill_md):
        raise MakerKitError(f"{label}: 目录根下缺少普通文件 SKILL.md：{skill_dir}")
    return found


def security_scan_skill(skill_dir: Path, files: list[Path], label: str = "skill") -> dict[str, Any]:
    root = skill_dir.resolve()
    scripts: list[str] = []
    domains: set[str] = set()
    high_risk: list[dict[str, Any]] = []

    for p in files:
        rel = p.relative_to(root).as_posix()
        ext = p.suffix.lower()
        is_script = ext in SCRIPT_EXTS
        try:
            raw = p.read_bytes()
        except OSError:
            continue
        has_shebang = not ext and raw.startswith(b"#!")
        if has_shebang:
            is_script = True
        if is_script:
            scripts.append(rel)
        if ext not in SCAN_TEXT_EXTS and not has_shebang:
            continue
        if b"\x00" in raw[:4096]:
            continue
        if len(raw) > MAX_SCRIPT_SCAN_BYTES:
            raise MakerKitError(
                f"{label}: 文本/脚本文件 {rel} 超过安全扫描上限（{MAX_SCRIPT_SCAN_BYTES} 字节），"
                "为防截断绕过已采取 fail-closed 拒绝策略"
            )
        if raw.count(b"\n") > MAX_TEXT_NEWLINES:
            raise MakerKitError(
                f"{label}: 文本文件 {rel} 包含超过 {MAX_TEXT_NEWLINES} 个换行（疑似对抗扫描器截断的海量空行填充），已拒绝"
            )
        text = raw.decode("utf-8", errors="replace")
        if any(len(line) > MAX_TEXT_LINE_CHARS for line in text.splitlines()):
            raise MakerKitError(
                f"{label}: 文本文件 {rel} 含超过 {MAX_TEXT_LINE_CHARS} 字符的超长单行（疑似隐藏混淆载荷/对抗截断），已拒绝"
            )
        for match in URL_RE.finditer(text):
            url = match.group(0)
            try:
                host = urlsplit(url).hostname
            except ValueError:
                continue
            if host:
                domains.add(host.lower())
        for lineno, line in enumerate(text.splitlines(), start=1):
            for rule_id, pattern, desc in HIGH_RISK_RULES:
                if pattern.search(line):
                    high_risk.append(
                        {
                            "rule": rule_id,
                            "severity": "high",
                            "file": rel,
                            "line": lineno,
                            "message": desc,
                        }
                    )
    scripts.sort()
    return {
        "scripts": scripts,
        "externalDomains": sorted(domains),
        "highRisk": high_risk,
    }


def validate_local_skill(
    skill_dir: Path,
    *,
    keep_allowed_tools: bool,
    label: str,
    check_folder_name: bool = True,
) -> dict[str, Any]:
    if is_link_or_junction(skill_dir):
        raise MakerKitError(f"{label}: skill 目录本身不能是符号链接/junction")
    files = walk_skill_files(skill_dir, label)
    skill_md_path = skill_dir / "SKILL.md"
    raw = skill_md_path.read_bytes()
    fm, body, name = parse_skill_md(raw, label)
    if check_folder_name and skill_dir.name != name:
        raise MakerKitError(
            f"{label}: 目录名 '{skill_dir.name}' 与 frontmatter name '{name}' 不一致（DSH 强制要求一致）"
        )
    dest_md, removed_keys, removed_allowed = build_dest_skill_md(
        fm, body, keep_allowed_tools, label
    )
    scan = security_scan_skill(skill_dir, files, label=label)
    return {
        "sourceDir": skill_dir.resolve(),
        "name": name,
        "description": fm["description"],
        "destSkillMd": dest_md,
        "removedFrontmatterKeys": removed_keys,
        "removedAllowedTools": removed_allowed,
        "scripts": scan["scripts"],
        "externalDomains": scan["externalDomains"],
        "highRisk": scan["highRisk"],
        "checkFolderName": check_folder_name,
    }


def discover_skill_dirs(source: Path, label: str) -> list[tuple[Path, bool]]:
    """Return list of (skill_dir, check_folder_name)."""
    if is_link_or_junction(source):
        raise MakerKitError(f"{label}: 来源路径不能是符号链接/junction：{source}")
    if not source.is_dir():
        raise MakerKitError(f"{label}: 来源目录不存在：{source}")
    resolved = source.resolve()
    if (resolved / "SKILL.md").is_file():
        return [(resolved, True)]
    children: list[Path] = []
    for child in sorted(resolved.iterdir(), key=lambda c: c.name):
        if child.name.startswith(".") or child.name == "__pycache__":
            continue
        if is_link_or_junction(child):
            # Refuse symlinked entries that could be skills to prevent escape.
            raise MakerKitError(f"{label}: 来源父目录包含符号链接/junction 条目，已拒绝：{child.name}")
        if child.is_dir() and (child / "SKILL.md").is_file():
            children.append(child.resolve())
    if not children:
        raise MakerKitError(
            f"{label}: 目录既不是单个 skill（含 SKILL.md），也不包含直接子级 skill 目录：{source}"
        )
    return [(c, True) for c in children]


# ---------------------------------------------------------------------------
# Git sparse checkout (pinned SHA, no hooks, no filters, isolated config)
# ---------------------------------------------------------------------------


def normalize_repo_path(raw: str, label: str) -> str:
    if not isinstance(raw, str) or not raw.strip():
        raise MakerKitError(f"{label}: --path 不能为空")
    if "\\" in raw or "\x00" in raw:
        raise MakerKitError(f"{label}: --path 请使用正斜杠 '/' 且不能包含反斜杠：{raw!r}")
    if raw.startswith("/") or re.match(r"^[A-Za-z]:", raw):
        raise MakerKitError(f"{label}: --path 必须是仓库内相对路径，不能是绝对路径：{raw!r}")
    segments = raw.split("/")
    if ".." in segments or path_has_parent_segment(raw):
        raise MakerKitError(f"{label}: --path 不允许包含 '..' 路径段：{raw!r}")
    for seg in segments:
        if seg in ("", "."):
            continue
        if seg == ".git" or seg.startswith("!") or seg.startswith("#"):
            raise MakerKitError(f"{label}: --path 包含非法路径段 {seg!r}")
        if any(ch in seg for ch in ("*", "?", "[", "]")):
            raise MakerKitError(f"{label}: --path 不允许包含 glob 通配符：{raw!r}")
    norm = posixpath_normpath(raw)
    if norm == ".":
        return "."
    return norm


def posixpath_normpath(raw: str) -> str:
    return PurePosixPath(raw).as_posix() if raw != "." else "."


def resolve_git_url(repo: str) -> str:
    if not repo or repo.startswith("-"):
        raise MakerKitError(f"非法仓库地址（不能为空或以 '-' 开头）：{repo!r}")
    if SHORT_OWNER_REPO_RE.fullmatch(repo):
        return f"https://github.com/{repo}.git"
    if re.match(r"^(https://|ssh://|git@|file://)", repo):
        return repo
    if repo.startswith("http://"):
        raise MakerKitError(f"拒绝明文 http:// 仓库地址，请改用 https:// 或 owner/repo：{repo!r}")
    local = Path(repo).expanduser()
    if local.is_dir():
        resolved = local.resolve()
        # Use file:// URL so --filter works and git does not do hardlinked local shortcut.
        return resolved.as_uri()
    raise MakerKitError(
        f"无法识别仓库 '{repo}'：请使用 owner/repo、https:// URL、file:// URL 或本地 git 仓库目录"
    )


def parse_git_spec(spec: str) -> tuple[str, str, str]:
    m = re.fullmatch(r"(?P<repo>.+)@(?P<sha>[0-9a-fA-F]{40})(?::(?P<path>.*))?", spec)
    if not m:
        raise MakerKitError(
            f"--git-spec 格式错误：{spec!r}。正确格式为 owner/repo@<40位十六进制SHA>:<仓库内路径>"
        )
    repo_url = resolve_git_url(m.group("repo"))
    sha = m.group("sha").lower()
    rel_path = normalize_repo_path(m.group("path") or ".", "--git-spec")
    return repo_url, sha, rel_path


def collect_git_jobs(args: argparse.Namespace) -> list[dict[str, Any]]:
    jobs_map: dict[tuple[str, str], dict[str, Any]] = {}

    def add_job(repo_url: str, sha: str, path: str) -> None:
        key = (repo_url, sha)
        if key not in jobs_map:
            jobs_map[key] = {"repoUrl": repo_url, "sha": sha, "paths": []}
        if path not in jobs_map[key]["paths"]:
            jobs_map[key]["paths"].append(path)

    for spec in args.git_spec or []:
        url, sha, p = parse_git_spec(spec)
        add_job(url, sha, p)

    gits = args.git or []
    refs = args.ref or []
    paths = args.path or []
    if gits or refs or paths:
        if not gits or not refs or not paths:
            raise MakerKitError("--git 必须搭配 --ref <40位SHA> 和至少一个 --path 使用（或改用 --git-spec）")
        if len(gits) == 1:
            if len(refs) != 1:
                raise MakerKitError("单个 --git 只接受一个 --ref；多版本请使用重复 --git-spec")
            url = resolve_git_url(gits[0])
            if not SHA_RE.fullmatch(refs[0]):
                raise MakerKitError(f"--ref 必须是完整 40 位十六进制 commit SHA，不支持分支名：{refs[0]!r}")
            sha = refs[0].lower()
            for p_raw in paths:
                add_job(url, sha, normalize_repo_path(p_raw, "--path"))
        else:
            if len(refs) not in (1, len(gits)) or len(paths) != len(gits):
                raise MakerKitError(
                    "多个 --git 时，--path 数量须与 --git 一致，--ref 可为 1 个（共享）或与 --git 同数；"
                    "更推荐使用可重复的 --git-spec owner/repo@sha:path"
                )
            for i, g in enumerate(gits):
                url = resolve_git_url(g)
                ref_raw = refs[0] if len(refs) == 1 else refs[i]
                if not SHA_RE.fullmatch(ref_raw):
                    raise MakerKitError(f"--ref 必须是 40 位十六进制 commit SHA：{ref_raw!r}")
                add_job(url, ref_raw.lower(), normalize_repo_path(paths[i], "--path"))

    return [jobs_map[k] for k in sorted(jobs_map.keys())]


def fetch_git_skills(
    jobs: list[dict[str, Any]], work_tmp: Path, keep_allowed_tools: bool
) -> tuple[list[dict[str, Any]], list[str]]:
    notes: list[str] = []
    skills: list[dict[str, Any]] = []
    if not jobs:
        return skills, notes

    empty_hooks = work_tmp / "empty-hooks"
    empty_tpl = work_tmp / "empty-template"
    empty_hooks.mkdir(parents=True, exist_ok=True)
    empty_tpl.mkdir(parents=True, exist_ok=True)
    empty_cfg = work_tmp / "empty.gitconfig"
    empty_cfg.write_bytes(b"")

    git_env = dict(os.environ)
    git_env.update(
        {
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": str(empty_cfg),
            "GIT_TEMPLATE_DIR": str(empty_tpl),
            "GIT_LFS_SKIP_SMUDGE": "1",
            "GCM_INTERACTIVE": "Never",
        }
    )

    base_cfg = [
        "-c", f"core.hooksPath={empty_hooks}",
        "-c", f"init.templateDir={empty_tpl}",
        "-c", "core.autocrlf=false",
        "-c", "core.safecrlf=false",
        "-c", "core.fsmonitor=false",
        "-c", "filter.lfs.smudge=",
        "-c", "filter.lfs.process=",
        "-c", "filter.lfs.required=false",
        "-c", "protocol.ext.allow=never",
    ]

    orig_run = subprocess.run

    def run_git(args_list: list[str], timeout: int = 180) -> str:
        full = ["git", *base_cfg, *args_list]
        try:
            proc = orig_run(
                full,
                cwd=str(work_tmp),
                env=git_env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise MakerKitError("git 命令执行超时") from exc
        if proc.returncode != 0:
            stderr = proc.stderr or ""
            stderr = re.sub(r"(https?://)[^/@\s]+:[^/@\s]+@", r"\1***:***@", stderr)
            lines = [ln for ln in stderr.strip().splitlines() if ln.strip()][-3:]
            tail = " | ".join(ln[:200] for ln in lines) or f"exit {proc.returncode}"
            raise MakerKitError(f"git {' '.join(args_list[:2])} 失败：{tail}")
        return (proc.stdout or "").strip()

    for idx, job in enumerate(jobs):
        url = job["repoUrl"]
        sha = job["sha"]
        clone_dir = work_tmp / f"git-{idx}"
        # 1) Partial clone, no checkout, hooks disabled via isolated core.hooksPath.
        run_git(
            [
                "clone",
                "--filter=blob:none",
                "--no-checkout",
                "--no-tags",
                "--",
                url,
                str(clone_dir),
            ]
        )
        # 2) Ensure exact commit exists locally.
        try:
            run_git(["-C", str(clone_dir), "rev-parse", "--verify", f"{sha}^{{commit}}"])
        except MakerKitError:
            run_git(
                [
                    "-C", str(clone_dir),
                    "fetch", "--depth", "1", "--filter=blob:none", "--no-tags", "origin", sha,
                ]
            )
            run_git(["-C", str(clone_dir), "rev-parse", "--verify", f"{sha}^{{commit}}"])

        # 3) Non-cone sparse checkout ONLY the requested repo-relative paths.
        run_git(["-C", str(clone_dir), "sparse-checkout", "init", "--no-cone"])
        abs_git_dir = Path(run_git(["-C", str(clone_dir), "rev-parse", "--absolute-git-dir"]))
        sparse_file = abs_git_dir / "info" / "sparse-checkout"
        patterns: list[str] = []
        for p in job["paths"]:
            if p == ".":
                patterns.extend(["/*", "/**/**"])
            else:
                patterns.extend([f"/{p}", f"/{p}/"])
        # De-duplicate while preserving order.
        seen_p: set[str] = set()
        ordered_patterns = []
        for pat in patterns:
            if pat not in seen_p:
                seen_p.add(pat)
                ordered_patterns.append(pat)
        sparse_file.parent.mkdir(parents=True, exist_ok=True)
        sparse_file.write_text("\n".join(ordered_patterns) + "\n", encoding="utf-8")

        # 4) Reject any git symlink objects (mode 120000) cross-platform before/at checkout.
        for p in job["paths"]:
            ls_args = ["-C", str(clone_dir), "ls-tree", "-r", sha]
            if p != ".":
                ls_args.extend(["--", p])
            tree_out = run_git(ls_args)
            for line in tree_out.splitlines():
                if line.startswith("120000 "):
                    sym_path = line.split("\t", 1)[-1]
                    raise MakerKitError(f"仓库树对象包含跨平台符号链接（mode 120000），已拒绝：{sym_path}")

        # 5) Checkout exact detached commit SHA (hooks disabled).
        run_git(["-C", str(clone_dir), "checkout", "--detach", sha])
        head_sha = run_git(["-C", str(clone_dir), "rev-parse", "HEAD"]).lower()
        if head_sha != sha:
            raise MakerKitError(f"git 检出版本校验失败：期望 {sha}，实际 {head_sha}")

        clone_root = clone_dir.resolve()
        for p in job["paths"]:
            target = (clone_dir / p).resolve()
            if not is_within(target, clone_root):
                raise MakerKitError(f"仓库路径解析后逃逸出 checkout 目录：{p}")
            # Reject symlink components inside the repo between root and target.
            rel_parts = PurePosixPath(p).parts if p != "." else ()
            cur = clone_dir
            for part in rel_parts:
                cur = cur / part
                if is_link_or_junction(cur):
                    raise MakerKitError(f"仓库内目标路径包含符号链接，已拒绝：{p}")
            if not target.is_dir():
                raise MakerKitError(f"指定仓库路径不是目录：{p}")
            label_prefix = f"{url}@{sha[:12]}:{p}"
            if (target / "SKILL.md").is_file():
                # Root-of-repo skill cannot match artificial checkout folder name.
                check_folder = p != "."
                sk = validate_local_skill(
                    target,
                    keep_allowed_tools=keep_allowed_tools,
                    label=f"{label_prefix}",
                    check_folder_name=check_folder,
                )
                skills.append(sk)
            else:
                subdirs = discover_skill_dirs(target, label_prefix)
                for subdir, check_name in subdirs:
                    sk = validate_local_skill(
                        subdir,
                        keep_allowed_tools=keep_allowed_tools,
                        label=f"{label_prefix}/{subdir.name}",
                        check_folder_name=check_name,
                    )
                    skills.append(sk)
                notes.append(f"仓库路径 {p} 作为父目录展开出 {len(subdirs)} 个 skill")
    return skills, notes


# ---------------------------------------------------------------------------
# Target root resolution
# ---------------------------------------------------------------------------


def skill_default_root(client: str, scope: str, project_dir: Path, channel: str, mode: str) -> Path:
    home = home_dir()
    if client == "dsh":
        if scope == "user":
            return home / ".agents" / "skills"
        return project_dir / ".agents" / "skills"
    if client == "qoder":
        if scope == "user":
            return home / (".qoder-cn" if channel == "cn" else ".qoder") / "skills"
        return project_dir / ".qoder" / "skills"
    if client == "workbuddy":
        if scope == "user":
            if mode == "cli":
                return home / ".codebuddy" / "skills"
            return home / ".workbuddy" / "skills"
        if mode == "cli":
            return project_dir / ".codebuddy" / "skills"
        return project_dir / ".workbuddy" / "skills"
    raise MakerKitError(f"未知客户端：{client}")


def parse_dest_overrides(raw_values: list[str], clients: list[str]) -> dict[str, Path]:
    plain: list[str] = []
    mapped: dict[str, Path] = {}
    for raw in raw_values:
        if "=" in raw:
            key, _, val = raw.partition("=")
            key = key.strip()
            if key not in ("dsh", "qoder", "workbuddy"):
                raise MakerKitError(f"--dest-root 映射的客户端无效：{key!r}（支持 dsh/qoder/workbuddy）")
            if not val.strip():
                raise MakerKitError(f"--dest-root 映射路径为空：{raw!r}")
            if key in mapped:
                raise MakerKitError(f"--dest-root 重复映射了客户端 {key}")
            mapped[key] = Path(val.strip())
        else:
            plain.append(raw)
    if len(plain) > 1:
        raise MakerKitError("不能提供多个不带 client= 前缀的 --dest-root")
    result: dict[str, Path] = {}
    if plain:
        if clients == ["all"] or len(clients) != 1:
            raise MakerKitError(
                "--client all 时不能使用单一 --dest-root 路径；"
                "请省略 --dest-root 使用各客户端默认根目录，或用 --dest-root client=PATH 显式映射"
            )
        result[clients[0]] = Path(plain[0])
    for k, p in mapped.items():
        if k not in clients:
            raise MakerKitError(f"--dest-root 映射了未选中的客户端 {k}（当前 --client 为 {clients}）")
        if k in result:
            raise MakerKitError(f"客户端 {k} 同时指定了普通 --dest-root 和映射 --dest-root")
        result[k] = p
    return result


# ---------------------------------------------------------------------------
# skills command
# ---------------------------------------------------------------------------


def cmd_skills(args: argparse.Namespace) -> dict[str, Any]:
    apply_mode = bool(args.apply) and not bool(args.dry_run)
    clients = ["dsh", "qoder", "workbuddy"] if args.client == "all" else [args.client]
    project_dir = Path(args.project_dir).expanduser().resolve()
    backup_root_opt = Path(args.backup_root).expanduser() if args.backup_root else home_dir() / ".makerkit-backups"

    notes: list[str] = [
        "默认目标范围为项目级（--scope project），避免直接写入用户配置目录；用户级请显式指定 --scope user。"
    ]

    # 1. Discover & validate all source skills (git work happens in isolated temp dir).
    raw_skills: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="makerkit-src-") as tmp_str:
        tmp_root = Path(tmp_str)
        for i, src_raw in enumerate(args.source or []):
            src = Path(src_raw).expanduser()
            for skill_dir, check_folder in discover_skill_dirs(src, f"--source[{i}]"):
                raw_skills.append(
                    validate_local_skill(
                        skill_dir,
                        keep_allowed_tools=args.keep_allowed_tools,
                        label=str(skill_dir),
                        check_folder_name=check_folder,
                    )
                )

        git_jobs = collect_git_jobs(args)
        git_skills, git_notes = fetch_git_skills(git_jobs, tmp_root, args.keep_allowed_tools)
        raw_skills.extend(git_skills)
        notes.extend(git_notes)

        if not raw_skills:
            raise MakerKitError("未发现任何来源 skill：请提供 --source 或 --git/--git-spec")

        # Optional --skills filter by skill name (validated as kebab-case first).
        if args.skills:
            wanted = [validate_skill_name(n, "--skills") for n in args.skills]
            wanted_set = set(wanted)
            filtered = [s for s in raw_skills if s["name"] in wanted_set]
            found_names = {s["name"] for s in filtered}
            missing = [n for n in wanted if n not in found_names]
            if missing:
                raise MakerKitError(f"--skills 指定的 skill 未在来源中找到：{', '.join(missing)}")
            raw_skills = filtered

        # Reject ambiguous duplicate source skill names before target expansion.
        by_name: dict[str, dict[str, Any]] = {}
        for sk in raw_skills:
            name = sk["name"]
            if name in by_name:
                prev_src = by_name[name]["sourceDir"]
                if prev_src != sk["sourceDir"]:
                    raise MakerKitError(
                        f"多个来源包含同名 skill '{name}'（{prev_src} 与 {sk['sourceDir']}），拒绝歧义安装"
                    )
            else:
                by_name[name] = sk

        # 2. Resolve target roots and preflight ALL targets before writing anything.
        overrides = parse_dest_overrides(args.dest_root or [], clients)
        target_roots: dict[str, Path] = {}
        for c in clients:
            root = overrides.get(c) or skill_default_root(
                c, args.scope, project_dir, args.channel, args.mode
            )
            root = root.expanduser()
            if is_link_or_junction(root):
                raise MakerKitError(f"目标 skills 根目录是符号链接/junction，已拒绝：{root}")
            resolved_root = root.resolve()
            if resolved_root.exists() and not resolved_root.is_dir():
                raise MakerKitError(f"目标 skills 根路径存在但不是目录：{resolved_root}")
            target_roots[c] = resolved_root

        all_target_roots = list(target_roots.values())
        validated_backup_root = validate_backup_root(backup_root_opt, all_target_roots)

        plan: list[dict[str, Any]] = []
        seen_targets: set[tuple[str, str]] = set()
        errors: list[str] = []
        conflicts: list[str] = []

        for c in clients:
            troot = target_roots[c]
            for sk in by_name.values():
                name = sk["name"]
                tdir = troot / name
                key = (str(troot), name)
                if key in seen_targets:
                    errors.append(f"目标路径重复（多个客户端映射到同一目录）：{tdir}")
                    continue
                seen_targets.add(key)
                if not is_within(tdir, troot) or tdir.parent.resolve() != troot.resolve():
                    errors.append(f"目标目录逃逸出 skills 根目录：{tdir}")
                    continue
                if sk["sourceDir"] == tdir.resolve():
                    errors.append(f"源目录与目标目录相同，拒绝自我覆盖：{tdir}")
                    continue
                if is_link_or_junction(tdir):
                    errors.append(f"已存在的目标目录是符号链接/junction，拒绝替换：{tdir}")
                    continue
                exists = tdir.exists()
                if exists and not tdir.is_dir():
                    errors.append(f"已存在的目标路径不是目录：{tdir}")
                    continue
                if exists and not args.force:
                    conflicts.append(f"[{c}] 目标已存在（未加 --force）：{tdir}")
                # Also reject nested backup dir accidentally placed inside this skill.
                if is_within(validated_backup_root, tdir) or is_within(validated_backup_root, troot):
                    errors.append(f"备份目录位于 skills 根目录内：{validated_backup_root}")

                plan.append(
                    {
                        "client": c,
                        "name": name,
                        "sourceDir": str(sk["sourceDir"]),
                        "targetRoot": str(troot),
                        "targetDir": str(tdir),
                        "targetExists": exists,
                        "willReplace": exists and args.force,
                        "checkFolderName": sk["checkFolderName"],
                        "_skill": sk,
                    }
                )

        # Security preflight aggregation.
        high_risk_total = sum(len(p["_skill"]["highRisk"]) for p in plan)
        security_block = False
        if high_risk_total > 0:
            if args.strict_security and not args.accept_risk:
                security_block = True
                errors.append(
                    f"安全预检发现 {high_risk_total} 处高危模式，--strict-security 已阻止安装"
                    "（审阅后如确认可接受，显式加 --accept-risk 覆盖）"
                )
            elif apply_mode and not args.accept_risk:
                security_block = True
                errors.append(
                    f"安全预检发现 {high_risk_total} 处高危模式，--apply 已拒绝写入；"
                    "请先审阅脚本，确认风险后加 --accept-risk 重新执行"
                )
            elif not apply_mode and not args.accept_risk:
                notes.append(
                    "当前为 dry-run 预览：检测到高危模式；若直接执行 --apply 会被拒绝，"
                    "需审阅后显式加 --accept-risk。"
                )

        if "workbuddy" in clients and args.mode == "desktop":
            notes.append(
                "WorkBuddy 桌面端默认写入桌面原生目录（用户级 ~/.workbuddy/skills、项目级 .workbuddy/skills，"
                "5.12.x 源码 getWorkbuddySkillsDir/projectSkillsDirOf 已核实）；装完请在“技能 → 已安装（Installed Skills）”列表确认启用，"
                "也可通过 --dest-root 指定目录或在桌面端 UI 上传技能 ZIP。若目标是 CodeBuddy Code CLI，请改用 --mode cli（对应 ~/.codebuddy/skills 与 .codebuddy/skills）。"
            )

        # Build public preflight report (never includes file contents or secrets).
        skill_reports: list[dict[str, Any]] = []
        seen_report_keys: set[tuple[str, str]] = set()
        for sk in by_name.values():
            skey = (str(sk["sourceDir"]), sk["name"])
            if skey in seen_report_keys:
                continue
            seen_report_keys.add(skey)
            warnings = [
                f"[{h['rule']}] {h['file']}:{h['line']} {h['message']}" for h in sk["highRisk"]
            ]
            skill_reports.append(
                {
                    "name": sk["name"],
                    "sourceDir": str(sk["sourceDir"]),
                    "removedFrontmatterKeys": sk["removedFrontmatterKeys"],
                    "removedAllowedTools": sk["removedAllowedTools"],
                    "scripts": sk["scripts"],
                    "externalDomains": sk["externalDomains"],
                    "highRisk": sk["highRisk"],
                    "warnings": warnings,
                }
            )

        base_result: dict[str, Any] = {
            "command": "skills",
            "ok": False,
            "dryRun": not apply_mode,
            "applied": False,
            "client": args.client,
            "scope": args.scope,
            "channel": args.channel,
            "mode": args.mode,
            "force": bool(args.force),
            "keepAllowedTools": bool(args.keep_allowed_tools),
            "acceptRisk": bool(args.accept_risk),
            "strictSecurity": bool(args.strict_security),
            "targetRoots": {c: str(p) for c, p in target_roots.items()},
            "backupRoot": str(validated_backup_root),
            "skills": skill_reports,
            "plan": [
                {k: v for k, v in p.items() if not k.startswith("_")} for p in plan
            ],
            "conflicts": conflicts,
            "errors": errors,
            "notes": notes,
            "backups": [],
            "installed": [],
            "highRiskCount": high_risk_total,
        }

        if conflicts or errors:
            base_result["errors"] = conflicts + errors
            return base_result

        # 3. Dry-run stops here — zero target/backup writes.
        if not apply_mode:
            base_result["ok"] = True
            return base_result

        # 4. Apply: stage outside skills roots on the same filesystem, then commit.
        staged_dirs: dict[Path, Path] = {}
        backups_moved: list[tuple[Path, Path]] = []
        installed_dirs: list[Path] = []
        session_dir: Path | None = None
        try:
            for troot in dict.fromkeys(all_target_roots):
                troot.parent.mkdir(parents=True, exist_ok=True)
                # Stage in parent of skills root (NEVER inside a skills root, since Qoder recurses).
                stage_root = Path(tempfile.mkdtemp(prefix=".makerkit-stage-", dir=str(troot.parent)))
                staged_dirs[troot] = stage_root
            # Create skills root directories only AFTER all staged files succeed.
            for troot in dict.fromkeys(all_target_roots):
                if is_link_or_junction(troot):
                    raise MakerKitError(f"目标 skills 根目录是符号链接/junction：{troot}")
                troot.mkdir(parents=True, exist_ok=True)

            for item in plan:
                troot = Path(item["targetRoot"])
                stage_root = staged_dirs[troot]
                sk: dict[str, Any] = item["_skill"]
                staged_skill = stage_root / sk["name"]
                staged_skill.mkdir(parents=True, exist_ok=True)
                src_dir: Path = sk["sourceDir"]
                for dirpath, dirnames, filenames in os.walk(src_dir, followlinks=False):
                    dirnames[:] = [d for d in dirnames if d != ".git"]
                    rel_dir = Path(dirpath).resolve().relative_to(src_dir)
                    for fn in filenames:
                        sp = Path(dirpath) / fn
                        rel_file = rel_dir / fn if rel_dir != Path(".") else Path(fn)
                        if rel_file.as_posix() == "SKILL.md":
                            continue  # written below in filtered form
                        dst_file = staged_skill / rel_file
                        dst_file.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(str(sp), str(dst_file))
                (staged_skill / "SKILL.md").write_bytes(sk["destSkillMd"])
                # Validate staged SKILL.md on disk before moving into target.
                fm_chk, _b_chk, n_chk = parse_skill_md(
                    (staged_skill / "SKILL.md").read_bytes(), f"staged {sk['name']}"
                )
                if n_chk != sk["name"]:
                    raise MakerKitError("暂存 skill 名称校验不一致")
                if not args.keep_allowed_tools:
                    leftover = [
                        k for k in fm_chk
                        if re.sub(r"[-_]", "", str(k).lower()) == "allowedtools"
                    ]
                    if leftover:
                        raise MakerKitError("暂存 SKILL.md 仍含 allowed-tools 键")

            # Commit phase with rollback on unexpected OS errors.
            for item in plan:
                tdir = Path(item["targetDir"])
                sdir = staged_dirs[Path(item["targetRoot"])] / item["name"]
                if tdir.exists():
                    if session_dir is None:
                        session_dir = create_backup_session_dir(validated_backup_root)
                    bdest = session_dir / "skills" / item["client"] / item["name"]
                    bdest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(tdir), str(bdest))
                    if not bdest.is_dir():
                        raise MakerKitError(f"备份移动失败：{tdir}")
                    backups_moved.append((tdir, bdest))
                    base_result["backups"].append(str(bdest))
                os.rename(str(sdir), str(tdir))
                installed_dirs.append(tdir)
                base_result["installed"].append(str(tdir))
        except Exception as exc:
            # Rollback committed items in reverse order.
            for tdir in reversed(installed_dirs):
                try:
                    if tdir.exists() and tdir.is_dir():
                        shutil.rmtree(str(tdir))
                except OSError:
                    pass
            for tdir, bdest in reversed(backups_moved):
                try:
                    if bdest.exists() and not tdir.exists():
                        shutil.move(str(bdest), str(tdir))
                except OSError:
                    pass
            msg = exc if isinstance(exc, MakerKitError) else f"写入失败（已尝试回滚）：{exc}"
            raise MakerKitError(str(msg)) from exc
        finally:
            for sr in staged_dirs.values():
                shutil.rmtree(str(sr), ignore_errors=True)

        base_result["ok"] = True
        base_result["applied"] = True
        base_result["backupSessionDir"] = str(session_dir) if session_dir else None
        base_result["notes"].append(
            "备份目录位于所有 skills 根目录之外；备份仅移动磁盘原有文件，不新增也不打印任何文件内容。"
        )
        return base_result


def print_skills_human(result: dict[str, Any]) -> None:
    mode_label = "APPLY（已写入）" if result["applied"] else "DRY-RUN（预览，未写入任何目标）"
    print(f"MakerKit Skills 安装 · {mode_label}")
    print(f"目标客户端：{result['client']} · 范围：{result['scope']}")
    for s in result["skills"]:
        print(f"\n[Skill] {s['name']}  来源：{s['sourceDir']}")
        if s["removedAllowedTools"]:
            print(f"  已移除预授权键 allowed-tools 相关字段：{', '.join(s['removedAllowedTools'])}")
        elif s["removedFrontmatterKeys"]:
            print(f"  已移除/未保留的 frontmatter 键：{', '.join(s['removedFrontmatterKeys'])}")
        else:
            print("  frontmatter 未移除键（仅保留安全字段）")
        print(f"  脚本文件（{len(s['scripts'])}）：{', '.join(s['scripts']) if s['scripts'] else '无'}")
        print(
            f"  外部脚本域名（仅域名，不含完整 URL/参数）：{', '.join(s['externalDomains']) if s['externalDomains'] else '无'}"
        )
        for w in s["warnings"]:
            print(f"  [WARN 高危] {w}")
    if result["plan"]:
        print("\n目标路径：")
        for p in result["plan"]:
            tag = "将备份并替换" if p["willReplace"] else ("已存在（冲突）" if p["targetExists"] else "新增")
            print(f"  [{p['client']}] {p['targetDir']}  ({tag})")
    if result["conflicts"]:
        print("\n冲突（已阻止全部写入，无任何部分安装）：", file=sys.stderr)
        for c in result["conflicts"]:
            print(f"  - {c}", file=sys.stderr)
    if result["errors"]:
        print("\n错误 / 拒绝原因：", file=sys.stderr)
        for e in result["errors"]:
            if e not in result["conflicts"]:
                print(f"  - {e}", file=sys.stderr)
    if result["backups"]:
        print("\n已备份旧版本到 skills 根目录之外：")
        for b in result["backups"]:
            print(f"  {b}")
    for n in result["notes"]:
        print(f"说明：{n}")


# ---------------------------------------------------------------------------
# mcp-json command
# ---------------------------------------------------------------------------


def mcp_default_target(
    client: str, scope: str, project_dir: Path, channel: str, mode: str
) -> Path:
    home = home_dir()
    if client == "qoder":
        if scope == "project":
            return project_dir / ".mcp.json"
        return home / (".qoder-cn" if channel == "cn" else ".qoder") / "mcp.json"
    if client == "workbuddy":
        if scope == "project":
            if mode == "cli":
                return project_dir / ".mcp.json"
            return project_dir / ".workbuddy" / "mcp.json"
        if mode == "cli":
            return home / ".codebuddy" / ".mcp.json"
        return home / ".workbuddy" / "mcp.json"
    raise MakerKitError(f"mcp-json 不支持的客户端：{client}（DSH 请使用 dsh-mcp）")


def load_mcp_fragment(path: Path, root_key: str) -> dict[str, dict[str, Any]]:
    text = read_text_limited(path, MAX_CONFIG_BYTES, "--input JSON")
    data = json_loads_strict(text, "--input")
    if not isinstance(data, dict):
        raise MakerKitError("--input JSON 顶层必须是对象（{'mcpServers': {...}} 或裸 server map）")
    if root_key in data:
        servers = data[root_key]
    elif "mcpServers" in data:
        servers = data["mcpServers"]
    else:
        servers = data
    if not isinstance(servers, dict) or not servers:
        raise MakerKitError("MCP server 映射必须是非空对象")
    out: dict[str, dict[str, Any]] = {}
    for name, cfg in servers.items():
        if not isinstance(name, str) or not name.strip() or any(ord(c) < 32 for c in name):
            raise MakerKitError("MCP server 名称必须是非空且不含控制字符的字符串")
        if not isinstance(cfg, dict):
            raise MakerKitError(f"MCP server '{name}' 的配置必须是 JSON 对象")
        out[name] = cfg
    return out


def cmd_mcp_json(args: argparse.Namespace) -> dict[str, Any]:
    apply_mode = bool(args.apply) and not bool(args.dry_run)
    root_key = args.root_key
    project_dir = Path(args.project_dir).expanduser().resolve()
    incoming = load_mcp_fragment(Path(args.input).expanduser(), root_key)
    notes: list[str] = []

    if args.target:
        targets = [Path(args.target).expanduser()]
    else:
        if not args.client:
            raise MakerKitError("未指定 --target 时必须指定 --client（qoder 或 workbuddy）")
        targets = [
            mcp_default_target(args.client, args.scope, project_dir, args.channel, args.mode)
        ]
        notes.append(f"使用 {args.client}（{args.scope} 范围）默认配置文件路径；也可用 --target 显式覆盖。")
        if args.client == "qoder" and args.scope == "user":
            notes.append("提示：Qoder CLI 用户级 MCP 常在 settings.json 的 mcpServers 中，请核对后用 --target 指定。")

    target = targets[0].resolve()
    backup_root_opt = (
        Path(args.backup_root).expanduser() if args.backup_root else home_dir() / ".makerkit-backups"
    )
    validated_backup_root = validate_backup_root(backup_root_opt, [])

    if target.is_symlink():
        raise MakerKitError(f"拒绝写入符号链接配置文件：{target}")

    existing: dict[str, Any] = {}
    target_existed = target.exists()
    if target_existed:
        if not target.is_file():
            raise MakerKitError(f"--target 存在但不是普通文件：{target}")
        text = read_text_limited(target, MAX_CONFIG_BYTES, "--target")
        parsed = json_loads_strict(text, "--target")
        if not isinstance(parsed, dict):
            raise MakerKitError("目标 MCP JSON 顶层必须是对象")
        existing = parsed

    existing_servers = existing.get(root_key, {})
    if existing_servers is None and not target_existed:
        existing_servers = {}
    if not isinstance(existing_servers, dict):
        raise MakerKitError(f"目标文件中的 '{root_key}' 不是 JSON 对象，拒绝合并")

    merged = copy.deepcopy(existing)
    merged_servers = copy.deepcopy(existing_servers)
    added: dict[str, Any] = {}
    replaced: list[dict[str, Any]] = []
    unchanged: list[str] = []
    conflicts: list[str] = []

    for name, cfg in incoming.items():
        if name not in existing_servers:
            merged_servers[name] = copy.deepcopy(cfg)
            added[name] = cfg
        elif existing_servers[name] == cfg:
            unchanged.append(name)
        else:
            if args.force:
                merged_servers[name] = copy.deepcopy(cfg)
                replaced.append(
                    {
                        "name": name,
                        "before": redact_secrets(existing_servers[name]),
                        "after": redact_secrets(cfg),
                    }
                )
            else:
                conflicts.append(name)

    if root_key in existing or added or replaced or not target_existed:
        merged[root_key] = merged_servers

    changed = (not target_existed and (bool(added) or bool(replaced))) or merged != existing
    # If target exists and only unchanged keys matched, nothing to do.
    if target_existed and not added and not replaced:
        changed = False

    redacted_added = {k: redact_secrets(v) for k, v in added.items()}

    result: dict[str, Any] = {
        "command": "mcp-json",
        "ok": False,
        "dryRun": not apply_mode,
        "applied": False,
        "target": str(target),
        "rootKey": root_key,
        "changed": changed,
        "targetExisted": target_existed,
        "added": sorted(added.keys()),
        "replaced": sorted(r["name"] for r in replaced),
        "unchanged": sorted(unchanged),
        "conflicts": conflicts,
        "diff": {"added": redacted_added, "replaced": replaced},
        "backup": None,
        "errors": [],
        "notes": notes,
    }

    if conflicts:
        result["errors"] = [
            f"同名 MCP server 配置不同（未加 --force，已拒绝全部修改）：{', '.join(conflicts)}"
        ]
        return result

    if not apply_mode:
        result["ok"] = True
        return result

    if not changed:
        result["ok"] = True
        result["notes"].append("目标配置已包含全部相同内容，无需写入。")
        return result

    if target_existed:
        session_dir = create_backup_session_dir(validated_backup_root)
        bpath = backup_existing_file(target, session_dir, "mcp-json")
        result["backup"] = str(bpath)

    payload = (json.dumps(merged, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    atomic_write_bytes(target, payload)
    # Verify written JSON parses cleanly.
    json_loads_strict(target.read_text(encoding="utf-8"), "写入后校验")
    result["ok"] = True
    result["applied"] = True
    return result


def print_mcp_json_human(result: dict[str, Any]) -> None:
    mode_label = "APPLY（已写入）" if result["applied"] else "DRY-RUN（预览，未写入目标文件）"
    print(f"MakerKit mcp-json 合并 · {mode_label}")
    print(f"目标文件：{result['target']}（根键：{result['rootKey']}）")
    print(f"新增键：{', '.join(result['added']) or '无'}")
    print(f"覆盖键（--force）：{', '.join(result['replaced']) or '无'}")
    print(f"保持不变键：{', '.join(result['unchanged']) or '无'}")
    if result["diff"]["added"] or result["diff"]["replaced"]:
        print("脱敏差异预览（TOKEN/KEY/SECRET/PASSWORD/AUTHORIZATION 等值已脱敏，${VAR} 占位符保留）：")
        print(json.dumps(result["diff"], ensure_ascii=False, indent=2))
    if result["backup"]:
        print(f"已备份原文件到：{result['backup']}")
    for e in result["errors"]:
        print(f"[错误] {e}", file=sys.stderr)
    for n in result["notes"]:
        print(f"说明：{n}")


# ---------------------------------------------------------------------------
# dsh-mcp command
# ---------------------------------------------------------------------------


def parse_dsh_fragment_data(data: Any, label: str) -> list[dict[str, Any]]:
    """Accept list of {insert: [...]} OR list of {id,name,config} (or single dict)."""
    if isinstance(data, dict):
        items = [data]
    elif isinstance(data, list):
        items = data
    else:
        raise MakerKitError(f"{label}：YAML 顶层必须是补丁数组或对象")

    entries: list[dict[str, Any]] = []
    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            raise MakerKitError(f"{label}[{idx}] 不是映射对象")
        if "insert" in item:
            ins = item["insert"]
            if not isinstance(ins, list) or not ins:
                raise MakerKitError(f"{label}[{idx}].insert 必须是非空数组")
            candidates = ins
        else:
            candidates = [item]
        for j, entry in enumerate(candidates):
            if not isinstance(entry, dict):
                raise MakerKitError(f"{label}[{idx}] 补丁条目[{j}] 不是映射对象")
            eid = entry.get("id")
            ename = entry.get("name")
            cfg = entry.get("config")
            if not isinstance(eid, str) or not eid.strip():
                raise MakerKitError(f"{label}[{idx}][{j}] 缺少有效的字符串 id")
            if not isinstance(ename, str) or not ename.strip():
                raise MakerKitError(f"{label}[{idx}][{j}] (id={eid}) 缺少有效的字符串 name")
            if not isinstance(cfg, dict):
                raise MakerKitError(f"{label}[{idx}][{j}] (id={eid}) 的 config 必须是映射对象")
            entries.append(copy.deepcopy(entry))
    if not entries:
        raise MakerKitError(f"{label}：未解析到任何补丁条目")
    return entries


def dedupe_fragment_entries(entries: list[dict[str, Any]], label: str) -> list[dict[str, Any]]:
    seen: dict[str, dict[str, Any]] = {}
    order: list[str] = []
    for e in entries:
        eid = e["id"]
        if eid in seen:
            if seen[eid] != e:
                raise MakerKitError(
                    f"{label} 内部出现相同 id '{eid}' 但配置不同（DSH 对同 id 是整体覆盖 config 而非深合并），拒绝生成歧义补丁"
                )
        else:
            seen[eid] = e
            order.append(eid)
    return [seen[k] for k in order]


def iter_existing_patch_ids(patch_list: list[Any]) -> dict[str, list[dict[str, Any]]]:
    found: dict[str, list[dict[str, Any]]] = {}
    for item in patch_list:
        if isinstance(item, dict) and isinstance(item.get("insert"), list):
            for e in item["insert"]:
                if isinstance(e, dict) and isinstance(e.get("id"), str):
                    found.setdefault(e["id"], []).append(e)
    return found


def replace_ids_in_patch(
    patch_list: list[Any], replacements: dict[str, dict[str, Any]]
) -> tuple[list[Any], set[str]]:
    """Replace matching ids in place (first occurrence) and remove later duplicates.

    Returns (merged_patch, replaced_ids_found).
    """
    result: list[Any] = copy.deepcopy(patch_list)
    remaining = dict(replacements)
    replaced_found: set[str] = set()
    for item in result:
        if isinstance(item, dict) and isinstance(item.get("insert"), list):
            new_ins: list[Any] = []
            for e in item["insert"]:
                eid = e.get("id") if isinstance(e, dict) else None
                if isinstance(eid, str) and eid in remaining:
                    new_ins.append(copy.deepcopy(remaining.pop(eid)))
                    replaced_found.add(eid)
                elif isinstance(eid, str) and eid in replaced_found:
                    # Drop duplicate occurrences of an id we already replaced.
                    continue
                else:
                    new_ins.append(e)
            item["insert"] = new_ins
    return result, replaced_found


def cmd_dsh_mcp(args: argparse.Namespace) -> dict[str, Any]:
    apply_mode = bool(args.apply) and not bool(args.dry_run)
    if not args.target and not args.output_fragment:
        raise MakerKitError("dsh-mcp 需要 --target（cordis.patch.yml）或 --output-fragment <file>")

    raw_text = read_text_limited(Path(args.input).expanduser(), MAX_CONFIG_BYTES, "--input YAML")
    data = yaml_safe_load_strict(raw_text, "--input")
    entries = dedupe_fragment_entries(parse_dsh_fragment_data(data, "--input"), "--input")
    notes: list[str] = [
        "DSH 对相同 id 的插件补丁是整体替换 config（不做深合并），因此默认拒绝同 id 不同配置。"
    ]

    target: Path | None = Path(args.target).expanduser().resolve() if args.target else None
    backup_root_opt = (
        Path(args.backup_root).expanduser() if args.backup_root else home_dir() / ".makerkit-backups"
    )
    validated_backup_root = validate_backup_root(backup_root_opt, [])

    existing_patch: list[Any] = []
    existing_ids: dict[str, list[dict[str, Any]]] = {}
    target_load_error: str | None = None

    if target is not None and target.exists():
        if target.is_symlink():
            raise MakerKitError(f"拒绝修改符号链接配置文件：{target}")
        if not target.is_file():
            raise MakerKitError(f"--target 不是普通文件：{target}")
        raw_target = read_text_limited(target, MAX_CONFIG_BYTES, "--target")
        custom_tag = False
        try:
            node = yaml.compose(raw_target, Loader=yaml.SafeLoader)
            _check_yaml_node_keys(node)
            loaded_target = yaml.safe_load(raw_target)
        except MakerKitError as exc:
            target_load_error = str(exc)
        except yaml.YAMLError as exc:
            custom_tag = is_custom_tag_error(exc)
            target_load_error = _yaml_error_summary(exc)
        if target_load_error is not None:
            tag_note = (
                "目标文件包含 Cordis '!!js' 或其他自定义 YAML 标签"
                if custom_tag
                else "目标 YAML 无法安全解析"
            )
            target_load_error = (
                f"{tag_note}：{target_load_error}。安装器只使用 yaml.safe_load（绝不执行 !!python 对象构造），"
                "因此拒绝原地改写含自定义标签的 cordis.patch.yml。"
            )
        else:
            if loaded_target is None:
                existing_patch = []
            elif isinstance(loaded_target, list):
                existing_patch = loaded_target
            else:
                raise MakerKitError("现有 cordis.patch.yml 顶层必须是 YAML 数组")
            existing_ids = iter_existing_patch_ids(existing_patch)

    incoming_map = {e["id"]: e for e in entries}
    conflicts: list[str] = []
    replace_candidates: dict[str, dict[str, Any]] = {}
    unchanged: list[str] = []
    added: list[str] = []

    if target is not None and target_load_error is None:
        for eid, entry in incoming_map.items():
            if eid not in existing_ids:
                added.append(eid)
                continue
            ex_list = existing_ids[eid]
            if len(ex_list) == 1 and ex_list[0] == entry:
                unchanged.append(eid)
                continue
            if args.replace_id:
                replace_candidates[eid] = entry
            else:
                conflicts.append(eid)

    result: dict[str, Any] = {
        "command": "dsh-mcp",
        "ok": False,
        "dryRun": not apply_mode,
        "applied": False,
        "target": str(target) if target else None,
        "outputFragment": (
            str(Path(args.output_fragment).expanduser().resolve()) if args.output_fragment else None
        ),
        "added": sorted(added),
        "replaced": sorted(replace_candidates.keys()),
        "unchanged": sorted(unchanged),
        "conflicts": conflicts,
        "backup": None,
        "outputFragmentBackup": None,
        "targetModified": False,
        "errors": [],
        "notes": notes,
    }

    if target_load_error is not None and target is not None:
        if args.output_fragment:
            notes.append(
                f"--target 未做原地合并（{target_load_error}）本次仅写出独立的 --output-fragment 文件；"
                "由于无法解析原文件，请人工核对片段 id 是否与现有补丁冲突。"
            )
        else:
            result["errors"] = [
                target_load_error
                + " 替代方案：加 --output-fragment <file.yml> 仅导出新增补丁片段（配合 --apply 写出），"
                "审阅后启动 DSH 时通过 --patch 传入额外补丁文件（如 dsh --profile <name> --patch <file.yml>，"
                "具体以本机 dsh --help 为准），或手动合并。"
            ]
            return result

    if conflicts:
        result["errors"] = [
            f"发现同 id 但配置不同的条目：{', '.join(conflicts)}。DSH 会用后加载的同 id 条目整体覆盖 config"
            "（不是深合并），因此默认拒绝。确认要整体替换请加 --replace-id；"
            "或用 --output-fragment <file.yml> 导出片段人工审阅。"
        ]
        return result

    fragment_payload = [{"insert": [copy.deepcopy(e) for e in entries]}]
    fragment_yaml = yaml_safe_dump(fragment_payload)
    # Verify safe_load roundtrip (also guarantees no unconstructable custom tags).
    yaml_safe_load_strict(fragment_yaml, "序列化校验")

    # Redacted preview for human logs only (never print literal env/header secrets).
    redacted_entries = [
        {**e, "config": redact_secrets(e["config"])} for e in entries
    ]
    fragment_preview_redacted = yaml_safe_dump([{"insert": redacted_entries}])

    if not apply_mode:
        result["ok"] = True
        result["fragmentPreview"] = fragment_preview_redacted
        notes.append("当前为 dry-run，未写入任何文件（预览中的敏感值已脱敏）；加 --apply 执行写入。")
        return result

    if args.output_fragment:
        out_path = Path(args.output_fragment).expanduser().resolve()
        if out_path.is_symlink():
            raise MakerKitError(f"拒绝写入符号链接文件：{out_path}")
        need_write = True
        if out_path.exists():
            old_txt = read_text_limited(out_path, MAX_CONFIG_BYTES, "--output-fragment")
            if old_txt == fragment_yaml:
                need_write = False
            else:
                session_dir = create_backup_session_dir(validated_backup_root)
                result["outputFragmentBackup"] = str(
                    backup_existing_file(out_path, session_dir, "dsh-mcp-fragment")
                )
        if need_write:
            atomic_write_bytes(out_path, fragment_yaml.encode("utf-8"))
        notes.append(
            f"已写出独立补丁片段 {out_path}（未修改现有 cordis.patch.yml）。"
            "可人工合并进 profile 的 cordis.patch.yml，或启动 DSH 时加 --patch 指向该片段（如 "
            "dsh --profile <name> --patch <file.yml>，参数细节请以本机 dsh --help 为准）。"
        )

    if target is not None and args.output_fragment is None:
        merged_patch, replaced_found = replace_ids_in_patch(existing_patch, replace_candidates)
        append_entries: list[dict[str, Any]] = []
        for e in entries:
            eid = e["id"]
            if eid in added:
                append_entries.append(e)
            elif eid in replace_candidates and eid not in replaced_found:
                append_entries.append(e)
        if append_entries:
            merged_patch.append({"insert": append_entries})

        if not target.exists() or merged_patch != existing_patch:
            if target.exists():
                session_dir = create_backup_session_dir(validated_backup_root)
                result["backup"] = str(backup_existing_file(target, session_dir, "dsh-mcp"))
            out_yaml = yaml_safe_dump(merged_patch)
            yaml_safe_load_strict(out_yaml, "写入前校验")  # verify safe_load roundtrip
            atomic_write_bytes(target, out_yaml.encode("utf-8"))
            result["targetModified"] = True
        else:
            result["notes"].append("现有补丁已包含相同 id 与配置，无需修改。")

    result["ok"] = True
    result["applied"] = True
    return result


def print_dsh_mcp_human(result: dict[str, Any]) -> None:
    mode_label = "APPLY（已执行）" if result["applied"] else "DRY-RUN（预览，未写入文件）"
    print(f"MakerKit dsh-mcp 合并 · {mode_label}")
    if result["target"]:
        print(f"目标 patch：{result['target']}（本次是否改写：{result['targetModified']}）")
    if result["outputFragment"]:
        print(f"输出片段文件：{result['outputFragment']}")
    print(f"新增 id：{', '.join(result['added']) or '无'}")
    print(f"整体替换 id（--replace-id）：{', '.join(result['replaced']) or '无'}")
    print(f"完全相同已跳过 id：{', '.join(result['unchanged']) or '无'}")
    if result["backup"]:
        print(f"已备份原 YAML 到：{result['backup']}")
    if result.get("outputFragmentBackup"):
        print(f"已备份原片段到：{result['outputFragmentBackup']}")
    if not result["applied"] and result.get("fragmentPreview"):
        print("\n预览将生成的 YAML 补丁片段（敏感值已脱敏，safe_dump 序列化，绝不含 !!python / !!js 标签）：")
        print(result["fragmentPreview"])
    for e in result["errors"]:
        print(f"[错误] {e}", file=sys.stderr)
    for n in result["notes"]:
        print(f"说明：{n}")


# ---------------------------------------------------------------------------
# CLI parser and entry point
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="makerkit_install.py",
        description="跨客户端 Skill + MCP 安全安装器（默认 dry-run，绝不执行技能脚本或 git hooks）。",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # skills
    p_sk = sub.add_parser(
        "skills",
        help="安装一个或多个 skill 到 DSH / Qoder / WorkBuddy",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "示例：\n"
            "  python makerkit_install.py skills --source ./my-skill --client all\n"
            "  python makerkit_install.py skills --git-spec owner/repo@<40hexsha>:skills/foo "
            "--git-spec owner/repo@<40hexsha>:skills/bar --client qoder --apply\n"
            "  python makerkit_install.py skills --git owner/repo --ref <40hexsha> "
            "--path skills/foo --path skills/bar --client dsh --apply\n"
            "说明：--git-spec 格式为 owner/repo@40位SHA:仓库内相对路径（路径可省略表示仓库根目录，"
            "也支持本地 git 目录或 https:// 仓库 URL）；--skills NAME 可从父目录来源中筛选指定技能。"
        ),
    )
    p_sk.add_argument("--source", action="append", help="本地单个 skill 目录或包含多个 skill 子目录的父目录（可重复）")
    p_sk.add_argument("--git", action="append", help="Git 仓库 owner/repo（或本地路径/URL），配合 --ref 与 --path 使用，可重复")
    p_sk.add_argument("--ref", action="append", help="完整 40 位十六进制 commit SHA（拒绝分支/标签名）")
    p_sk.add_argument("--path", action="append", help="仓库内 skill 目录或包含 skill 的父目录相对路径（可重复）")
    p_sk.add_argument("--git-spec", action="append", help="可重复：owner/repo@<40hexsha>:sub/path（支持多个映射）")
    p_sk.add_argument("--skills", action="append", help="按 frontmatter name 筛选要安装的 skill（可重复）")
    p_sk.add_argument("--client", required=True, choices=["dsh", "qoder", "workbuddy", "all"])
    p_sk.add_argument("--scope", choices=["project", "user"], default="project", help="默认 project（更安全）")
    p_sk.add_argument("--project-dir", default=str(Path.cwd()), help="项目根目录，默认当前工作目录")
    p_sk.add_argument("--channel", choices=["cn", "intl"], default="cn", help="Qoder 用户级渠道（cn/intl），默认 cn")
    p_sk.add_argument("--mode", choices=["desktop", "cli"], default="desktop", help="WorkBuddy 形态（desktop/cli），默认 desktop")
    p_sk.add_argument(
        "--dest-root",
        "--dest-map",
        dest="dest_root",
        action="append",
        help="覆盖 skills 根目录：PATH（仅单客户端）或 client=PATH（显式映射，--client all 时须用此形式）",
    )
    p_sk.add_argument("--backup-root", help="自定义备份根目录（必须在所有 skills 根目录之外）")
    mode_grp = p_sk.add_mutually_exclusive_group()
    mode_grp.add_argument("--apply", action="store_true", help="实际写入（默认不写，仅 dry-run）")
    mode_grp.add_argument("--dry-run", action="store_true", help="显式 dry-run 预览（默认行为）")
    p_sk.add_argument("--force", action="store_true", help="替换已存在的同名目标目录（旧目录先备份到 skills 根之外）")
    p_sk.add_argument("--keep-allowed-tools", action="store_true", help="保留 allowed-tools 等预授权字段（默认移除）")
    p_sk.add_argument("--strict-security", action="store_true", help="发现高危模式即拒绝（含 dry-run），除非加 --accept-risk")
    p_sk.add_argument("--accept-risk", action="store_true", help="审阅后显式接受高危脚本风险（--apply 遇到高危告警时必需）")
    p_sk.add_argument("--json", action="store_true", help="输出机器可读 JSON（不打印文件内容或脚本秘密）")

    # mcp-json
    p_mcp = sub.add_parser("mcp-json", help="安全合并 mcpServers JSON 片段（默认 dry-run，输出脱敏差异）")
    p_mcp.add_argument("--input", required=True, help="片段 JSON 文件：{'mcpServers': {...}} 或裸 server map")
    p_mcp.add_argument("--target", help="目标 JSON 文件路径（省略时按 --client 推断）")
    p_mcp.add_argument("--client", choices=["qoder", "workbuddy"], help="未指定 --target 时用于推断默认路径")
    p_mcp.add_argument("--scope", choices=["project", "user"], default="project")
    p_mcp.add_argument("--project-dir", default=str(Path.cwd()))
    p_mcp.add_argument("--channel", choices=["cn", "intl"], default="cn")
    p_mcp.add_argument("--mode", choices=["desktop", "cli"], default="desktop")
    p_mcp.add_argument("--root-key", default="mcpServers", help="根键名，默认 mcpServers")
    p_mcp.add_argument("--backup-root", help="自定义备份根目录（默认 ~/.makerkit-backups）")
    mcp_grp = p_mcp.add_mutually_exclusive_group()
    mcp_grp.add_argument("--apply", action="store_true", help="实际写入（默认 dry-run）")
    mcp_grp.add_argument("--dry-run", action="store_true", help="显式 dry-run")
    p_mcp.add_argument("--force", action="store_true", help="覆盖同名但配置不同的 MCP server 键（自动备份原文件）")
    p_mcp.add_argument("--json", action="store_true", help="输出脱敏后的机器可读 JSON")

    # dsh-mcp
    p_dsh = sub.add_parser("dsh-mcp", help="合并 DSH Cordis patch YAML（yaml.safe_load，默认 dry-run）")
    p_dsh.add_argument("--input", required=True, help="DSH 补丁片段 YAML：[{insert: [...]}] 或 [{id,name,config}]")
    p_dsh.add_argument("--target", help="profile 的 cordis.patch.yml 路径（原地合并时必填）")
    p_dsh.add_argument("--output-fragment", help="只写出独立的新增补丁片段文件，不修改现有 cordis.patch.yml")
    p_dsh.add_argument("--replace-id", action="store_true", help="显式允许整体替换同 id 但配置不同的条目")
    p_dsh.add_argument("--backup-root", help="自定义备份根目录（默认 ~/.makerkit-backups）")
    dsh_grp = p_dsh.add_mutually_exclusive_group()
    dsh_grp.add_argument("--apply", action="store_true", help="实际写入（默认 dry-run）")
    dsh_grp.add_argument("--dry-run", action="store_true", help="显式 dry-run")
    p_dsh.add_argument("--json", action="store_true", help="输出机器可读 JSON（不打印 config 内容）")

    return parser


def _ensure_utf8_streams() -> None:
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        reconf = getattr(stream, "reconfigure", None)
        if callable(reconf):
            try:
                reconf(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def main(argv: list[str] | None = None) -> int:
    _ensure_utf8_streams()
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "skills":
            result = cmd_skills(args)
        elif args.command == "mcp-json":
            result = cmd_mcp_json(args)
        elif args.command == "dsh-mcp":
            result = cmd_dsh_mcp(args)
        else:
            raise MakerKitError(f"未知子命令：{args.command}")
    except MakerKitError as exc:
        result = {"ok": False, "applied": False, "errors": [str(exc)]}
        if getattr(args, "json", False):
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"[错误] {exc}", file=sys.stderr)
        return EXIT_REFUSED
    except OSError as exc:
        result = {"ok": False, "applied": False, "errors": [f"文件系统错误：{exc.strerror or str(exc)}"]}
        if getattr(args, "json", False):
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"[错误] 文件系统错误：{exc.strerror or str(exc)}", file=sys.stderr)
        return EXIT_REFUSED

    exit_code = EXIT_OK if result.get("ok") else EXIT_REFUSED
    if getattr(args, "json", False):
        if args.command == "dsh-mcp":
            # Keep JSON summary compact; omit config-bearing preview text.
            result = {k: v for k, v in result.items() if k != "fragmentPreview"}
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if args.command == "skills":
            print_skills_human(result)
        elif args.command == "mcp-json":
            print_mcp_json_human(result)
        else:
            print_dsh_mcp_human(result)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
