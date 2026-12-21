import cv2, numpy as np, os
S='/tmp/claude-0/s/921603813878/scratchpad'; od=f'{S}/m3'; os.makedirs(od,exist_ok=True)
def tmpl(a,b,y0,y1,x0,x1):
    st=np.stack([cv2.imread(f'{S}/f_raw30b/{n+1:04d}.jpg') for n in range(a,b+1)]).astype(np.float32)
    sd=st.std(0).mean(2); m=np.zeros(sd.shape,np.uint8); band=(sd<14).astype(np.uint8)
    m[y0:y1,x0:x1]=band[y0:y1,x0:x1]
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,lab,stt,_=cv2.connectedComponentsWithStats(m)
    keep=np.zeros_like(m)
    for i in range(1,n):
        if stt[i,4]>40: keep[lab==i]=1
    return cv2.dilate(keep,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))*255
TA=tmpl(624,670,570,670,230,1700); TB=tmpl(677,699,570,680,560,1400)
for T,nm in ((TA,'A'),(TB,'B')):
    ys,xs=np.where(T>0); print(nm,xs.min(),xs.max(),ys.min(),ys.max(),(T>0).mean())
    cv2.imwrite(f'{S}/chk/T{nm}.png',T)
def rect_from(T,ex,ey):
    ys,xs=np.where(T>0); m=np.zeros_like(T); m[max(0,ys.min()-ey):ys.max()+ey,max(0,xs.min()-ex):xs.max()+ex]=255; return m
for n in range(536,702):
    out=np.zeros((1080,1920),np.uint8)
    if 598<=n<=699:
        im=cv2.imread(f'{S}/f_raw30b/{n+1:04d}.jpg')
        if 616<=n<=623:
            w=(im.min(2)>185).astype(np.uint8); w[:540]=0; w[700:]=0
            w[:, :150]=0; w[:,1770:]=0
            ys,xs=np.where(w[575:665]>0); ya,yb=np.where(TA.any(1))[0][[0,-1]]
            if len(xs): out[ya-6:yb+6, max(0,xs.min()-20):xs.max()+20]=255
            if n>=620: out|=TA
        elif 624<=n<=670: out=TA.copy()
        elif 672<=n<=676: out=rect_from(TB,80,22)
        elif 677<=n<=699: out=TB.copy()
        elif n in (598,599):
            out=cv2.imread(f'{S}/c30t_m/{n+1:04d}.png',0)
    else:
        out=cv2.imread(f'{S}/c30t_m/{n+1:04d}.png',0)
    cv2.imwrite(f'{od}/{n+1:04d}.png',out)
