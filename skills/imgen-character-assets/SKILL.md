---
name: imgen-character-assets
description: Use when making character art or sticker sets via imgen.
version: 1.0.0
author: kami
license: MIT
metadata:
  hermes:
    tags: [image-generation, stickers, emoji, character, kakaotalk]
    related_skills: []
---

# imgen character assets (Kami and other mascots)

The basic imgen.sh usage (models, sizes, output dir, MEDIA line) is in workspace AGENTS.md. This skill covers the workflow on top of it:
- keeping a character consistent across images
- building multi-panel sheets, such as KakaoTalk-style emoji or sticker sets
- slicing sheets into individual files people can actually use

## When to Use
- Making a mascot or character image, especially Kami, where consistency with a reference matters.
- Making sticker, emoji or emoticon sets, or other multi-panel grids, that need to be split into individual files.

## Procedure

1. **Lock the character from the reference.**
   - **카미는 두 형태가 있다.** `kami-avatar.png`의 초록 눈·검은 코트 치비뿐 아니라, 검은 뾰족머리·왼쪽 옆얼굴·줄무늬처럼 흰 틈이 난 검은 스카프의 흑백 남성 마크도 **카미 로고**다. 사용자 지정 참조를 우선하고 둘을 임의로 교체하지 않는다. 흑백 로고 지정본은 `workspace/media/imagen/refs/kami-logo-profile.png`. 그 주변 blob 조각은 배경이며, 중심의 머리·스카프만 참조한다.
   - 기존 이미지의 폭·글꼴 수정은 캐릭터나 구도 변경 허가가 아니다. 마스코트 위·제목 하단 중앙 한 줄 구도를 좌우형·두 줄 제목으로 바꾸지 말고, 부분적인 반려를 카미 전체 제거 지시로 확대하지 않는다.
   - Kami's ref is `workspace/media/imagen/refs/kami-avatar.png` (since 2026-11-20 the less-glossy 2D cel version khope picked, 1024px; `kami-avatar-460.png` is the same image at the old size). The older glossy original is kept as `kami-avatar-orig.png`; use it only when asked for the old look. Brand refs (omh-logo, wordmark) sit in the same folder.
   - Run vision_analyze on the ref once. Copy the concrete traits into the prompt: hair, eye color, outfit details, accent colors.
   - Pass the ref with `--ref`. State in the prompt that it is the same character with the same face and outfit in every panel.
   - Do both. Text alone drifts, and the ref alone loses small details such as lining color and buckles.

2. **Write the prompt to a file and pass it with `--prompt-file`.**
   - Write the file to an absolute path under `~/.hermes/profiles/kami/cache/scratch/`, and pass that same absolute path.
   - Do not write `$TMPDIR` in the shell command. In the terminal it can resolve to the system temp dir instead of the scratch dir write_file used, and the script fails with FileNotFoundError.

3. **Sticker/emoji sheet prompt structure** (worked first try):
   - Start with the character-lock paragraph from step 1.
   - Layout: "N separate stickers in a clean C columns x R rows grid on pure white, generous even spacing, thick white die-cut outline, no grid lines".
   - KakaoTalk emoticon style line:
     - super-deformed chibi, thick rounded black outlines, flat bright cel colors
     - exaggerated expressions with small effect symbols (sweat drops, sparkles, steam)
     - a short bold Korean caption in a chunky rounded font with a white outline
     - "render the Korean text exactly as written"
   - Add a numbered list per panel: the caption in quotes, then the pose and a prop that carries the joke.
   - For work-use sets, follow the workday: clock in → confirm → working → deploy → bug → LGTM → meeting → coffee → incident panic → clock out.
   - Run with `--size 1536x1024 --quality high --n 2`. Each sheet takes about 45 s, they run in parallel, and you get a spare.

4. **Verify every sheet with vision_analyze before replying.**
   - Ask for each caption exactly as rendered.
   - Also ask about typos, garbled Hangul, missing panels and character drift.

5. **Slice into individual files** with `scripts/slice_sheet.py`:
   ```
   /usr/bin/python3 ~/.hermes/profiles/kami/skills/creative/imgen-character-assets/scripts/slice_sheet.py SHEET.png --cols 5 --rows 2 --out media/imagen/<set>/ --names 01-출근완료,02-...
   ```
   - The script snaps each cut to the lowest-ink gutter near the even split. Generated grids are not evenly spaced, and a naive equal split clips wide captions.
   - It writes 512px square padded tiles plus `_check.png`, which shows the tiles separated by red gaps.
   - Run vision_analyze on `_check.png` and ask whether any tile is clipped or contains a fragment of a neighbor. Delete `_check.png` afterwards.

6. **Report in Korean.**
   - One line per panel (caption: pose).
   - Then the verification result and where the sliced files are.
   - Then limits. Example: the background is white, not transparent, so offer a transparent pass for Discord or Slack custom emoji.
   - Attach the sheets with `MEDIA:` lines.

## Reusing existing character art (no generation)

Do this before reaching for paid generation. Check `workspace/media/imagen/` (for example the green-screen full-body poses) and any reference image the user just sent. Cut out with numpy and PIL. scipy is not available in the execute_code kernel, so write connectivity as a BFS with `collections.deque`.
- **Green screen:** alpha = `clip(1 - (g - max(r,b) - 40)/60, 0, 1)`. Then clamp g to `max(r,b)+8` to remove green spill, and crop to `getbbox()`.
- **White background:** do NOT key on whiteness globally. That makes white skin, eye whites and palms transparent. Instead:
  - flood-fill only the near-white pixels (`min(r,g,b) >= 232`) that connect to the image border;
  - soft-alpha only the boundary ring, using `(255 - min)/90`;
  - un-premultiply those edge pixels: `(c - (1-a)*255)/a`.
- **Composition refs (character peeking over letters, etc.):**
  - remove the overlapping objects with geometric rectangles below their top edges;
  - keep only the component that connects to a seed point on the head (BFS);
  - record the "ledge" y where the fingers meet the removed object, so the page can align it.
- **Verify on two backgrounds.** Composite the cutout on the dark site background and on magenta, and run vision_analyze on each. Ask whether interior whites (skin, eyes, palm) are filled, whether there is a white halo, and whether any leftover object pieces or straight cut edges remain.
- **Clean the ledge contact (hand resting on removed letters).** Rectangle removal leaves a grey bevel strip under the fingers and a dotted, speckled finger bottom. Per-pixel outline tracing does not fix it, because each pass leaves new speckles. Instead:
  - cut everything in the hand zone below one flat y (the fingers' contact row);
  - binarize alpha there (<128 → 0, else 255);
  - paint a 2 px warm-ink line along that row, and ink the leftmost opaque pixel of each row for the sliced side;
  - erase any remaining neutral grey (|r−b|<14, mean>80) below the line elsewhere, for example under a buckle.
  - Fingers that sit flat on a clean base line read as "resting on the ledge". Zoom-check that strip on magenta.
- **Defringe the hair outline.** Excluding skin and hand zones, first contract the alpha by 1 px (drop opaque pixels that touch transparency). Then recolour the new 1 px edge to ink wherever its mean is above 60. A white-background key leaves a dotted light rim on dark hair, and recolouring alone within 2 px still shows that rim on a saturated purple check background. Verify by zooming 3× on a purple fill.
- **Tone touch-ups on official art** ("whiter skin, blacker coat"), with mask-limited numpy blends and a before/after check:
  - **Skin:** select pale warm pixels, then blend about 55% toward luminance-matched ivory (`lum+16, lum+10, lum+10`). At 100% the hands read as white gloves and the face as ghostly. Partial strength keeps the pink in the knuckles and ears.
  - **Coat:** select dark pixels below the head line, excluding green lining and purple hair highlights. Blend about 80% to a neutral black from a `(lum/120)^1.2` curve with a faint cool lift (`r,g ×.97, b ×1.07`). This removes the brown cast and keeps the leather sheen. If the mask is not body-limited, the hair loses its purple rim light.
  - Always save `<name>-orig.png` first, and judge from a side-by-side composite on the site background.

## Real people as game characters (developer rosters, team sprites)

1. Roster from public sources: `gh api repos/<org>/<repo>/contributors --paginate` plus each `gh api users/<login>` (name, company, bio, twitter). Mark who is confirmed staff (company field or an official page) apart from top outside contributors, and say how each was confirmed.
2. The reference is the person's PROFILE PICTURE, not a description of them: `curl -sL 'https://github.com/<login>.png?size=256'`. The sprite must read as that avatar (same hair, glasses, mask, cap, animal, colours). Tile all avatars into one labelled sheet and vision it once to note each avatar's traits for the prompt.
3. A project mascot appearing in the game is drawn from its OFFICIAL or community reference art, never an invented themed character. A "Hermes girl" invented from the theme (winged headband, toga) was rejected outright; Nous Girl's reference is the CGIC-AI/nous-girl-vrm `previews/{front,head}.png` (black bob with split fringe, white-band headphones, red/navy/white block dress, white tights and boots; non-commercial license). Search the mascot name plus `vrm`, `stackchan`, `fan art` to find such refs before drawing.
4. Make a 6-7 sprite pilot, show the reference-vs-sprite comparison sheet, and only then batch the rest.
5. A game character is not finished as one still. Plan movement frames (idle, two opposite walk steps, a jump/cheer) as part of the set and say so with the pilot, because the user asks for them next otherwise. The Nous Portal recipe (2x2 motion sheet from the accepted sprite, sprite-forge cut, magenta despill, QC retries) is in the `nous-portal-sprites` skill.

Generating through Nous Portal credit (call shape, parallel runner, copyright refusals): `references/nous-portal-image-gen.md`, `scripts/nous_image_batch.py`.

## Pitfalls
- **Parallel `--ref` jobs must each get their own `--work <dir>`.** gpt_imgen.py writes the downscaled ref to `work/ref.jpg`, so simultaneous jobs overwrite each other's ref and every job silently edits whichever image wrote last (2026-11-20: ten parallel retexture jobs all came back as the character sheet).
- **Retexturing a whole asset family to a new reference** (site sprites, expressions, crops): put each sprite on a 1024 white canvas at ~900 px and record the offset, edit with "keep EVERYTHING identical" + the texture list, map back to sprite size, then cut out with the border flood fill. Rebuild expression frames by blending the edited expression into the NEW base only inside a dilated mask of where the old expression differed from the old base, so hair stays pixel-identical across frames. After the cut, drop light pixels where the OLD alpha was 0 (trapped white between boots and hair gaps), contract neutral light edge pixels twice, re-ink the remaining light edge, and copy the old alpha below a ledge line. Check each on magenta and near-black and in the live page.
- 대량 생성 전에는 승인된 첫 결과물 한 장을 시범으로 검수합니다. 장수가 정해졌다면 별도 유료 탐색 호출을 추가하지 않습니다. 승인된 공급자 순서와 비용 한도는 아래 예시의 대체 경로나 여분 생성 옵션보다 우선합니다.
- When imgen fails with HTTP 404 `model_not_found`, list the gateway's `/v1/models` and look for any image model before trying another model id. If none is listed, generation is down on the gateway side, and retrying only burns time. Say so.
- If the user still wants generated art, first check for a connected image-generation connector (`tool_search` "image generate"). If it answers CONNECTION_REQUIRED, name it to the user as a route they can connect. Otherwise fall back to Codex's built-in image generation (worked 2026-11-14, when OG listed no image model at all):
  - write the prompt to a file;
  - run `codex exec --skip-git-repo-check -s workspace-write -C <dir> -i <ref.png> - < prompt.txt` in the background with notify, since one run takes about 3-4 min;
  - in the prompt, tell it to use its built-in image tool, not PIL, and to save the named PNGs in `<dir>`.
  - The prompt must come from stdin (`-`). Passing it as an argument after `-i` failed with "No prompt provided via stdin".
  - Redirect output to a log and check its tail as soon as the run exits. A quota stop prints `You've hit your usage limit ... try again at <time>` and exits with no PNGs. When that happens, do not retry right away. First look for existing images that can stand in (the user's screenshots, found GIFs or memes, official art, cut out as in "Reusing existing character art") or a code composite. Ship that now and report the generation blocker in one line; the user would rather get the cut-out version immediately than wait on a timed retry. Only when nothing existing can carry the request, write a background script that waits until the reset time, runs all the jobs, and prints each job's outputs and log tail. Start it with completion notify and tell the user the time.
  - Pass the previous accepted sheet as a second `-i` to keep a design while asking for a revision (cuter, fixed back view); it follows both refs.
  - For targeted trait fixes (colour of glasses, horns, limb count), make it an EDIT of the accepted sheet: "keep everything else identical" plus a numbered list of only the changes, with hex colours and per-pose limb counts. A fresh generation drifts the whole design. Describe shapes concretely and attach the official art that shows the trait; "make the horns bigger" alone turned them into bunny ears.
- **Game pixel sprites** (a character variant dropped into a pixel game video): ask for a 4x2 pose sheet on white with every game pixel as one equal square block, a 1 px dark outline, 2 shades per colour and no anti-aliasing; name every pose, including a back view with no face and two walk steps with clearly opposite legs. Cut each cell out with a border flood fill and scale by `target_zoom / block_px` with a hard alpha. Do not re-quantize or majority-downsample the result to a fixed palette: it turns faces into noise. Full recipe in the deltarune-fan-short skill's `references/montage-assets.md`.
- Otherwise build the image in code from official assets: a real app capture plus the official SVGs and the Kami PNGs, which you may only scale, tilt and place. For a feature or launch card (Kami + OMH lockup + a small code diagram), follow `references/html-composite-promo.md`: the asset paths, the headless-chrome render, and the connector-routing rules that took the most iterations.
- Mascots around an app window must be large and spread out, because a small row lined up under the window reads as "stuck on" and gets rejected. Make each one 16–31% of the image height and give each a different pose: sitting on the title bar, peeking from behind an edge, standing in front of a corner, floating. Ground them with a floor line and a soft reflection, and check that none covers UI text or leaves the frame.
- New omher default faces are drawn in code, not generated: same SVG grammar as `apps/omher/src/assets/avatars/face-*.svg` (one body path, diagonal two-stop gradient, white top-left highlight, `#1b1020` eyes). **omher slimes never get a mouth** (eyes only; expressions change the eyes): khope rejected an added smile/`o` mouth outright. Start from `workspace/media/omh/omher-mascots/build_new5.py`. Pick silhouettes that read by outline alone (clover, heart, triangle); vague lumps (bean, kidney, lopsided blob) read as a dented egg and overlap with blob. Round every convex tip, because one sharp point breaks the set. Check a lineup next to the shipped four and a 34px/22px sheet on dark and light.
- 3D mascot scenes (soft toys on dunes, landing hero) render locally with Blender when imgen is down or the shapes must match the SVGs exactly: `workspace/tools/blender3d/omher_scene.py` (run with its `.venv/bin/python`, bpy 5, Metal GPU, about 45 s at 2400x1350). It inflates each `face-*.svg` outline into a solid and keeps the SVG gradient and eye positions. Place characters by screen position (`CAST`: u, distance, scale) and read the printed screen boxes before rendering, so the headline area stays empty. Lay the text over the render in HTML (`media/omh/omher-mascots/hero-en.html`) and screenshot with the playwright `chrome-headless-shell`; measure text boxes against the character boxes, since a headline that touches a mascot gets flagged first. A looping clip of the same scene: `--anim 96 --size 1920x1080 --samples 96` writes one 4 s loop as frames (about 21 s a frame, 34 min in all, so run it in the background and report when it starts); `MOTION` holds each character's bounce, drift and blink, all in whole cycles so the last frame runs into the first. Check motion first with `--size 800x450 --samples 20` (2 min for all 96). Text goes on in ffmpeg from a transparent screenshot of the HTML (`--default-background-color=00000000`). For an animated story with the mascots acting around the product (walking on a MacBook, falls, hats), use the flat SVG version over the real app: `vg-code-reel` → `references/flat-mascot-app-film.md`. The Blender desk set (`references/blender-mascot-desk-film.md`) read as too 3D for a product intro.
- **Promo/feature cards:** the ref's glossy, plastic-looking chibi render was rejected as "별로"; khope wants a more anime (cel-shaded, crisp lineart, hard-edged shadows) look there. When he says to drop Kami, switch at once to the character-free card in `references/html-composite-promo.md` instead of regenerating the pose.
- **"Slightly less texture / more 2D anime" on the avatar itself:** run an edit of `kami-avatar.png` with "keep EVERYTHING identical" plus a numbered list (halve the specular gloss, drop grain/hatching in blacks, 2-3 flat cel tones, crisp lineart, "not flat vector"). With `--n 2` one result usually overshoots into a generic restyle (rounder hair, rearranged buckles), so compare both against the original side by side and pick the one that keeps the hair silhouette and buckles.
- **Reaction memes of Kami (crying, begging, etc.) keep the ref's polished glossy chibi style.** Generic "Korean reaction meme / KakaoTalk emoticon" wording got rejected as crude and ugly: it produced giant adult hands with palm creases, a screaming mouth, a snot bubble, gel-tube tears, burst lines and clip-art props. Write "keep the reference art style exactly, official character art quality", small chibi mitten hands, a cute pitiful pout instead of wailing, no snot, a plain background, and no props unless they were asked for.
- Choose the art style for the mood of each request and state it explicitly. Do not let it leak from earlier outputs or refs, because the user wants no fixed house style.
- Props like energy drinks or sodas get real-brand logos (e.g. a Monster-like claw). Write "generic unbranded" for such props in the prompt.
- When extending an existing set, keep numbering continuous (11-, 12-, ...) into the same folder, and when the user asks for individual images, attach every tile as its own MEDIA line instead of only the sheet.
- A "group photo with all N" cover is a separate generation (same --ref + lock paragraph, title in prompt). The model does not hit an exact crowd count (asked 20, got 18), so report the real count instead of claiming N.
- A user photo ref (e.g. a photo-collage meme) keeps its photographic face in the stickers: the cartoon body plus photo face mix comes out consistent across sheets.
- Keep captions short (2–6 syllables). Long captions overflow the cell and get clipped first when slicing.
- **Action pose sheets for film (a mascot that must move through a code-rendered video):**
  - Ask for 8 named full-body poses in a 4x2 grid on #00ff00, with generous margins and nothing crossing cells.
  - Lock the official art's rendering in words (palette, flat/stencil, no gradients) and pass the official art on a dark background as `--ref`.
  - Cut out with connected components rather than a grid split, because generated cells are uneven: `vg-code-reel` → `scripts/cut_pose_sheet.py`.
  - For more hero shots of the same design, pass one combo ref (accepted sheet left, official art right, a JPEG under 1 MB) and name both halves in the prompt.
- Official art that is white on transparent (for example the Hermes Agent `nous-girl-white.svg`) shows as a blank image to vision. Composite it on a dark fill first, then describe it or use it as a ref.
- Use the character only as the official art or as generated/cut-out derivatives of it. Never hand-redraw it, for example as a pixel sprite, a vector trace or an auto-dither. The user treats a redrawn mascot as a broken brand asset and rejects it harshly.
- New expressions (closed eyes, `><`, `@_@`, squint) come from an image edit of the official sprite, merged back with a hair-safe mask. Never draw eyes in code. Recipe and runtime swap rules: `references/expression-variants.md`.
- **Launch/announcement visual (Kami + a model or vendor logo + OMH)**: rasterize the vendor's official SVG mark to PNG (macOS: `qlmanage -t -s 512 -o <dir> <file>.svg`, output `<file>.svg.png`) and pass three refs in order `kami-avatar.png`, `<vendor-mark>.png`, `omh-logo.png`, each named in the prompt by position ("reference image 2: …"). Layout that reads at a glance: Kami left third presenting, logo large center-right, one headline + one sub-line written "exactly", OMH tile small in a corner, OMH spectrum/indigo night with a faint node graph. `--size 1536x1024 --n 2`, ~40 s. Vision-check the exact text and the mark's shape, then recommend one and attach both.
- **Duo shots with another project's mascot** (e.g. Kami together with the OmO cat "오모냥이"):
  - Take the other mascot from its OFFICIAL mark, i.e. the icon or logo in its repo assets. Check its license first. `vision_analyze` the candidates, because a file named `*-logo.png` can be an unrelated emblem (a rune stone, an app screenshot).
  - Pass both refs: `--ref kami-avatar.png --ref <mascot-icon>.png`. The script joins them left to right. Label them in the prompt as "LEFT REFERENCE = …" and "RIGHT REFERENCE = …".
  - When the mark is flat, ask for it as a small plush chibi whose face stays EXACTLY the logo's line face, in the logo's colors only.
  - Leave the right third empty so the image works as a social header.
  - Run `--size 1536x1024 --quality high --n 2`, which takes about 35 s. Pick one with vision_analyze. Check the brand face and stray text.
