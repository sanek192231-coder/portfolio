# video-2 plan: out-frame -> src-frame map. Opens 3 beats before the chorus on the stadium "FAITHFUL" shot,
# then switches between chorus takes at the same phase r (takes are multiples of 225 frames apart). Audio: src 941->1449 continuous, then 2462->.
B=83; P=42
def K(k,r): return B+225*k+r
SEGS=[[0,K(4,0)-P]]+[[o+P,s] for o,s in [[61,K(1,61)],[93,K(8,93)],[231,K(5,6)],[321,K(4,96)],[377,K(5,152)],[428,K(9,203)],[466,2462]]]
N=600
def src(i):
    s=[x for x in SEGS if x[0]<=i][-1]; return s[1]+i-s[0]
