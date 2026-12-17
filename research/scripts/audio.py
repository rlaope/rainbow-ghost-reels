import glob, os, json
import numpy as np, librosa
B = os.path.dirname(os.path.abspath(__file__))
meta = {m["id"]: m for m in json.load(open(B + "/meta.json"))}
out = {}
chromas = {}
for d in sorted(glob.glob(B + "/ana/*/")):
    id = os.path.basename(d.rstrip("/"))
    y, sr = librosa.load(d + "audio.wav", sr=22050, mono=True)
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
    bt = librosa.frames_to_time(beats, sr=sr)
    rms = librosa.feature.rms(y=y, hop_length=1102)[0]  # ~50ms
    t_rms = np.arange(len(rms)) * 1102 / sr
    db = 20 * np.log10(rms + 1e-6)
    first_sound = float(t_rms[np.argmax(db > db.max() - 30)])
    # 보컬 비중 추정: harmonic vs percussive
    h, p = librosa.effects.hpss(y)
    hp = float(np.sum(h ** 2) / (np.sum(p ** 2) + 1e-9))
    cuts = []
    cf = d + "cuts.txt"
    if os.path.exists(cf):
        for line in open(cf):
            if "pts_time" in line:
                cuts.append(round(float(line.split("pts_time:")[1].split()[0]), 2))
    # 컷이 비트에 얼마나 붙는지 (가장 가까운 비트까지 거리)
    near = [round(float(np.min(np.abs(bt - c))), 3) for c in cuts] if len(bt) else []
    ch = librosa.feature.chroma_cqt(y=y[: sr * 15], sr=sr)
    chromas[id] = ch.mean(axis=1)
    out[id] = dict(likes=meta[id]["likes"], dur=meta[id]["dur"], bpm=round(float(np.atleast_1d(tempo)[0]), 1),
                   first_sound=round(first_sound, 2), hp_ratio=round(hp, 2), ncuts=len(cuts), cuts=cuts,
                   cut_to_beat=near, cut_on_beat_frac=round(sum(1 for n in near if n < 0.08) / len(near), 2) if near else None)
# 곡 유사도(chroma 평균 코사인)
ids = list(chromas)
M = np.array([chromas[i] / np.linalg.norm(chromas[i]) for i in ids])
S = M @ M.T
for i, a in enumerate(ids):
    sims = sorted([(round(float(S[i, j]), 3), ids[j]) for j in range(len(ids)) if j != i], reverse=True)[:3]
    out[a]["most_similar"] = sims
json.dump(out, open(B + "/audio.json", "w"), ensure_ascii=False, indent=1)
for k, v in sorted(out.items(), key=lambda kv: -kv[1]["likes"]):
    print(k, v["likes"], v["dur"], "bpm", v["bpm"], "first", v["first_sound"], "hp", v["hp_ratio"], "cuts", v["ncuts"], "onbeat", v["cut_on_beat_frac"], "sim", v["most_similar"][0])
