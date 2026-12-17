# Expression variants (closed eyes, >_<, @_@, squint, blush) on existing character art

Use this when an interactive mascot needs a few expressions over the official art, for example a grab-and-pull section with ouch, dizzy and recovering faces.

## Rule: regenerate the face with an image edit; never draw eyes yourself
- Never draw eyes in code: no PIL or canvas `><`, spirals, lid arcs or `^^` over the painted eyes. Erasing the iris first does not help either. The leftover lash band reads as an eye inside an eye or a blank hollow eye, and the user rejects it harshly. Hand-drawn closed eyes never scored above 4/10.
- What works is an image edit with the original sprite as `--ref`. Prompt: "Keep EVERYTHING identical (pose, hands, hair, coat, framing, size, white bg, style). Change ONLY the eyes and mouth: ...". Run `--n 2` for each expression and pick the best with vision. The picks scored 8.5–9/10.
- This is paid generation. Use it when the user asks for real expression eyes. Mouth, blush and sweat changes alone read too weak for pain or dizzy.

## Procedure
1. **Prepare the reference.** Put the transparent sprite on a 1024×1024 white canvas, scaled to about 900 px and centered. Record the offset and scale.
2. **Generate.** Run `imgen.sh --ref <that png> --n 2 --size 1024x1024` for each expression. Each image takes about 40 s; run the expressions in parallel in the background.
   - Also generate an in-between face: half-lidded, relieved. It is the bridge from a closed-eye face back to the open-eye base.
3. **Map back to sprite space.** Crop the same offset box and resize it to the sprite size. Check alignment: the mean absolute difference outside the face box should be about 3, which means no shift is needed.
4. **Build a full-sprite frame from the base and the generated art.**
   - Start from the base sprite.
   - Blend in the generated pixels only inside a mask: both eye ellipses plus a band over the cheeks and mouth, feathered about 1.6 px.
   - Inside the eye ellipses, always take the generated pixels. Otherwise an original open eye survives under the new one.
   - Outside the eyes, zero the weight wherever the base pixel is dark (mean < 80). That is hair, and the image edit redraws bang strands slightly differently.
   - Save the result as `<sprite>-<mood>.png` with the base alpha.
5. **Prove the hair is untouched.** Count the pixels that differ by more than 60 outside the face box. That count must be 0.
6. **Match the tone.** Compare the mean of the skin pixels and of the dark pixels with the base, and apply the gain and offset to the frame. The difference is usually under 1%, but an unmatched frame flashes on swap.
7. **Verify on the live page.** Run vision on both eyes of every frame, and on a 4-tile strip (base and each mood) with the question "is the hair identical in every tile?"

## Swapping frames at runtime
- **Do not cross-fade between an open-eye frame and a closed-eye frame.** Mid-fade both eye sets show at half opacity, which reads as double eyes. Cut to the new frame instantly.
- Cross-fade only between frames whose eyes are both open, for example squint → base or mouth-only patches.
- **Leave a wince or dizzy face through the squint frame.** Show it for about 260 ms, then fade to the base. A direct cut from `><` to wide open eyes reads as a glitch.
- Paint the active frame into the mesh texture so the expression stretches together with the cheek.

## Pitfalls
- Do not feed a face-box patch from the generated art straight into the page. Its edges change hair line weight and tone, and vision calls it a seam. Build full-sprite frames masked as in step 4.
- The "skip pixels where the original is dark" rule must exclude the eye ellipses. Otherwise the dark iris counts as hair and the original open eye is kept.
- Cutouts from white-background art leave a light dotted fringe on hair edges. Contract the alpha by 1 px outside the skin zones and re-ink the edge.
- The speech bubble must follow the same mood state as the face: one `want` line and one ticker. Otherwise it lags, for example "can i help?" under a wince.
