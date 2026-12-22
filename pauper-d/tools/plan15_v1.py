# video-3 plan: out-frame -> src-frame. Audio is one natural stretch (src 1979 -> 2350, chorus k8 from "THEM SUPPORT THE FRANCHISE" + full chorus k9),
# the picture changes between chorus takes at the same phase, so the burnt-in lyric lines stay in sync.
# billboard -> Pauper D with the mic (comes out of the phone) -> fans walking to the stadium -> Golden Gate ride -> Pauper D with the mic
SEGS = [[0, 1979], [47, 2252], [107, 286], [225, 1079], [332, 2311]]
N = 450; T_END = 371 / 30; POP0, POP1 = 47, 107; BEAT0 = 2.44
def src(i):
    s = [x for x in SEGS if x[0] <= i][-1]; return min(s[1] + i - s[0], 2348)
