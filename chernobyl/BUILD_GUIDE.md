# PovInTime 3D toon pipeline — exact rebuild guide (Chernobyl Part 1 reference build)

This kit is the complete, working pipeline that produced POV_Chernobyl_Part1_v4.mp4 (57.5 s, 1080x1920, 30 fps).
Rebuild it 1-for-1 by running these files unchanged. Do not rewrite the scene, rig, compositor or audio code.

## What's in the kit
| File | What it does |
|---|---|
| `schern.py` | The whole Blender scene: 5 sets (bedroom + Pripyat at night + Unit 4 explosion, kitchen, sunny street, living room at sunset, front door/stairwell), toon materials + outlines, POV arms, characters, camera per shot, motion, collision check, render modes |
| `pombase.py` | Shared base library loaded by `schern.py`: render setup, geometry helpers (`box`, `cyl`, `sphere`, `capsule`, `empty`), batching (`finalize_batches`), the `Person` character rig (walk/run cycles, lip-sync, gestures), easing/path helpers |
| `pch1lines.json` | The 10 dialogue lines: key, speaker, start time (s), duration, lip-sync envelope, text |
| `vo/l1.wav … l10.wav` | The Kokoro voices used (regenerate with `gen_voices.py` only if lines change) |
| `gen_voices.py` | Kokoro-onnx voice generation (voices: Katya af_sky, Mama af_heart, Petrov am_onyx, Misha am_puck; speeds 1.12–1.22) |
| `mktex.py` + `tex/` | Generates all textures (panel-block facades night/day, tiles, gingham, padded door, wallpaper, wall carpet, stairwell wall, parquet, 3 sky domes) |
| `chaudio.py` → `chaudio.wav` | Soundtrack: score (D drone, heartbeat 72→128 bpm, string tremolo, stingers) + SFX + dialogue, ducked and mixed |
| `chcomp.py` | Compositor: raw render frames 0-1487 + captions (word pop), speaker tags, hook banner, pill, location/time tag, evacuation countdown, fact cards, "8 HOURS LATER" card, red vignette, whip blurs, A/B end screen → final MP4 with audio |
| `fonts/` | Poppins Bold + Medium (install before compositing) |
| `RUN-CHERNOBYL-STILLS.bat`, `RUN-CHERNOBYL-RENDER.bat` | Windows batch files for the RTX PC |
| `RULES.md` | Dillon's standing production rules — every frame must pass them |
| `HANDOFF_Chernobyl_Part1.md` | The original creative handoff (shot list, script, overlays, sound spec) |

## Requirements
- Render machine: Dillon's RTX PC, Blender 5.1.2 x64 (`C:\Program Files\Blender Foundation\Blender 5.1\blender.exe`), EEVEE on GPU.
- Compositing/audio machine: Python 3.11+ with `numpy`, `scipy`, `soundfile`, `Pillow`, and `ffmpeg` on PATH.
- Voices (only if regenerating): `pip install kokoro-onnx soundfile` plus `kokoro-v1.0.onnx` and `voices-v1.0.bin` from github.com/thewh1teagle/kokoro-onnx/releases (model-files-v1.0).
- Optional local checks without a GPU: `pip install bpy==5.1.2` (Python 3.13) runs the collision check and Workbench previews.

## Steps (exactly in this order)
1. Put `schern.py`, `pombase.py`, `pch1lines.json`, `tex\` and the .bat files in one folder on the RTX PC (reference: `Videos\PovInTime\Chernobyl`).
   Re-read the copied `schern.py` from the PC and confirm it matches the kit byte-for-byte.
2. Collision check (any machine with Blender/bpy):
   `CHECK=1 ENGINE=WORKBENCH blender -b --factory-startup -P schern.py -- out 0 1488 2`
   → must print `COLLISION_CHECK 722 frames 0 problems`.
3. Test stills on the RTX PC: run `RUN-CHERNOBYL-STILLS.bat` (EEVEE, 7 frames into `preview\`, ~1 min). Review: toon shading + black outlines, flat clean faces, filled skies/backgrounds, no pink.
4. Full render: run `RUN-CHERNOBYL-RENDER.bat` (frames 0..1487, ~3.3 s/frame on the RTX ≈ 85 min) → `renders\POV_Chernobyl_Part1_v4_raw.mp4` + `.done`.
5. Soundtrack: `python3 chaudio.py` (needs `vo\` and `pch1lines.json`) → `chaudio.wav` (57.5 s).
6. Composite: install the fonts, then in the kit folder
   `python3 chcomp.py test RAW.mp4 1.0 2.5 4.4 9.6 13.5 16.5 25.0 30.5 38.8 45.0 47.2` → review `chcomp_test.jpg`
   `python3 chcomp.py mp4 RAW.mp4 POV_Chernobyl_Part1.mp4` → must print `QA pink problems: 0`.
   (chcomp.py expects the fonts at `/usr/share/fonts/truetype/google-fonts/`; change the `FB`/`FM` paths at the top on Windows.)
7. Deliver: the MP4, plus a public link (Higgsfield media upload → cloudfront URL) for Muse.

## Reference checks (what a correct build shows)
- 1.0 s explosion flash over Pripyat; 2.5 s Katya close-up talking; 4.4 s blue column + fireball over the plant.
- 9.6 s Mama pacing in the kitchen on the phone; 13.5 s you have stood up from the table.
- 16.5 s looking down at the fire trucks; 25.0 s Petrov walking up the street toward your bike, cars ahead.
- 38.8 s Mama turned to the sunset window, plume outside; 45.0 s Misha stepped into the doorway.
- 46.5–48.3 s whip round to Mama yelling in the hallway behind you, then back to Misha.
- Final: 57.5 s, 1488 raw frames, QA pink 0, all text inside x 60–930 / y 230–1450.

## Making a new episode in this style
Copy `schern.py` → new scene file; keep the `exec(pombase)` header, the toon `mat()` (with flat skin), `outline()`, POV arms, `mover()`, `handheld()`, look-around noise, collision check and main block. Replace the sets, characters, `SHOTS`, `animate()` and `set_cam()`. New lines → `gen_voices.py` → new `pchNlines.json`. Copy `chaudio.py`/`chcomp.py` and change only the timings, text, facts and cards.
Apply RULES.md, including: darker skies, constant movement, and all three parts built at the same time.
