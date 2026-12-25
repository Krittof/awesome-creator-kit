---
name: pencil-lineart
description: 将照片、插画或设计稿完全离线转换为铅笔素描 PNG、干净线稿/涂色页底稿 PNG 与矢量线描 SVG（仅依赖 Pillow 与 NumPy，零网络、零 API Key、零模型下载）。当用户要求照片转线稿、铅笔素描、提取线条、涂色页轮廓或本地图片转矢量线稿时使用。
---

# pencil-lineart（离线铅笔线稿与矢量轮廓）

纯本地离线图像处理 Skill，只用 Pillow 与 NumPy 实现经典的色彩减淡（color dodge）铅笔素描、高斯差分（DoG）线稿、自适应局部阈值涂色底稿，以及 Marching Squares 等值线 + Douglas–Peucker 折线简化的矢量轮廓 SVG 输出。不会上传图片，不下载模型，也不需要 OpenCV 或外部命令。

## 何时使用

- 照片/插画转铅笔素描（保留柔和明暗 + 清晰勾线）
- 插画转黑白线稿、涂色页（coloring page）底稿
- 需要离线生成 SVG 矢量线稿轮廓（供网页展示、激光/雕刻外轮廓参考）
- 无 API Key 或无网络环境下的线稿提取

不适用：动漫/二次元插画深层语义线条提取（优先用 Anime2Sketch 等神经模型）；单线笔触笔绘机中心线（vector contour SVG 输出的是墨块闭合外轮廓 `fill-rule="evenodd"`，不是笔绘机中心线；笔绘机请用 `penpath`）。

## 环境准备

1. 优先复用当前项目已有且已装 `Pillow` 与 `numpy` 的虚拟环境（先运行 `<python> -c "import PIL, numpy"` 检查）。
2. 若缺失，征得用户同意后在项目内创建专用虚拟环境（不要污染全局 Python）：
   ```bash
   python -m venv .venv-lineart
   .venv-lineart/Scripts/pip install "pillow>=12,<14" "numpy>=2,<3"   # Windows
   # .venv-lineart/bin/pip install "pillow>=12,<14" "numpy>=2,<3"      # macOS / Linux
   ```
3. 调用脚本始终使用 `python -B -I`（禁止生成 `__pycache__`、隔离当前目录模块干扰），并通过绝对路径或相对项目根目录的明确路径指向脚本。`<this-skill>` 为本 `SKILL.md` 所在目录。

## 标准用法

一次生成三种 PNG 线稿与一份矢量 SVG（默认参数已针对 1024px 级插画调优）：

```bash
<venv-python> -B -I "<this-skill>/scripts/lineart_convert.py" "input.png" --mode all --out-dir "out/lineart" --prefix sketch
```

输出文件（写入 `--out-dir`，文件名带 `--prefix` 与模式后缀，绝不覆盖输入原图）：

| 文件 | 内容 | 典型用途 |
|---|---|---|
| `<prefix>-pencil.png` | 铅笔素描（减淡笔触 + 石墨明暗 + 细纸纹颗粒） | 照片素描、手绘质感预览 |
| `<prefix>-lineart.png` | DoG 线稿（黑线白底，保留主要结构线） | 插画勾线、白描参考 |
| `<prefix>-coloring.png` | 自适应阈值涂色底稿（闭合轮廓、背景干净） | 儿童涂色页、线稿底图 |
| `<prefix>-vector.svg` | 由线稿提取的闭合矢量轮廓 SVG | 无损缩放、网页展示、切割外轮廓参考 |

## 参数调优速查

| 目标 | 建议参数 | 说明 |
|---|---|---|
| 背景发灰/纸底不够白 | 降低 `--svg-level`（如 180） | 矢量描线阈值，0–255，越高保留越浅的线条 |
| 浅色细线丢失 | 降低 `--dog-threshold`（如 1.4）或提高 `--svg-level`（如 205） | 越小/越高线越多，但噪点也会增加 |
| 线条太碎/斑点太多 | 提高 `--dog-threshold`（2.5–3.5）或增大 `--svg-min-perim`（如 35） | `--svg-min-perim` 过滤周长小于该像素值的碎闭合环 |
| 素描笔触粗细变化 | 调整 `--blur`（默认 0 = 短边 1.1%）与 `--contrast`（200–340） | `--blur` 是高斯减淡核 sigma（像素） |
| SVG 文件过大/折线过密 | 调低 `--svg-scale`（如 0.35）或增大 `--svg-min-perim` | 默认 0.5 缩放追踪网格，兼顾平滑与体积 |

## 交付前自检

1. 检查脚本退出码为 0（参数错误/文件不存在返回非零并在 stderr 说明）。
2. 用图像查看工具打开 `<prefix>-pencil.png` 与 `<prefix>-lineart.png` 目视复核：确认主体轮廓可辨、浅线保留、白色背景无大面积脏灰。
3. 矢量 SVG 可直接用浏览器打开预览；确认 `viewBox` 尺寸与原图处理尺寸一致、`<path>` 非空。
4. 如需平滑贝塞尔曲线矢量稿，可将 `<prefix>-lineart.png` 交给 `image2svg-mcp`（务必锁定 `vtracer==0.6.15`）做 `colormode="binary"` 样条追踪；如需笔绘机可画的开路径线条或一笔画（TSP 单线），改用 `penpath convert` 并在预览确认后再导出 G-code。
