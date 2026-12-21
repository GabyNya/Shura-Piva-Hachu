# AGENTS.md — Shura: Piva Hachu
## Project invariants
- Native Android game; Godot 4.5.1 stable, GDScript, Compatibility / GL Compatibility renderer.
- Package ID: com.shurastudio.pivahachu; portrait orientation; Ukrainian UI; target 60 FPS with optional 30 FPS mode planned.
- Offline-first, no ads, IAP, mandatory account, or network permission.
- Shura is an adult, naturally proportioned, friendly (never romantic), sleepy cherry-haired woman with straight bangs and a cherry-print shirt. Never chibi or emoji substitute.
- Visual target: detailed original HD pixel art, hand-authored palettes, nearest-neighbor sampling, layered shading and warm atmospheric lighting.
- Palette: #160D16, #8D2347, #541A32, #FF769D, #F4CB77, #FFF0E9.
- Do not use copyrighted game assets, music, logos, or characters. Generate assets deterministically; do not generate game assets at runtime.
- Content data must remain separate from gameplay logic. Keep scripts modular and typed where practical.
- All navigation controls must lead to working content; do not add inert placeholder buttons.
- Friendship is platonic. Reproduce the secret phrase verbatim when its unlock is implemented.
## Build and quality
- CI uses Godot 4.5.1 and Android debug export. Never claim an APK exists until a workflow artifact is verified.
- Never commit signing keys, passwords, or release keystores.
- Save files live in user://, are versioned, and must support safe backup/restore and offline earnings.
- Run python3 tools/generate_assets.py when art source changes.
- Run python3 tests/test_economy.py and headless Godot validation before marking a build ready.
- Document incomplete features in ROADMAP.md.
