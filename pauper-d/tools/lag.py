import numpy as np, librosa, sys
y=np.fromfile('a.raw',dtype=np.float32); sr=22050; hop=64
env=librosa.onset.onset_strength(y=y,sr=sr,hop_length=hop)
R=sr/hop
def refine(out,L,w=4.0,span=0.08):
    a=env[int((out-w)*R):int((out+w)*R)]
    best=None
    for d in np.arange(-span,span,1/R):
        s=int(round((out+L+d-w)*R)); b=env[s:s+len(a)]
        c=np.corrcoef(a,b)[0,1]
        if best is None or c>best[0]: best=(c,L+d)
    return best
for out,L in [(32.967,-22.5),(13.60,22.5),(48.41,22.5),(71.55,-7.5),(67.53,7.5)]:
    c,l=refine(out,L); print(out,L,'->',round(l,4),'corr',round(c,3))
