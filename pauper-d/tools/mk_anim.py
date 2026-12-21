import cv2, numpy as np
S='/tmp/claude-0/s/921603813878/scratchpad'
cols=np.array([[249,249,249],[48,54,165],[26,31,156]],np.float32)
for n in list(range(616,624))+list(range(672,677)):
    im=cv2.imread(f'{S}/f_raw30b/{n+1:04d}.jpg').astype(np.float32)
    g=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
    sd=np.sqrt(np.maximum(cv2.blur(g*g,(5,5))-cv2.blur(g,(5,5))**2,0))
    near=np.zeros(g.shape,bool)
    for c in cols: near|=np.abs(im-c).max(2)<38
    cand=(near&(sd<22)).astype(np.uint8); cand[:540]=0; cand[705:]=0; cand[:, :140]=0; cand[:,1780:]=0
    cand=cv2.morphologyEx(cand,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    k,lab,st,_=cv2.connectedComponentsWithStats(cand); keep=np.zeros_like(cand)
    for i in range(1,k):
        if st[i,4]>25: keep[lab==i]=1
    m=cv2.dilate(keep,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(33,33)))*255
    if n<=623:
        w2=(im.min(2)>215).astype(np.uint8); w2[:560]=0; w2[690:]=0
        m|=cv2.dilate(w2,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21)))*255
    old=cv2.dilate(cv2.imread(f'{S}/m3_bak/{n+1:04d}.png',0),np.ones((21,21),np.uint8)); m=m&old   # stay inside the old caption rect
    cv2.imwrite(f'{S}/m3/{n+1:04d}.png',m)
print('ok')
