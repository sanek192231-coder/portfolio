# video-2 plan: out-frame -> src-frame map. Six long shots, no quick flashes:
# stands "FAITHFUL" -> car in the stadium -> billboard -> Pauper D with the trophy -> fans walking to the stadium -> Pauper D with the mic.
# Takes of the chorus are multiples of 225 frames apart, so the picture changes at the same phase r. Audio: src 930->1449 continuous, then the outro from 2462.
B=83; P=53
def K(k,r): return B+225*k+r
SEGS=[[0,K(4,0)-P],[P+61,K(8,61)],[P+231,K(1,6)],[P+225+144,K(9,144)]]
N=600; T_END=512/30
def src(i):
    s=[x for x in SEGS if x[0]<=i][-1]; return min(s[1]+i-s[0], 2348)   # after the last lyric the picture holds under the end card
