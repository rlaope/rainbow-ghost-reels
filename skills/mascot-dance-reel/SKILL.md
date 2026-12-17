---
name: mascot-dance-reel
description: Use when making a mulgaebal-style mascot dance reel.
version: 1.0.0
author: kami
license: MIT
metadata:
  hermes:
    tags: [reels, shorts, mascot, dance, instagram, 3d]
    related_skills: [vg-code-reel, imgen-character-assets]
---

# Mascot dance reel (mulgaebal format)

## When to Use
- Making a short Instagram/Shorts reel where our mascots dance to a song with a start caption and an end caption.
- Reviewing or researching another mascot channel in this format: reuse the measuring steps in the Pitfalls and `scripts/reel_sheets.py`.

Trigger: "물개발처럼", "캐릭터가 춤추고 음악 나오고 자막 시작·끝 두 개", a short 3D-toy mascot reel for Instagram/Shorts.

Source of the rules: 20 reels of @mulgaebal (1.4만 followers, 57 posts) measured on 2026-12-17 (frames every 0.5 s, scene cuts, beat track, onset cross-correlation, caption pixel boxes). Per-reel breakdown and numbers: `references/mulgaebal-teardown.md`. Raw sheets: `workspace/research/mulgaebal/`.

## The format in one line
Hero mascot says one relatable first-person line → the signature song drops and the cast dances → one ironic "…한 사람 0명" line closes it over the group dance. Picture carries everything; text is only the hook and the punchline.

## Rules

**Frame**
1. 1080x1920, 60 fps, 19-27 s (measured median 19.9 s; 8.3 s and 38.4 s outliers did worst). Music from frame 0, no silent lead-in.
2. One themed set per reel, built for that joke (bedroom at 4 am, park festival with bunting, dream clouds with a moon, gym, beach dock). Bright pastel, soft studio light, warm floor.

**Cast**
3. One fixed cast in soft matte vinyl/blind-box 3D: chubby, big head, bead eyes with highlights, blush, small open smile. One hero (their navy penguin in a blue school uniform and red tie) carries the story; the ensemble (bear, rabbit, cat, chick, monkey, sheep) joins for the dance. The channel mascot (the seal) appears as a cameo or a sign-off peek, not in every reel.
4. The hero's face sells the hook: open on a close-up with a clear emotion (crying ㅠㅠ, wink, shock). Props carry the song: a sash or picket sign printed with the lyric hook.

**Captions (the "two lines")**
5. Start caption, 0 to about 3 s: the hero's 반말 혼잣말 about a situation everyone knows ("지금 새벽 4시…", "나 진짜 잔다", "진짜 이 이름으로 해야 해요?"). A setup may chain 2-4 short lines, one at a time, each held 1-2 s, ending on "…" or ㅠㅠ.
6. End caption, last 3-4 s, held to the end: the punchline pattern **"<the setup action>한 사람 0명"** ("이름 외운 사람 0명", "양 세다가 잠든 사람 0명", "먼저 끊은 사람 0명"). It contradicts the setup and pokes the viewer; seen in 5 of the 8 reels viewed (the other 3: one promo, two only half viewed). A viewer-directed question just before it ("님들은 왜 안 자요?") works.
7. Optional middle: the song's lyric hook revealed word by word on the sung words ("이름은 / 뭔이름이냐 / 너대로살아라 / 넌너다"), or 2-line karaoke with the sung letter tinted. Nothing else on screen.
8. Style: white heavy rounded Korean gothic, thick dark navy outline (about 6 px at 1080 wide), no box. One line, centered, top band at 11-17% of height (y 210-340 px), cap height about 50-60 px, at most ~80% of width. Never at the bottom (Instagram UI covers it).

**Music**
9. One original signature song with a chantable Korean hook, reused across reels: 11 of 20 reels track at 152 BPM and onset cross-correlation groups about 10 of them as the same song family. The song is the brand; visuals change per reel. Use a song we own (Suno, per `songwriting-and-ai-music`), never a commercial track.
10. The dance starts on the drop. Slow emotional setups use a 76-78 BPM intro before the drop.

**Edit**
11. Hard cuts only. Shot length about 2-3.5 s (top 7 reels averaged 3.4 s per shot, bottom 7 averaged 2.6 s). About 60% of cuts land on a beat. Close-up for the emotion, medium for solo dance, wide for the group; small push-ins inside shots.
12. Escalate the cast across the reel: solo → a few friends → crowd. End on the full group dancing under the punchline so the loop restarts cleanly.

**Emotion beat (shy → laugh it off)**
14. The cutest beat in the channel is an embarrassed or flustered moment that the hero laughs off: a sweat drop or wide-eyed freeze (DhA0LimBEUv 4.5 s, DhA7hl7SntL 4.5 s, DhA5-NohtK6 5.5 s), then ^^ eyes and a giggle on the next beat, then the dance. Shape it as freeze/blush (0.5-1 s) → stop beat → ^^ on the drop. Not every reel needs it. Use it when the hook is a small social embarrassment.
15. Mouthless expression kit for our ghost (`khope-videogen/projects/ghost-expressions/expr.py`): bead eyes ↔ ^^ arc eyes, glossy tear pools on the lower lid, tear drops that slide down the cheek and then fall, blush that swells and turns hot pink, /// hatch lines, a sweat drop, hands that cover the eyes / peek / hold the cheeks, crest droop, giggle tremble, sparkles. Drive them all from one `expression(t)` dict so a reel can cue them on the beat grid.

**Props and set pieces (one hero prop per reel, used as a dance tool)**
16. Every reel builds the joke around one physical object the cast dances with: eraser and chalkboard (DhA0LimBEUv), alarm clock reading 23:59 → 00:00 (DhAtzA7yYke), picture book with "모두 잘 자! 9/10 → 끝! 10/10" pages (DhAxPQeSBNo), ringing phone in a cinema (DhA5-NohtK6), bubble-wrap keyboard (DhAwGocBRsX), birthday cake + crown (DhA-0ijhGiB), gym balls (DhA0nL4ymXM), gift box + wind chimes (DhB1caLzInx), boat → cruise ship → aircraft carrier escalation (DhB4iUrhl3D), ramen bowl + snack bag (DhAZE2fBowW). Screens and signs on the prop carry numbers or the lyric so captions stay short.
17. Escalate the prop with the cast: one ball → a ball each; a rowboat → a cruise ship → a carrier. The end shot shows the whole cast with the prop multiplied.

**Music and SFX**: see `references/music-and-sfx.md` (measured keys, progressions, energy curve, melody stats, cue map). In short: 150-152 BPM major-key diatonic loop, half-time muffled setup, one stop beat, a drop that opens the filter, a stepwise hook with one leap on the key word, and SFX placed on picture changes, not piled on.

**Promo exception**
13. A giveaway or ad reel (free profile pictures, paid collab) may use many short captions in speech bubbles and still perform (3,787 likes), but the cast, set and song stay the same.

## Our version
- Cast: pick one hero from our mascots and keep it in every reel. Candidate made 2026-12-17: the rainbow-mohawk cream ghost, vinyl turnaround `workspace/media/imagen/rainbow-ghost-turnaround_1.png` and pose sheet `rainbow-ghost-poses_2.png`; it has no mouth, so emotion comes from eyes, blush and crest. Add 3-5 ensemble mascots in the same material before the first reel.
- Before production, confirm the motion pipeline actually exists: `tool_search` "video generate" and the OG `/v1/models` list for a video model. If none, animate in Blender from the mascot shapes (`imgen-character-assets` → 3D mascot scenes, `workspace/tools/blender3d/`). Do not claim a dance clip until a rendered file exists.
- Working pipeline (v1 `khope-videogen/projects/ghost-kaltoe`, 2026-12-17): Higgsfield video needs a Nous Portal connect and OG lists no video/music model, so the reel is built locally. `scene.py` builds the ghosts from primitives in bpy (EEVEE, Standard view, exposure -1.5; AgX looks washed out, plain Standard blows out), a code-driven dance on the BPM grid, 6 shots, 1248 frames at 60 fps in ~15 min with 3 parallel chunks. `music.py` writes a numpy kawaii-pop bed on the same grid, mastered to -14 LUFS. `compose.py` burns both captions (Apple SD Gothic Neo Heavy 74 px, navy stroke 9, centre y 300) and muxes. Copy that project for the next reel.
- The numpy bed has no vocals. The reference's sung lyric hook needs a song model (Suno or similar); say so instead of calling the bed a song.
- Expression demo (v2, 2026-12-17, `khope-videogen/projects/ghost-expressions`): `expr.py` imports the primitives from `ghost-kaltoe/scene.py`, 456 frames at 60 fps in ~4.6 min (3 chunks, ~1.8 s/frame). `sfx.py` writes the score + SFX: the IV-V-iii-vi setup resolves V→I on the ^^ frame. Its RMS target is -16.2 dB, because -15.0 measured -12.8 LUFS. `make_demo.py` reuses the kaltoe caption renderer with new `CAPS`.
- Arm aiming: give each arm pivot a quaternion `direction.to_track_quat('Z','Y')` and move the shoulder forward to about y -0.40 to cover the eyes. With the old Euler-Y arm, the hands landed on the cheeks.
- Variant sheets (imgen `--ref rainbow-ghost-turnaround_1.png`): `ghost-distill-{shy,sleepy,office,baby,idol}_1.png`. Imgen adds a mouth on yawns. Strip it when modelling, because the ghost stays mouthless. Ensemble lineup: `ghost-cast-lineup_1.png` (ghost, cloud lamb, mint jelly octopus, star-candy chick, tofu cube cat).
- Captions are burned in with PIL/HyperFrames in the style of rule 8; the music bed comes first and the cut sheet is locked to its BPM.
- Write the start and end lines before anything else and check the pair reads as setup → "0명" reversal.

## Pitfalls
- Likes in the teardown are a snapshot. Posts from 2026-12-17 were under a day old, so their low counts partly reflect age. Do not read "bottom" reels as failed formats.
- Whisper (small/medium) cannot transcribe the sung lyrics under the music; it hallucinates "구독과 좋아요 부탁드려요". Read lyrics from the on-screen captions instead.
- This Mac's ffmpeg has no `drawtext`. Label contact sheets in PIL (`scripts/reel_sheets.py`).
- Instagram reels lists need the logged-in Aside tab (`arc-logged-in-js`); headless shows only the profile counts. Download with `uvx yt-dlp` using `/reel/<id>/` URLs.
