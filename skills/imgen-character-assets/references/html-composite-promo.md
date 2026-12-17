# HTML composite promo card (official assets, no generation)

Use this when an X or launch image needs Kami plus the OMH brand and you either cannot generate an image or need the shapes to match the official art exactly. You place the official PNGs and SVGs in HTML, draw the diagram in CSS and SVG, and screenshot the page. You never redraw the character.

## Assets (official only)
- **Kami, full body, transparent:** pick a pose that fits the scene. Pasting the same site sprite into every card gets rejected, because it reads as a stock sticker.
  - First choice is a scene-specific generation (SKILL.md procedure).
  - When generation is down, cut a matching pose from the earlier green-screen generations in `workspace/media/imagen/` (`omhv-kami-*`), using the SKILL.md green-screen key. Check the cut on white and on grey for fringe and clipped fingertips.
    - `omhv-kami-absorb_1` (both palms out, focused) suits "pulling the threads". After the key it is 980x1385, and its left-side palm is at about (0.26, 0.48) of the cut's width and height.
    - `omhv-kami-triumph_*` is a raised-fist victory pose.
  - Site sprites: `oh-my-hermes/site/assets/kami-fly.png` (520x735, mid-leap, left palm at about (125, 352)), plus `kami-peek.png` and `kami-full-*.png`.
- **Icon:** `site/assets/omh-logo-pinklight.png` (gradient on pink) reads best on dark backgrounds. The plain `omh-logo.png` is black on white.
- **Wordmark:** `workspace/media/omh/oh-my-hermes-wordmark.png` is the pixel gradient "OH-MY-HERMES" on transparent. **Do not put it on promo images by default.** khope rejected it as overused on every picture (2026-12-06, "개나소나 다 넣으니까 별로"). When the name must appear, set it as clean type that fits the scene (e.g. SF Pro / Geist Bold "oh-my-hermes"). Use the pixel PNG only when he asks for it, at 40px or taller.
- **Palette** (site `index.html`):
  - bg `#0c0a12`, ink `#f4f1f8`
  - violet `#d08cf2`, pink `#f27bb6`, peach `#f4a462`, amber `#f5b76b`, lime `#c9dc6b`
  - Fonts: Geist and Geist Mono (Google Fonts).
- Copy the assets into the work folder next to `card.html` so that `file://` paths resolve.

## Render
```
CH=$(find ~/Library/Caches/ms-playwright/chromium_headless_shell-* -name chrome-headless-shell -type f | head -1)
"$CH" --headless --disable-gpu --hide-scrollbars --allow-file-access-from-files \
  --force-device-scale-factor=2 --window-size=1600,900 --virtual-time-budget=8000 \
  --screenshot=$PWD/vN.png file://$PWD/card.html
```
- **Measuring layout:** have the page JS write element boxes into `document.title`, then read them back with `--dump-dom ... | grep -o '<title>[^<]*'`. Check for collisions in numbers before spending a vision pass.
- **Output:** ship the 2x (3200x1800) render and a 1600x900 LANCZOS copy. Keep `card.html` beside them for edits and delete the iteration renders.

## Layout that passed review (feature card)
- **Text on the image is the headline only (plus a plain-type name if needed, never the pixel wordmark by default).** A subline, a stat line, a caption under a card, or a badge chip all get rejected as useless text. Numbers and explanations go in the post body.
- **Left column:** optionally the icon with plain-type "oh-my-hermes" at the top (no pixel wordmark), then a 3-line ~100px/800 headline with one gradient word.
- **Center-right:** two or three small editor cards (traffic dots, filename, 1-2 lines of real-looking code).
  - Highlight the changed tokens as gradient pills. One struck-through old name with an arrow to the new name is enough to show the change.
  - Show the "correctly untouched" case with dashed grey outlines and no connector. Do not label it.
- **Right:** Kami at about 60-65% of the canvas height, at least 30px inside the edge, with a soft floor glow.

## Spotlight variant ("finds the one real thing": bug hunter, reviewer)
Use when the story is one true hit among look-alikes rather than threads pulled together.
- Generate the pose for the scene (Kami holding a magnifying glass toward the cards) on a flat `#00FF00` background, then cut it with the green-screen key. Find the lens in the cut with a colour mask (for a violet lens: `r>170 & b>170 & g<140 & alpha>200`), and take its mean x/y as fractions of the cut's size. Place the beam from those fractions so it survives layout moves.
- Only the target card is different. Draw every other card with plain grey bars. Dashed "untouched" pills on the other cards read as "also suspicious" and compete with the one hit.
- A brand-gradient bar alone reads as "selected" or "success". Tint it toward coral/red (`#f27bb6 → #ff5a78`) and add a red wavy underline. Draw the wave as ONE continuous SVG path in a data-URI background (`::after{background:url("data:image/svg+xml;utf8,<svg ... width='16' height='8'><path d='M0 4 Q4 0 8 4 T16 4' stroke='%23ff4d6d' .../></svg>") 0 0/16px 8px repeat-x}`). A repeating radial-gradient makes separate hooks that read as beads or stray glyphs, not a lint squiggle.
- End the beam ON the token with a soft spotlight ellipse, at about 0.4-0.55 opacity near the lens. A cone that stops at the card's edge leaves a gap and reads as pointing at the card; below about 0.3 opacity it vanishes at feed size. Put the beam SVG at the cards' z-index so it lies over the card.

## No-character variant (magnifier over a code wall)
Use when khope drops Kami from the image. Kami is not a required part of a feature card.
- Background: a wall of ~27 rows of grey pill bars (seeded pseudo-random widths and indents, so re-renders are stable), with the edges faded by a radial `mask-image`.
- Lens: a circle with `overflow:hidden` holding a second copy of the same wall, scaled about 2x and translated so the bug token sits at the lens centre. Give the copy inside brighter bar colours. The bug styling exists ONLY in the copy inside the lens: the magnifier reveals what the plain wall hides.
- Ring: gradient stroke (violet → pink → peach) plus a blurred glow. Handle: a 40px round-cap line at 45°, in a mid-violet gradient (`#8a5fb0 → #3a2650`) with a thin white highlight stripe. A near-black handle disappears on the dark background, and the object then reads as a portal, not a magnifier.
- Give every SVG blur filter a padded region (`<filter x="-50%" y="-50%" width="200%" height="200%">`). The default region clips the glow with hard straight edges around the handle.
- Vision check: zoom with a `region` crop on the handle end and the ring edge. The full-frame pass misses faint clipping, and it also mistakes background bars passing beside the ring for leaked lens content.

## Connector threads (most iterations went here)
- **Compute the paths in JS** from `getBoundingClientRect()` of the tokens, the cards and the Kami img. Hard-coded coordinates drift every time the layout moves.
- **Start at the card's right edge**, on the token's row (`[card.right+1, token.midY]`).
  - Do not start at the token's own edge or bottom: the line then strikes through the code after it, or runs through the card body.
  - Set the cards to `z-index:2` and the thread SVG to `z-index:1`, so any part that does cross hides behind the card.
- **Merge before the hand.** All strands meet at one merge point left of Kami, clear of the hair spikes. A separate SVG layer above Kami (`z-index:4`) then draws ONE line from the merge point into the palm, with a blurred glow dot there.
  - Strands that end separately at the fingertips read as "lines stopping in mid-air".
  - Routing strands past the hair reads as hair strands.
- **Keep strands apart.** Give each strand its own entry curve and do not let one pass over another's anchor dot, because crossings read as a tangle.

## Verify
- After every render, run vision_analyze as a designer critique ordered by severity, and have it read all text exactly.
- Ask specifically about four things:
  - threads over code text
  - threads crossing the hair or face
  - labels covering filenames
  - edge cropping
- Stop when it reports no blockers. Vision "post as-is: yes" is a check on layout, not on taste: it approved a card that still had extra text lines and a generic sprite. So check the card against the text-only-headline rule and the scene-pose rule yourself before sending.
- In the reply, state that the image is a composite of official assets, not a generation.
