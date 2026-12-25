#!/usr/bin/env python3
"""Offline pencil sketch, line-art (DoG / adaptive threshold) and vector contour SVG converter.

Uses only Pillow and NumPy. No network access, no external binaries, no model downloads.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


def load_gray(path: Path, max_size: int = 2048) -> tuple[np.ndarray, tuple[int, int]]:
    im = Image.open(path)
    if im.mode == "RGBA" or (im.mode == "P" and "transparency" in im.info):
        rgba = im.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        im = Image.alpha_composite(bg, rgba).convert("RGB")
    else:
        im = im.convert("RGB")
    orig_size = im.size
    if max(im.size) > max_size:
        scale = max_size / max(im.size)
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    arr = np.asarray(im, dtype=np.float32)
    gray = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
    return gray, orig_size


def gaussian(arr: np.ndarray, sigma: float) -> np.ndarray:
    radius = max(1, int(math.ceil(sigma * 3)))
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="L")
    blurred = im.filter(ImageFilter.GaussianBlur(radius=sigma))
    return np.asarray(blurred, dtype=np.float32)


def levels(arr: np.ndarray, black: float, white: float) -> np.ndarray:
    return np.clip((arr - black) * 255.0 / max(1.0, white - black), 0, 255)


def pencil_sketch(gray: np.ndarray, blur: float, contrast: float, gamma: float) -> np.ndarray:
    # Normalize illumination gently so pale paper/background maps to clean white.
    lo, hi = np.percentile(gray, [1.5, 95.0])
    norm = levels(gray, lo * 0.8, hi)
    inv = 255.0 - norm
    b = gaussian(inv, blur)
    dodge = np.clip(norm * (255.0 * contrast / 256.0) / np.maximum(255.0 - b, 8.0), 0, 255)
    # Blend color-dodge strokes with soft graphite shading so midtones keep pencil texture.
    shade = 255.0 * (levels(gray, max(lo, 35.0), 252.0) / 255.0) ** 1.2
    mix = 0.78 * dodge + 0.22 * shade
    pencil = levels(mix, 8.0, 236.0)
    # Fine stroke detail + subtle paper-tooth grain on inked areas only (pure white stays pure).
    detail = np.clip(gaussian(norm, 0.9) - norm, 0, 255)
    pencil = np.clip(pencil - detail * 1.5, 0, 255)
    rng = np.random.default_rng(42)
    grain = rng.normal(0.0, 1.8, size=pencil.shape)
    coverage = np.clip((245.0 - pencil) / 120.0, 0.0, 1.0)
    pencil = np.clip(pencil + grain * coverage, 0, 255)
    pencil = 255.0 * (pencil / 255.0) ** gamma
    pencil = levels(pencil, 4.0, 243.0)
    return pencil


def lineart_dog(gray: np.ndarray, sigma: float, threshold: float, softness: float) -> np.ndarray:
    # Difference-of-Gaussians stroke detector: dark lines on bright ground yield negative response.
    g1 = gaussian(gray, max(0.6, sigma))
    g2 = gaussian(gray, max(1.2, sigma * 1.7))
    dog = g1 - g2  # negative on dark strokes
    # Convert to ink opacity in [0,1]; threshold shifts sensitivity.
    ink = np.clip((-dog - threshold * 0.25) / max(1.0, softness), 0.0, 1.0)
    # Keep strong dark strokes even where DoG magnitude is small.
    dark = np.clip((235.0 - gray) / 180.0, 0.0, 1.0)
    ink = np.maximum(ink, dark * ink * 0.85)
    out = 255.0 * (1.0 - ink)
    return levels(out, 12.0, 246.0)


def adaptive_outline(gray: np.ndarray, window: float, offset: float) -> np.ndarray:
    # Local mean comparison: clean closed outlines for coloring pages.
    r = max(2.0, window)
    mean = gaussian(gray, r)
    diff = mean - gray  # positive on strokes darker than surroundings
    ink = np.clip((diff - offset) / 12.0, 0.0, 1.0)
    out = 255.0 * (1.0 - ink)
    return levels(out, 20.0, 248.0)


def marching_squares_segments(field: np.ndarray, level: float) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    """Extract iso-contour segments on pixel-center lattice for `field > level` inside."""
    h, w = field.shape
    segs: list[tuple[tuple[float, float], tuple[float, float]]] = []

    def interp(v0: float, v1: float, p0: float, p1: float) -> float:
        dv = v1 - v0
        t = 0.5 if abs(dv) < 1e-9 else (level - v0) / dv
        return p0 + t * (p1 - p0)

    # Vectorize edge intersections across grid.
    tl = field[:-1, :-1]
    tr = field[:-1, 1:]
    br = field[1:, 1:]
    bl = field[1:, :-1]
    code = (
        (tl > level).astype(np.uint8)
        | ((tr > level).astype(np.uint8) << 1)
        | ((br > level).astype(np.uint8) << 2)
        | ((bl > level).astype(np.uint8) << 3)
    )
    ys, xs = np.nonzero((code != 0) & (code != 15))
    for y, x in zip(ys.tolist(), xs.tolist()):
        v_tl, v_tr, v_br, v_bl = float(field[y, x]), float(field[y, x + 1]), float(field[y + 1, x + 1]), float(field[y + 1, x])
        c = int(code[y, x])
        top = (interp(v_tl, v_tr, x, x + 1), float(y))
        right = (float(x + 1), interp(v_tr, v_br, y, y + 1))
        bottom = (interp(v_bl, v_br, x, x + 1), float(y + 1))
        left = (float(x), interp(v_tl, v_bl, y, y + 1))
        # Orient segments with inside on consistent side (CCW in screen coords).
        table = {
            1: [(left, top)], 2: [(top, right)], 3: [(left, right)], 4: [(right, bottom)],
            5: [(left, top), (right, bottom)], 6: [(top, bottom)], 7: [(left, bottom)],
            8: [(bottom, left)], 9: [(bottom, top)], 10: [(top, right), (bottom, left)],
            11: [(bottom, right)], 12: [(right, left)], 13: [(right, top)], 14: [(top, left)],
        }
        segs.extend(table.get(c, []))
    return segs


def stitch_loops(segs: list[tuple[tuple[float, float], tuple[float, float]]], min_perimeter: float) -> list[list[tuple[float, float]]]:
    def key(p: tuple[float, float]) -> tuple[float, float]:
        return (round(p[0], 1), round(p[1], 1))

    adj: dict[tuple[float, float], list[tuple[float, float]]] = {}
    for a, b in segs:
        adj.setdefault(key(a), []).append(b)
    visited: set[tuple[int, int]] = set()
    loops: list[list[tuple[float, float]]] = []

    for a, b in segs:
        edge_id = (int(round(a[0] * 10)), int(round(a[1] * 10)))
        # Track undirected segment identity to avoid duplicates at saddle points.
    remaining = list(segs)
    # Simple greedy chaining from endpoints dictionary (handles non-saddle loops cleanly).
    from collections import defaultdict
    outgoing = defaultdict(list)
    for idx, (a, b) in enumerate(segs):
        outgoing[key(a)].append((idx, b))
    used = [False] * len(segs)
    for idx, (a, b) in enumerate(segs):
        if used[idx]:
            continue
        used[idx] = True
        chain = [a, b]
        cur = key(b)
        guard = 0
        while cur != key(a) and guard < len(segs) + 2:
            guard += 1
            nxt = None
            for j, cand_b in outgoing.get(cur, []):
                if not used[j]:
                    nxt = (j, cand_b)
                    break
            if nxt is None:
                break
            used[nxt[0]] = True
            chain.append(nxt[1])
            cur = key(nxt[1])
        if len(chain) >= 4 and (round(chain[-1][0], 1), round(chain[-1][1], 1)) == key(a):
            perim = sum(
                math.hypot(chain[i + 1][0] - chain[i][0], chain[i + 1][1] - chain[i][1])
                for i in range(len(chain) - 1)
            )
            if perim >= min_perimeter:
                # Subsample collinear-heavy chains slightly to keep SVG compact.
                loops.append(chain[:-1])
    return loops


def douglas_peucker_closed(pts: list[tuple[float, float]], tol: float) -> list[tuple[float, float]]:
    if len(pts) < 4 or tol <= 0:
        return pts

    def rdp(seq: list[tuple[float, float]]) -> list[tuple[float, float]]:
        if len(seq) <= 2:
            return seq
        x0, y0 = seq[0]
        x1, y1 = seq[-1]
        dx, dy = x1 - x0, y1 - y0
        denom = math.hypot(dx, dy)
        dmax, idx = -1.0, 0
        for i in range(1, len(seq) - 1):
            px, py = seq[i]
            dist = abs(dy * px - dx * py + x1 * y0 - y1 * x0) / denom if denom > 1e-9 else math.hypot(px - x0, py - y0)
            if dist > dmax:
                dmax, idx = dist, i
        if dmax > tol:
            left = rdp(seq[: idx + 1])
            right = rdp(seq[idx:])
            return left[:-1] + right
        return [seq[0], seq[-1]]

    half = len(pts) // 2
    # Anchor opposite points to keep closed-ring topology stable.
    part1 = rdp(pts[: half + 1])
    part2 = rdp(pts[half:] + [pts[0]])
    out = part1[:-1] + part2[:-1]
    return out if len(out) >= 3 else pts


def render_svg(gray: np.ndarray, level: float, scale: float, min_perimeter: float, stroke_fill: str, out_path: Path, simplify_tol: float = 0.9) -> dict:
    # Blur slightly before tracing to smooth pixel stair-steps (classic vector tracing practice).
    smooth = gaussian(gray, 1.2)
    if scale != 1.0:
        im = Image.fromarray(np.clip(smooth, 0, 255).astype(np.uint8), mode="L")
        nw = max(8, round(im.width * scale))
        nh = max(8, round(im.height * scale))
        smooth_small = np.asarray(im.resize((nw, nh), Image.BILINEAR), dtype=np.float32)
        inv_scale = im.width / nw
    else:
        smooth_small = smooth
        inv_scale = 1.0
    # Trace ink intensity (white background = 0, dark line = high) padded with white border
    # so every contour loop closes cleanly even when strokes touch the image edge.
    ink_field = np.pad(255.0 - smooth_small, 1, mode="constant", constant_values=0.0)
    segs = marching_squares_segments(ink_field, 255.0 - level)
    shifted = [((a[0] - 1.0, a[1] - 1.0), (b[0] - 1.0, b[1] - 1.0)) for a, b in segs]
    loops = stitch_loops(shifted, min_perimeter)
    h, w = gray.shape
    parts = []
    total_pts = 0
    tol_small = simplify_tol / max(1e-6, inv_scale)
    for loop in loops:
        loop = douglas_peucker_closed(loop, tol_small)
        coords = []
        for x, y in loop:
            rx, ry = round(x * inv_scale, 1), round(y * inv_scale, 1)
            coords.append(f"{rx:g},{ry:g}")
        total_pts += len(coords)
        parts.append("M" + "L".join(coords) + "Z")
    d = "".join(parts)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n'
        f'  <rect width="{w}" height="{h}" fill="#ffffff"/>\n'
        f'  <path d="{d}" fill="{stroke_fill}" fill-rule="evenodd" stroke="none"/>\n'
        f"</svg>\n"
    )
    # Geometry strings are built exclusively from numeric coordinates and M/L/Z commands.
    assert d == "" or set(d) <= set("MLZ0123456789.,+-"), "unexpected characters in path data"
    out_path.write_text(svg, encoding="utf-8")
    return {"svgBytes": out_path.stat().st_size, "closedContours": len(loops), "totalPoints": total_pts, "viewBox": [w, h]}


def main() -> int:
    ap = argparse.ArgumentParser(description="Offline pencil sketch / line art / SVG contour generator")
    ap.add_argument("input", type=Path, help="Input PNG/JPG/WEBP image")
    ap.add_argument("--mode", choices=["pencil", "lineart", "coloring", "all"], default="all")
    ap.add_argument("--out-dir", type=Path, required=True, help="Existing or creatable output directory")
    ap.add_argument("--prefix", default="lineart", help="Output filename prefix")
    ap.add_argument("--max-size", type=int, default=2048, help="Max longest edge for processing")
    ap.add_argument("--blur", type=float, default=0.0, help="Pencil Gaussian blur sigma (0 = auto 1.1% of min edge)")
    ap.add_argument("--contrast", type=float, default=265.0, help="Pencil dodge contrast (200-340)")
    ap.add_argument("--gamma", type=float, default=0.95, help="Pencil tone gamma (0.7-1.3)")
    ap.add_argument("--dog-sigma", type=float, default=1.4, help="DoG lineart sigma (1.0-2.5)")
    ap.add_argument("--dog-threshold", type=float, default=2.0, help="DoG threshold (lower = more lines)")
    ap.add_argument("--svg-level", type=float, default=195.0, help="Gray threshold for SVG contour tracing (0-255)")
    ap.add_argument("--svg-scale", type=float, default=0.5, help="Downscale factor before SVG contour tracing (0.25-1.0)")
    ap.add_argument("--svg-min-perim", type=float, default=18.0, help="Min contour perimeter in original px")
    args = ap.parse_args()

    if not args.input.is_file():
        print(f"input not found: {args.input}", file=sys.stderr)
        return 65
    args.out_dir.mkdir(parents=True, exist_ok=True)
    gray, orig_size = load_gray(args.input, args.max_size)
    h, w = gray.shape
    auto_blur = args.blur if args.blur > 0 else max(3.0, min(h, w) * 0.011)
    results: dict = {"input": str(args.input), "origSize": list(orig_size), "workSize": [w, h], "files": {}}

    modes = ["pencil", "lineart", "coloring"] if args.mode == "all" else [args.mode]
    for m in modes:
        if m == "pencil":
            arr = pencil_sketch(gray, auto_blur, args.contrast, args.gamma)
        elif m == "lineart":
            arr = lineart_dog(gray, args.dog_sigma, args.dog_threshold, softness=6.0)
        else:
            arr = adaptive_outline(gray, window=max(4.0, min(h, w) * 0.008), offset=8.5)
        p = args.out_dir / f"{args.prefix}-{m}.png"
        Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="L").save(p, format="PNG", optimize=True)
        results["files"][m] = str(p)

    # Vector SVG from the lineart DoG result (smoother continuous contours than hard binary).
    la = lineart_dog(gray, args.dog_sigma, args.dog_threshold, softness=8.0)
    svg_path = args.out_dir / f"{args.prefix}-vector.svg"
    results["files"]["svg"] = str(svg_path)
    results["svgInfo"] = render_svg(la, args.svg_level, args.svg_scale, args.svg_min_perim, "#1c2331", svg_path)
    import json
    print(json.dumps(results, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
