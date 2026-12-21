import cv2, numpy as np, os, sys
S='/tmp/claude-0/s/921603813878/scratchpad'; od=f'{S}/c5'; os.makedirs(od,exist_ok=True)
rd=lambda d,n: cv2.imread(f'{S}/{d}/{n+1:04d}.jpg')
mk=lambda n: cv2.imread(f'{S}/m3/{n+1:04d}.png',0)
orb=cv2.ORB_create(6000); bf=cv2.BFMatcher(cv2.NORM_HAMMING,crossCheck=True)
def tanm(x):
    b,g,r=[x[...,i].astype(int) for i in range(3)]
    return (r>130)&(g>95)&(b<150)&(r-g>15)&(r-b>50)
def paste(base,fill,m,s=3):
    a=np.maximum(cv2.GaussianBlur((m>0).astype(np.float32),(0,0),s),(m>0))[...,None]
    return (fill*a+base*(1-a)).astype(np.uint8)
frames=[int(v) for v in sys.argv[1].split(',')] if len(sys.argv)>1 else range(598,700)
for n in frames:
    raw=rd('f_raw30b',n); m=mk(n); out=rd('c3',n)
    if m is None or not m.any(): cv2.imwrite(f'{od}/{n+1:04d}.jpg',out,[cv2.IMWRITE_JPEG_QUALITY,96]); continue
    mb=m>0
    # 1) real background from a clean frame of the same shot, homography-aligned
    s=671 if n!=671 else None
    if s is not None:
        src=rd('f_raw30b',s)
        ex=cv2.dilate(m,np.ones((25,25),np.uint8)); fm=(ex==0).astype(np.uint8)*255
        k1,d1=orb.detectAndCompute(cv2.cvtColor(src,cv2.COLOR_BGR2GRAY),None)
        k2,d2=orb.detectAndCompute(cv2.cvtColor(raw,cv2.COLOR_BGR2GRAY),fm)
        mt=bf.match(d1,d2)
        p1=np.float32([k1[x.queryIdx].pt for x in mt]); p2=np.float32([k2[x.trainIdx].pt for x in mt])
        Hm,inl=cv2.findHomography(p1,p2,cv2.RANSAC,3.0)
        W=cv2.warpPerspective(src,Hm,(1920,1080),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        # column agreement in a ring above/below the mask
        ys,xs=np.where(mb); y0,y1=ys.min(),ys.max()
        ring=np.zeros_like(mb); ring[max(0,y0-22):y0-4]=True; ring[y1+4:y1+22]=True
        d=np.abs(W.astype(int)-raw.astype(int)).mean(2)*ring
        cnt=np.maximum(ring.sum(0),1); cd=d.sum(0)/cnt
        cd=cv2.blur(cd.reshape(1,-1).astype(np.float32),(41,1)).ravel()
        ok=cd<22
        # shrink agreeing runs a bit away from the player edge
        ok=cv2.erode(ok.astype(np.uint8).reshape(1,-1),np.ones((1,25),np.uint8)).ravel()>0
        sel=(mb&ok[None,:]).astype(np.uint8)*255
        out=paste(out,W,sel,4)
    # 2) player's pants: smooth fill from surrounding tan (no blotches)
    ti=cv2.inpaint(tanm(raw).astype(np.uint8)*255*(~mb),m,7,cv2.INPAINT_TELEA)
    te=cv2.inpaint(raw,m,7,cv2.INPAINT_TELEA)
    ps=((ti>140)&mb).astype(np.uint8)*255
    if s is not None: ps[:, ok]=0
    # keep pants fill only on the player's own column run (largest tan run), not on the stands
    col=(ps>0).sum(0); nz=np.where(col>0)[0]
    if len(nz):
        runs=np.split(nz,np.where(np.diff(nz)>12)[0]+1); best=max(runs,key=lambda r: col[r].sum())
        keep=np.zeros(1920,bool); keep[best.min():best.max()+1]=True; ps[:, ~keep]=0
    out=paste(out,cv2.GaussianBlur(te,(0,0),1.0),ps,2)
    cv2.imwrite(f'{od}/{n+1:04d}.jpg',out,[cv2.IMWRITE_JPEG_QUALITY,96])
print('ok')
