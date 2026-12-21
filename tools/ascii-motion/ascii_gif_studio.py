#!/usr/bin/env python3
"""
ASCII GIF Studio — Convert GIFs/videos to ASCII art with color gradients.

A modernized fork of google/gif-for-cli with gradient support,
aspect ratio correction, and Pillow 10+ compatibility.
"""
import argparse
import math
import os
import subprocess
import sys
import tempfile
import shutil

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Gradient presets
# ---------------------------------------------------------------------------
GRADIENTS = {
    "cyberpunk": [(255, 0, 128), (0, 255, 255)],
    "sunset":    [(255, 60, 60), (255, 165, 0), (255, 220, 80)],
    "ocean":     [(0, 40, 80), (0, 180, 220), (120, 255, 200)],
    "vapor":     [(255, 100, 200), (120, 80, 255), (80, 200, 255)],
    "fire":      [(255, 50, 0), (255, 150, 0), (255, 255, 50)],
    "matrix":    [(0, 40, 0), (0, 255, 65), (180, 255, 180)],
    "coffee":    [(80, 50, 30), (160, 110, 60), (210, 180, 140)],
    "gruvbox":   [(204, 36, 29), (215, 153, 33), (152, 151, 26),
                  (69, 133, 136), (177, 98, 134)],
}


def lerp_color(colors, t):
    """Interpolate between multiple color stops at position t (0-1)."""
    t = max(0.0, min(1.0, t))
    n = len(colors) - 1
    idx = t * n
    i = int(idx)
    frac = idx - i
    if i >= n:
        return colors[-1]
    c1, c2 = colors[i], colors[i + 1]
    return tuple(int(c1[j] + (c2[j] - c1[j]) * frac) for j in range(3))


def apply_gradient(frame, gradient_colors, direction="horizontal",
                   shift=0.0, strength=0.7):
    """Apply a gradient using NumPy arrays (much faster than per-pixel Python loops)."""
    import numpy as np

    arr = np.asarray(frame.convert("RGB"), dtype=np.float32)
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    if direction == "horizontal":
        t = (xx / max(1, w) + shift) % 1.0
    elif direction == "vertical":
        t = (yy / max(1, h) + shift) % 1.0
    elif direction == "diagonal":
        t = ((xx / max(1, w) + yy / max(1, h)) / 2 + shift) % 1.0
    elif direction == "radial":
        cx, cy = w / 2, h / 2
        max_dist = max(1.0, math.sqrt(cx * cx + cy * cy))
        t = (np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max_dist + shift) % 1.0
    else:
        t = (xx / max(1, w) + shift) % 1.0

    stops = np.asarray(gradient_colors, dtype=np.float32)
    scaled = np.clip(t, 0, 1) * (len(stops) - 1)
    idx = np.minimum(scaled.astype(np.int32), len(stops) - 2)
    frac = (scaled - idx)[..., None]
    colors = stops[idx] * (1.0 - frac) + stops[idx + 1] * frac

    brightness = arr.mean(axis=2, keepdims=True)
    lum = brightness / 255.0
    tinted = colors * lum * strength + arr * (1.0 - strength)
    tinted = np.where(brightness < 15, arr, tinted)
    return Image.fromarray(np.clip(tinted, 0, 255).astype(np.uint8), "RGB")


# ---------------------------------------------------------------------------
# Core conversion (based on gif-for-cli, patched)
# ---------------------------------------------------------------------------

def get_source_dimensions(input_path):
    """Get width and height of source media."""
    result = subprocess.run([
        "ffprobe", "-v", "quiet", "-select_streams", "v:0",
        "-show_entries", "stream=width,height", "-of", "csv=p=0",
        input_path
    ], capture_output=True, text=True, timeout=10)
    parts = result.stdout.strip().split(",")
    if len(parts) == 2:
        return int(parts[0]), int(parts[1])
    return None, None


def convert(input_path, output_path, mode="truecolor", cols=60, rows=40,
            cell_char="#", gradient=None, direction="horizontal",
            animate=False, strength=0.7):
    """Full pipeline: gif-for-cli generate + export + aspect fix + gradient."""

    # Use gif-for-cli for the heavy lifting
    gfc = shutil.which("gif-for-cli")
    if not gfc:
        # Try common install locations
        for candidate in [
            os.path.expanduser("~/.local/bin/gif-for-cli"),
            os.path.join(os.path.expanduser("~"),
                         "AppData/Roaming/Python/Python314/Scripts/gif-for-cli.exe"),
        ]:
            if os.path.exists(candidate):
                gfc = candidate
                break

    if not gfc:
        print("Error: gif-for-cli not found. Install with: pip install gif-for-cli")
        sys.exit(1)

    # Step 1: Generate ASCII art GIF via gif-for-cli
    tmp_gif = tempfile.mktemp(suffix=".gif")
    cmd = [
        gfc,
        "--export", tmp_gif,
        "--cols", str(cols),
        "--rows", str(rows),
        "--display-mode", mode,
        "-c", cell_char,
        "--no-display",
        input_path,
    ]
    print(f"Converting with mode={mode}, cols={cols}...")
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    if result.stdout:
        print(result.stdout.strip())
    if result.returncode != 0:
        print(f"Error: {result.stderr}")
        sys.exit(1)

    # Step 2: Fix aspect ratio
    src_w, src_h = get_source_dimensions(input_path)
    if src_w and src_h:
        # Get current output dimensions
        out_w, out_h = get_source_dimensions(tmp_gif)
        if out_w and out_h:
            src_ratio = src_w / src_h
            out_ratio = out_w / out_h
            if abs(src_ratio - out_ratio) > 0.05:
                corrected_h = int(out_w / src_ratio)
                corrected_h = corrected_h + (corrected_h % 2)  # even number
                tmp_fixed = tempfile.mktemp(suffix=".gif")
                print(f"Fixing aspect ratio: {out_w}x{out_h} -> {out_w}x{corrected_h}")
                subprocess.run([
                    "ffmpeg", "-y", "-i", tmp_gif,
                    "-vf", f"scale={out_w}:{corrected_h}:flags=lanczos",
                    tmp_fixed
                ], capture_output=True, timeout=300)
                os.replace(tmp_fixed, tmp_gif)

    # Step 3: Apply gradient (if requested)
    if gradient and gradient in GRADIENTS:
        gradient_colors = GRADIENTS[gradient]
        print(f"Applying gradient: {gradient} ({direction})"
              f"{' [animated]' if animate else ''}...")

        tmp_dir = tempfile.mkdtemp()
        try:
            # Extract frames
            subprocess.run([
                "ffmpeg", "-y", "-i", tmp_gif,
                os.path.join(tmp_dir, "frame_%04d.png")
            ], capture_output=True, timeout=300)

            # Get frame rate
            result = subprocess.run([
                "ffprobe", "-v", "quiet", "-select_streams", "v:0",
                "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0",
                tmp_gif
            ], capture_output=True, text=True, timeout=10)
            fps_str = result.stdout.strip()
            if '/' in fps_str:
                num, den = fps_str.split('/')
                fps = float(num) / float(den)
            else:
                fps = float(fps_str) if fps_str else 12

            frames = sorted([
                os.path.join(tmp_dir, f) for f in os.listdir(tmp_dir)
                if f.startswith("frame_") and f.endswith(".png")
            ])

            for i, fp in enumerate(frames):
                img = Image.open(fp).convert("RGB")
                shift = (i / len(frames)) if animate else 0.0
                img = apply_gradient(img, gradient_colors, direction,
                                     shift, strength)
                img.save(fp)
                if (i + 1) % 20 == 0:
                    print(f"  {i + 1}/{len(frames)} frames...")

            # Reassemble
            subprocess.run([
                "ffmpeg", "-y", "-framerate", str(fps),
                "-i", os.path.join(tmp_dir, "frame_%04d.png"),
                tmp_gif
            ], capture_output=True, timeout=120)
        finally:
            shutil.rmtree(tmp_dir)

    # Step 4: Move to final output
    shutil.move(tmp_gif, output_path)
    size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"Done! {output_path} ({size_mb:.1f} MB)")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def cmd_convert(args):
    convert(
        input_path=args.input,
        output_path=args.output,
        mode=args.mode,
        cols=args.cols,
        rows=args.rows,
        cell_char=args.char,
        gradient=args.gradient,
        direction=args.direction,
        animate=args.animate,
        strength=args.strength,
    )


def cmd_gradients(args):
    print("Available gradient presets:\n")
    for name, colors in GRADIENTS.items():
        hex_stops = " -> ".join(f"#{r:02x}{g:02x}{b:02x}" for r, g, b in colors)
        print(f"  {name:12s}  {hex_stops}")
    print(f"\nDirections: horizontal, vertical, diagonal, radial")
    print(f"Add --animate to shift gradient over time")


def cmd_batch(args):
    """Apply a gradient to an already-converted ASCII GIF."""
    if args.gradient not in GRADIENTS:
        print(f"Unknown gradient: {args.gradient}")
        print(f"Available: {', '.join(GRADIENTS.keys())}")
        sys.exit(1)

    gradient_colors = GRADIENTS[args.gradient]
    print(f"Applying {args.gradient} gradient to {args.input}...")

    tmp_dir = tempfile.mkdtemp()
    try:
        subprocess.run([
            "ffmpeg", "-y", "-i", args.input,
            os.path.join(tmp_dir, "frame_%04d.png")
        ], capture_output=True, timeout=60)

        result = subprocess.run([
            "ffprobe", "-v", "quiet", "-select_streams", "v:0",
            "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0",
            args.input
        ], capture_output=True, text=True, timeout=10)
        fps_str = result.stdout.strip()
        if '/' in fps_str:
            num, den = fps_str.split('/')
            fps = float(num) / float(den)
        else:
            fps = float(fps_str) if fps_str else 12

        frames = sorted([
            os.path.join(tmp_dir, f) for f in os.listdir(tmp_dir)
            if f.startswith("frame_") and f.endswith(".png")
        ])

        for i, fp in enumerate(frames):
            img = Image.open(fp).convert("RGB")
            shift = (i / len(frames)) if args.animate else 0.0
            img = apply_gradient(img, gradient_colors, args.direction,
                                 shift, args.strength)
            img.save(fp)
            if (i + 1) % 20 == 0:
                print(f"  {i + 1}/{len(frames)} frames...")

        subprocess.run([
            "ffmpeg", "-y", "-framerate", str(fps),
            "-i", os.path.join(tmp_dir, "frame_%04d.png"),
            args.output
        ], capture_output=True, timeout=120)

        size_mb = os.path.getsize(args.output) / (1024 * 1024)
        print(f"Done! {args.output} ({size_mb:.1f} MB)")
    finally:
        shutil.rmtree(tmp_dir)


def main():
    parser = argparse.ArgumentParser(
        prog="ascii-gif-studio",
        description="Convert GIFs/videos to ASCII art with color gradients.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # convert
    p_convert = subparsers.add_parser("convert", help="Convert a GIF/video to ASCII art")
    p_convert.add_argument("input", help="Input GIF or video file")
    p_convert.add_argument("-o", "--output", required=True, help="Output GIF path")
    p_convert.add_argument("--mode", default="truecolor",
                           choices=["truecolor", "256fgbg", "256", "nocolor"])
    p_convert.add_argument("--cols", type=int, default=60)
    p_convert.add_argument("--rows", type=int, default=40)
    p_convert.add_argument("--char", default="#", help="Cell character (default: #)")
    p_convert.add_argument("--gradient", help="Gradient preset name")
    p_convert.add_argument("--direction", default="horizontal",
                           choices=["horizontal", "vertical", "diagonal", "radial"])
    p_convert.add_argument("--animate", action="store_true",
                           help="Animate gradient shift over time")
    p_convert.add_argument("--strength", type=float, default=0.7,
                           help="Gradient blend strength 0.0-1.0")
    p_convert.set_defaults(func=cmd_convert)

    # gradients
    p_gradients = subparsers.add_parser("gradients", help="List available gradient presets")
    p_gradients.set_defaults(func=cmd_gradients)

    # batch gradient (apply to existing ASCII GIF)
    p_batch = subparsers.add_parser("gradient",
                                    help="Apply gradient to existing ASCII GIF")
    p_batch.add_argument("input", help="Input ASCII art GIF")
    p_batch.add_argument("-o", "--output", required=True, help="Output GIF path")
    p_batch.add_argument("gradient", help="Gradient preset name")
    p_batch.add_argument("--direction", default="horizontal",
                         choices=["horizontal", "vertical", "diagonal", "radial"])
    p_batch.add_argument("--animate", action="store_true")
    p_batch.add_argument("--strength", type=float, default=0.7)
    p_batch.set_defaults(func=cmd_batch)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
