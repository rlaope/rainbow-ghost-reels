import glob, os, json
from faster_whisper import WhisperModel
B = os.path.dirname(os.path.abspath(__file__))
m = WhisperModel("small", device="cpu", compute_type="int8")
meta = sorted(json.load(open(B + "/meta.json")), key=lambda r: -r["likes"])
out = {}
for r in meta:
    id = r["id"]
    segs, _ = m.transcribe(f"{B}/ana/{id}/audio.wav", language="ko", vad_filter=False, beam_size=1)
    out[id] = [(round(s.start, 1), round(s.end, 1), s.text.strip()) for s in segs]
    print("==", id, r["likes"])
    for s in out[id]:
        print("  ", s)
json.dump(out, open(B + "/lyrics.json", "w"), ensure_ascii=False, indent=1)
