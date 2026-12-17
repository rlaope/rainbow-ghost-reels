import json, os, numpy as np, librosa
B = os.path.dirname(os.path.abspath(__file__))
aud = json.load(open(B + "/audio.json"))
NOTES = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
maj = np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88])
mnr = np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
def key_of(ch):
    best=None
    for i in range(12):
        for name,prof in (("maj",maj),("min",mnr)):
            r=np.corrcoef(ch,np.roll(prof,i))[0,1]
            if best is None or r>best[0]: best=(r,NOTES[i]+" "+name,i,name)
    return best
# chord templates (maj/min triads)
T=[]
for i in range(12):
    for q,iv in (("",[0,4,7]),("m",[0,3,7])):
        v=np.zeros(12); v[[(i+k)%12 for k in iv]]=1; T.append((NOTES[i]+q,v/np.linalg.norm(v)))
ROMAN_MAJ={0:"I",2:"ii",4:"iii",5:"IV",7:"V",9:"vi",11:"vii"}
out={}
ids=sorted(aud,key=lambda k:-aud[k]["likes"])[:10]
for id in ids:
    y,sr=librosa.load(f"{B}/ana/{id}/audio.wav",sr=22050)
    h,p=librosa.effects.hpss(y)
    ch=librosa.feature.chroma_cqt(y=h,sr=sr,hop_length=512)
    k=key_of(ch.mean(axis=1))
    bpm=aud[id]["bpm"]; bar=4*60/bpm
    nb=int(len(y)/sr/bar)
    chords=[]
    for b in range(nb):
        s=int(b*bar*sr/512); e=int((b+1)*bar*sr/512)
        for half in (0,1):  # 2 chords per bar
            m=(s+e)//2
            seg=ch[:, s:m] if half==0 else ch[:, m:e]
            v=seg.mean(axis=1); v=v/(np.linalg.norm(v)+1e-9)
            name=max(T,key=lambda t:float(v@t[1]))[0]
            chords.append(name)
    # roman in detected key (major only)
    tonic=k[2]
    def rom(c):
        root=NOTES.index(c.rstrip("m")); d=(root-tonic)%12
        r=ROMAN_MAJ.get(d,"?"+str(d)); return r
    # energy per bar (dB) -> find drop
    rms=librosa.feature.rms(y=y,hop_length=512)[0]
    e_bar=[round(float(20*np.log10(rms[int(b*bar*sr/512):int((b+1)*bar*sr/512)].mean()+1e-6)),1) for b in range(nb)]
    # percussive onsets off-grid (likely SFX / fills)
    tempo,beats=librosa.beat.beat_track(y=p,sr=sr,start_bpm=bpm)
    bt=librosa.frames_to_time(beats,sr=sr)
    on=librosa.onset.onset_detect(y=y,sr=sr,units="time",backtrack=False)
    st=60/bpm/4
    off=[round(float(t),2) for t in on if len(bt) and min(abs(((t-bt[0])/st)-round((t-bt[0])/st)),1)*st>0.04]
    # spectral centroid per bar (brightness)
    cen=librosa.feature.spectral_centroid(y=y,sr=sr,hop_length=512)[0]
    c_bar=[int(cen[int(b*bar*sr/512):int((b+1)*bar*sr/512)].mean()) for b in range(nb)]
    out[id]=dict(likes=aud[id]["likes"],bpm=bpm,key=k[1],key_r=round(float(k[0]),2),
                 chords=" ".join(chords),roman=" ".join(rom(c) for c in chords) if k[3]=="maj" else "",
                 bar_db=e_bar,bar_centroid=c_bar,onsets=len(on),offgrid=len(off),offgrid_t=off[:25])
    print(id,out[id]["likes"],bpm,k[1],round(float(k[0]),2))
    print("  chords:",out[id]["chords"])
    print("  roman :",out[id]["roman"])
    print("  bar dB:",e_bar)
    print("  centr :",c_bar)
    print("  onsets",len(on),"offgrid16th",len(off),off[:20])
json.dump(out,open(B+"/music2.json","w"),ensure_ascii=False,indent=1)
