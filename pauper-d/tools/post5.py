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
frames=[int(v) for v in sys.argv[1].split(',')] if len(sys.argv)>1 else range(598,701)
for n in frames:
    raw=rd('f_raw30b',n); m=mk(n); out=rd('c3',n)
    if m is None or not m.any(): cv2.imwrite(f'{od}/{n+1:04d}.jpg',out,[cv2.IMWRITE_JPEG_QUALITY,96]); continue
    mb=m>0
    anim=(616<=n<=623) or (672<=n<=676)
    mr=cv2.imread(f'{S}/m3_bak/{n+1:04d}.png',0)>0 if anim else mb
    # 1) real background from clean frames of the same shot (671 and 615), homography-aligned
    s=671 if n!=671 else None
    ok=np.zeros(1920,bool)
    if s is not None:
        ex=cv2.dilate((mr|mb).astype(np.uint8)*255,np.ones((25,25),np.uint8)); fm=(ex==0).astype(np.uint8)*255
        k2,d2=orb.detectAndCompute(cv2.cvtColor(raw,cv2.COLOR_BGR2GRAY),fm)
        ys,xs=np.where(mr); y0,y1=ys.min(),ys.max()
        ring=np.zeros_like(mb); ring[max(0,y0-22):y0-4]=True; ring[y1+4:y1+22]=True
        cnt=np.maximum(ring.sum(0),1)
        def warp(si):
            src=rd('f_raw30b',si)
            k1,d1=orb.detectAndCompute(cv2.cvtColor(src,cv2.COLOR_BGR2GRAY),None)
            mt=bf.match(d1,d2)
            p1=np.float32([k1[x.queryIdx].pt for x in mt]); p2=np.float32([k2[x.trainIdx].pt for x in mt])
            Hm,inl=cv2.findHomography(p1,p2,cv2.RANSAC,3.0)
            W=cv2.warpPerspective(src,Hm,(1920,1080),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
            d=np.abs(W.astype(int)-raw.astype(int)).mean(2)*ring
            cd=cv2.blur((d.sum(0)/cnt).reshape(1,-1).astype(np.float32),(41,1)).ravel()
            o=cv2.erode((cd<22).astype(np.uint8).reshape(1,-1),np.ones((1,25),np.uint8)).ravel()>0
            return W,o
        W,ok=warp(671)
        if n!=615:
            W2,ok2=warp(615)
            # where the two clean sources disagree (a hand / trail in one of them) take the one closer to the neutral fill
            lam=cv2.GaussianBlur(out,(0,0),3).astype(int)
            d1=np.abs(cv2.GaussianBlur(W,(0,0),3).astype(int)-lam).mean(2); dd2=np.abs(cv2.GaussianBlur(W2,(0,0),3).astype(int)-lam).mean(2)
            dis=np.abs(cv2.GaussianBlur(W,(0,0),2).astype(int)-cv2.GaussianBlur(W2,(0,0),2).astype(int)).mean(2)
            use2=cv2.dilate(((dis>30)&(dd2<d1)&ok2[None,:]).astype(np.uint8),np.ones((15,15),np.uint8))>0
            use2&=ok2[None,:]
            a2=cv2.GaussianBlur(use2.astype(np.float32),(0,0),3)[...,None]
            W=(W2*a2+W*(1-a2)).astype(np.uint8)
        sel=((mr|mb)&ok[None,:]).astype(np.uint8)*255
        out=paste(out,W,sel,4)
    # 2) player's pants: flat fill with the pants colour only (dark seams are not dragged into the hole)
    tm=tanm(raw)&~mb
    ti=cv2.inpaint(tm.astype(np.uint8)*255,m,7,cv2.INPAINT_TELEA)
    ps=((ti>128)&mb).astype(np.uint8)*255
    if s is not None: ps[:, ok]=0
    col=(ps>0).sum(0); nz=np.where(col>0)[0]
    if len(nz):
        runs=np.split(nz,np.where(np.diff(nz)>12)[0]+1); best=max(runs,key=lambda r: col[r].sum())
        keep=np.zeros(1920,bool); keep[best.min():best.max()+1]=True; ps[:, ~keep]=0
        ring=cv2.dilate(ps,np.ones((41,41),np.uint8))>0
        tp=raw[ring&tm]
        if len(tp)>50:
            med=np.median(tp,0)
            base=raw.copy(); nt=ring&~tm; base[nt]=med.astype(np.uint8)
            te=cv2.inpaint(base,cv2.dilate(m,np.ones((5,5),np.uint8)),9,cv2.INPAINT_TELEA)
            te=cv2.GaussianBlur(te,(0,0),2.5)
            out=paste(out,te,ps,2.5)
    cv2.imwrite(f'{od}/{n+1:04d}.jpg',out,[cv2.IMWRITE_JPEG_QUALITY,96])
print('ok')
