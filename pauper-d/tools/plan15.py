# video-3 plan: out-frame -> src-frame. Audio is one natural stretch (src 1943 -> 2350: it comes in on the pause before "ALL THE FAITHFUL" of chorus k8,
# so the first thing heard is a whole line, not the tail of a word; then the full chorus k9),
# the picture changes between chorus takes at the same phase, so the burnt-in lyric lines stay in sync.
# billboard -> Pauper D with the mic (comes out of the phone) -> fans walking to the stadium -> Golden Gate ride -> Pauper D with the mic
# the fans' shot dissolves into a repeat of itself in the source, so from "ALL THE FAITHFUL" (i=226) the low-angle take of the same walk-up (src 144) plays instead
# Pauper D at the stadium is the closing shot and plays 3 s (i=316..407, its own place in the song); the earlier Pauper D shot is the one in the car (the clip's own picture there)
SEGS = [[0, 1943], [143, 286], [226, 144], [268, 1086], [316, 2259]]
N = 486; T_END = 407 / 30; POP0, POP1 = 83, 143; BEAT0 = 2.44 + 36 / 30
def src(i):
    s = [x for x in SEGS if x[0] <= i][-1]; return min(s[1] + i - s[0], 2348)
