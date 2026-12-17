# Music, rhythm, harmony and SFX for mulgaebal-style reels

Two sources: (1) the 20 @mulgaebal reels, measured on 2026-12-17 (`scripts/music_measure.py`, librosa); (2) published research and short-form sound-design practice (links at the end).
Chord and melody numbers are estimates. Chords come from chroma template matching on the full mix, two chords per bar; the melody comes from pYIN on the harmonic part of the mix. Use them to see the overall pattern, not as a transcription.

## What the reels measure

**Tempo**
- 11 of 20 reels track at 152 BPM. The slow ones are 76 BPM (2 reels) and 78.3 BPM (1 reel), which is the same pulse in half time. 117.5, 112, 136 and 143.6 appear once or twice.
- Rule: write the hook at about 150 BPM. Run the emotional setup (insomnia, crying, shame) in half time at about 75 BPM, then switch to double time on the drop. The tempo stays the same and only the feel doubles, so the drop lands harder.

**Key and harmony**
- 8 of the 10 most-liked reels are in a major key (D, C, E♭, G, A♭). The other two are minor, and one of them is the paid collab.
- The progressions stay diatonic and loop:
  - DhA0LimBEUv (3,129 likes) opens with I–vi–IV–V, the 50s or "doo-wop" loop.
  - DhBjlJ_Sp87 (3,457) uses I–IV–vi–iii–V.
  - DhArfKQSl70 (6,420) moves through I–V–vi–IV–I–V.
  - DhAtzA7yYke (2,656, the bedtime ballad at 112 BPM) uses vi–iii–I–IV–V.
- No borrowed chords, no modulation. The ear always knows where home is, which is what makes it satisfying. When a reel needs a sad beat, it lingers on vi (the relative minor) instead of changing key.
- For a wistful kawaii lift, the royal road IV–V–iii–vi ("koakuma" progression) is the J-pop/anime standard. Use it only under the shy or sad setup, then resolve to I on the laugh. The setup never resolves and the laugh does, so the harmony carries the shy→laugh joke.

**Energy curve (dB per bar)**
- Intro bars sit 4-8 dB below the drop (DhArfKQSl70: −23.8 → −14.9 dB from bar 1 to bar 7).
- Several reels cut almost everything for one bar just before the drop (DhA0LimBEUv bars 3-4: −30.6, −42.3 dB; DhAZE2fBowW bar 5: −39.4 dB). This "stop time" bar is where the gag or the "!!!" beat sits, and the drop hits after it.
- Brightness jumps with the drop. Spectral centroid in DhArfKQSl70 goes from 1,003 Hz to 2,141 Hz: the intro is muffled (low-passed or a music box), and the drop opens up to full range.

**Melody**
- Range is about an octave plus a fifth (G3-D5).
- 69-77% of melodic moves are steps of 2 semitones or less, and 9-15% are leaps of a 4th or more.
- That matches the earworm study (Jakubowski et al. 2017): a common up-then-down contour with a few distinctive leaps or repeated notes, at a fast tempo.
- Rule: build the hook phrase from steps, put one leap of a 5th or 6th on the key word, and repeat that word (the "뭔이름이냐 / 넌너다" pattern).

**Groove density**
- In the drop there are 1.5-2.5 percussive onsets per beat, which works out to an 8th-note groove with 16th-note fills.
- The kick hits on every beat (four on the floor), with a clap or snare on beats 2 and 4. Bouncy is enough. Dense trap hi-hats are not part of the style.

## Rules to apply

1. Hook at 150-152 BPM in a major key on a diatonic 4-chord loop (I–vi–IV–V or I–IV–vi–V). Setup in half time (75 BPM feel), muffled and on a music box or celesta.
2. One silent or near-silent "stop" beat (½-1 bar) right before the drop. Put the visual gag there (the "!!!", "딩동!", eyes opening).
3. Drop = kick on 1 + a full-range synth or brass stab + a crash. Open the low-pass at the same time, so the brightness jumps.
4. Melody: mostly steps, one big leap on the lyric's key word, the key word repeated 2-3 times. The lyric hook is the series' running joke.
5. Shy or sad setup: IV–V–iii–vi with no resolution. The laugh: V→I resolution on the exact frame the ^^ eyes appear.
6. Mix: master to about −14 LUFS integrated with a true peak of −1 dBTP. The kick and the voice or lead sit in front, and SFX go 3-6 dB under the lead.

## SFX: place, don't pile

- Put the transient of each sound effect on the exact frame where the picture changes (cut, caption pop, impact, expression flip). Test it 1-2 frames earlier or later before committing.
- Fewer is stronger. Leave gaps between major cues. A hit on every beat stops registering as a signal.
- Save the biggest hit for the hook, the punchline or the reveal.
- In the reels, SFX sit inside the song (bells, whistles, claps on the grid), so they add to the groove instead of fighting it. Quantize cartoon SFX to the 16th-note grid unless they mark a cut.

### Cue map for a mouthless mascot (all synthesizable in numpy)

| visual beat | sound | build |
|---|---|---|
| blush rises (shy) | soft rising "뿅" | sine sweep 600→1400 Hz, 120 ms, gentle attack |
| /// hatch lines pop | two tiny "띠링" glints | 2 glockenspiel partials (2.7 kHz + 4.1 kHz), 80 ms decay |
| hands cover eyes | soft cloth "폭" | low-passed noise burst, 60 ms |
| peek | pluck "삐꼼" | short pizzicato on the 5th of the chord |
| sweat drop | water "또르륵" | sine blip 1.8 kHz→600 Hz pitch drop, 90 ms, two repeats |
| tears falling | "똑, 똑" droplets on 8th notes | resonant sine plink 900-1300 Hz, random ±1 semitone |
| sob pulses | descending slide whistle | sine glide down a 5th over 1 beat with vibrato |
| laugh it off (^^ eyes) | "까르르" giggle chirps + V→I | 5-7 fast ascending sine chirps (16ths) |
| sparkles | glockenspiel shimmer | arpeggio of the I chord up two octaves, 32nd notes |
| drop | riser → crash + kick | white-noise riser 1 bar, high-pass sweep, reverse cymbal into beat 1 |
| caption pop | soft "톡" | 30 ms click at 2 kHz + short sine body |
| hard cut | short whoosh | band-passed noise, 150 ms, only on cuts that change place |
| end "0명" | rimshot or "땡" stinger | snare + high bell on the downbeat where the caption lands |

## Sources

- Jakubowski, K., Finkel, S., Stewart, L., & Müllensiefen, D. (2017). Dissecting an earworm. *Psychology of Aesthetics, Creativity, and the Arts*, 11(2), 122–135. https://doi.org/10.1037/aca0000090 (APA press summary: https://www.apa.org/news/press/releases/2016/11/earworms)
- Royal road progression (王道進行, koakuma chord progression): https://en.wikipedia.org/wiki/Royal_road_progression
- SFX timing for shorts ("put the main transient on the frame where the audience sees the change", "timing matters more than quantity"): https://sfxvault.com/video-editing-sound-effects/
