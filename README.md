# rainbow-ghost-reels

Code-rendered 3D mascot reels in the "mulgaebal" Instagram format: a mouthless rainbow-mohawk vinyl ghost, a short setup caption, a song drop, a group dance, and an ironic "…한 사람 0명" punchline.

Everything here is built locally: the characters are modelled from primitives in Blender (bpy, EEVEE), the music and SFX are synthesized in numpy, and the captions are burned in with PIL. No video model is used.

## Contents

| path | what |
|---|---|
| `skills/mascot-dance-reel/` | Agent skill: format rules (frame, cast, captions, edit, emotion beat, props), teardown of 20 reference reels, music/harmony/SFX research (`references/music-and-sfx.md`) |
| `skills/imgen-character-assets/` | Agent skill: keeping a character consistent across image-generated variants and sticker sheets |
| `projects/ghost-kaltoe/` | Reel v1 (20.8 s): "오늘은 진짜 칼퇴한다…" → "칼퇴한 사람 0명". `scene.py` (Blender scene + dance), `music.py` (150 BPM score), `compose.py` (captions + mux), `render.sh` |
| `projects/ghost-expressions/` | Mouthless expression rig + demo (7.6 s): blush, /// hatch lines, hands over eyes, peek, sweat drop, tear pools, falling tears, ^^ eyes, giggle, sparkles. `expr.py`, `sfx.py` (score + SFX cue map), `make_demo.py`, `render.sh` |
| `research/` | Measurement scripts (cuts, BPM, key, chord estimates, energy per bar, melody intervals) and the resulting JSON. Source videos are not included |
| `media/characters/` | Turnaround, pose sheets, 5 variants (shy, sleepy, office, baby, idol), ensemble lineup |
| `media/videos/` | 720p previews of both reels |
| `STORIES.md` | Three next-episode stories with beat sheets, SFX and keyframe prompts |
| `CONTEXT.md` | How the project got here and what is decided |

## Run

Requirements: Blender as a Python module (`bpy`, tested with 4.x in a venv), `ffmpeg`, `uv`.

```bash
# expression demo
cd projects/ghost-expressions
bash render.sh                                    # 456 frames, ~5 min on Apple silicon (3 chunks)
uv run --with numpy --with soundfile python sfx.py audio/score.wav
uv run --with numpy --with pillow python make_demo.py frames audio/score.wav out/ghost-expressions.mp4
```

`render.sh` points at a local Blender venv. Change the `PY=` line to your own `bpy` Python.
`make_demo.py` and `expr.py` import helpers from `../ghost-kaltoe`, so keep both folders side by side.

## Notes

- Captions use Apple SD Gothic Neo Heavy (macOS system font). On other systems, change `FONT` in `projects/ghost-kaltoe/compose.py`.
- Music is a code-written instrumental bed. The reference format uses a sung Korean hook, which needs a song model.
- The reference channel's reels were analysed only for measurements (timing, tempo, harmony estimates). None of its footage, audio or characters are in this repo.
