import numpy as np, librosa
y=np.fromfile('a.raw',dtype=np.float32); sr=22050; hop=512
_,bt=librosa.beat.beat_track(y=y,sr=sr,units='time',start_bpm=80)
C=librosa.feature.chroma_cqt(y=y,sr=sr,hop_length=hop)
M=librosa.power_to_db(librosa.feature.melspectrogram(y=y,sr=sr,hop_length=hop,n_mels=64))
F=np.vstack([C*3,(M-M.mean())/M.std()])
fr=lambda t:int(round(t*sr/hop))
def s(a,b,w):
    A=F[:,fr(a):fr(a+w)];B=F[:,fr(b):fr(b+w)]
    A=A-A.mean(1,keepdims=1);B=B-B.mean(1,keepdims=1)
    return float((A*B).sum()/np.sqrt((A*A).sum()*(B*B).sum()))
def best(out,lo,hi):
    i=np.argmin(abs(bt-out)); out=bt[i]; r=[]
    for j,b in enumerate(bt):
        if lo<=b<=hi:
            # after-jump audio should resemble what would have followed; before-jump too
            sc=s(out,b,2.97)+s(out-2.97,b-2.97,2.97)
            r.append((round(sc,3),round(b,2),j-i))
    r.sort(reverse=True); print('out',round(out,2),r[:8])
best(48.41,60,80)
best(47.67,60,80)
best(70.17,72,79)
best(69.4,72,79)
best(40.87,60,80)
