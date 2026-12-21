# ASCII Motion tool (isolated utility)

This folder contains a vendored copy of **ASCII GIF Studio** by Ryan Sprouse, a modernized fork of Google's `gif-for-cli`.

It is kept separate from the Godot game runtime: it does not add network permissions, runtime dependencies, or game code.

## What it does

- Converts an existing animated GIF or video into an ASCII-rendered animation.
- Supports color modes and gradient presets, including a red `fire` gradient.
- Can animate the gradient between frames.

**Important:** this is an ASCII video converter, not a text-to-video or character-animation AI. It transforms an existing moving source clip. For our original “THE AWAKENING” concept, the anime-girl motion must first be rendered as a source GIF/video; this tool then applies the ASCII treatment and red palette.

## Setup

Python 3.8+, FFmpeg (including `ffprobe`) required.

```bash
cd tools/ascii-motion
python -m pip install -r requirements.txt
python ascii_gif_studio.py gradients
```

## Convert a source animation

```bash
python ascii_gif_studio.py convert input.gif -o output_ascii.gif --cols 72 --gradient fire --direction diagonal --animate --strength 0.9
```

For an MP4 source, use an MP4 output path only after checking the upstream tool's supported output behavior; GIF is the documented export target.

## Upstream

- Source: https://github.com/fruitmob/ascii-gif-studio
- Original project: https://github.com/google/gif-for-cli
- License: Apache-2.0. The upstream license is included as `LICENSE`.
- Upstream code is copied into this folder without changing its implementation. Project-specific instructions are in this README.
