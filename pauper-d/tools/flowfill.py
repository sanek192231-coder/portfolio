import cv2, numpy as np, sys, os
S='/tmp/claude-0/s/921603813878/scratchpad'; od=S+'/'+os.environ.get('OUT','cF'); os.makedirs(od,exist_ok=True)
raw=lambda n: cv2.imread(f'{S}/f_raw33b/{n+1:04d}.jpg')
FD=os.environ.get('FLOWDIR','flow1'); NF=int(os.environ.get('NF','165'))
fl=lambda j: cv2.imread(f'{S}/{FD}/{j+1:04d}.png')
mk=lambda n: cv2.imread(f'{S}/m3/{n+1:04d}.png',0)
orb=cv2.ORB_create(4000); bf=cv2.BFMatcher(cv2.NORM_HAMMING,crossCheck=True)
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
g=lambda x: cv2.cvtColor(x,cv2.COLOR_BGR2GRAY)
def aff(a,b,ex):
    k1,d1=orb.detectAndCompute(g(a),None); k2,d2=orb.detectAndCompute(g(b),ex)
    mt=bf.match(d1,d2)
    p1=np.float32([k1[x.queryIdx].pt for x in mt]); p2=np.float32([k2[x.trainIdx].pt for x in mt])
    M,inl=cv2.estimateAffinePartial2D(p1,p2,method=cv2.RANSAC,ransacReprojThreshold=2.0)
    return M
def ident(M): return abs(np.hypot(M[0,0],M[0,1])-1)<0.0012 and abs(M[0,2])<0.8 and abs(M[1,2])<0.8
def exmask(n):
    m=mk(n)
    if m is None: m=np.zeros((1080,1920),np.uint8)
    return (cv2.dilate(m,np.ones((31,31),np.uint8))==0).astype(np.uint8)*255
cache={}
def match(n):
    # index of the Flow frame that shows the same moment as original frame n, or None (frame dropped by Flow)
    if n in cache: return cache[n]
    i=n-536; r=raw(n); ex=exmask(n); res=None
    for j in (i,i-1,i+1):
        if 0<=j<NF and ident(aff(fl(j),r,ex)): res=j; break
    cache[n]=res; return res
yy,xx=np.mgrid[0:1080,0:1920].astype(np.float32)
def warp(img,f,t): return cv2.remap(img,xx-t*f[...,0],yy-t*f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def source(n):
    j=match(n)
    if j is not None: return fl(j),'m%d'%(j-(n-536))
    ja=match(n-1); jb=match(n+1)
    if ja is None or jb is None:
        j=ja if ja is not None else jb
        if j is None: j=n-536
        return fl(j),'near'
    A=fl(ja); B=fl(jb)
    fAB=dis.calc(g(A),g(B),None); fBA=dis.calc(g(B),g(A),None)
    mA=warp(A,fAB,0.5); mB=warp(B,fBA,0.5)
    return ((mA.astype(np.float32)+mB)/2).astype(np.uint8),'interp'
def tanm(x):
    b,g_,r_=[x[...,i].astype(int) for i in range(3)]
    return (r_>130)&(g_>95)&(b<150)&(r_-g_>15)&(r_-b>50)
def paste(base,fill,m,s=3):
    a=np.maximum(cv2.GaussianBlur((m>0).astype(np.float32),(0,0),s),(m>0))[...,None]
    return (fill*a+base*(1-a)).astype(np.uint8)
frames=[int(v) for v in sys.argv[1].split(',')] if len(sys.argv)>1 else range(598,701)
for n in frames:
    r=raw(n); m=mk(n)
    if m is None or not m.any():
        cv2.imwrite(f'{od}/{n+1:04d}.jpg',r,[cv2.IMWRITE_JPEG_QUALITY,97]); print(n,'nomask'); continue
    src,how=source(n)
    M=aff(src,r,exmask(n))
    W=cv2.warpAffine(src,M,(1920,1080),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    md=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    ring=(cv2.dilate(md,np.ones((41,41),np.uint8))>0)&(md==0)
    # membrane colour correction: the difference original-Flow measured around the hole is spread into the hole,
    # separately for the pants colour and for everything else, so the fill takes the tones of the original frame
    Wf=W.astype(np.float32); rf=r.astype(np.float32); D=rf-Wf
    tW=tanm(W); tR=tanm(r)
    out_ok=(md==0)&(np.abs(D).max(2)<70)
    def spread(valid,sg):
        v=valid.astype(np.float32)
        num=cv2.GaussianBlur(D*v[...,None],(0,0),sg); den=cv2.GaussianBlur(v,(0,0),sg)
        return num/np.maximum(den,1e-4)[...,None], den
    Dt,wt=spread(out_ok&tW&tR,10); Do,wo=spread(out_ok&~tW&~tR,10)
    Dg,wg=spread(out_ok,25)
    Dsel=np.where((tW&(wt>0.02))[...,None],Dt,np.where((~tW&(wo>0.02))[...,None],Do,Dg))
    Dsel=cv2.GaussianBlur(Dsel,(0,0),1.5)
    off=np.median(D[ring],axis=0)
    W=np.clip(Wf+Dsel,0,255).astype(np.uint8)
    out=paste(r,W,md,4)
    cv2.imwrite(f'{od}/{n+1:04d}.jpg',out,[cv2.IMWRITE_JPEG_QUALITY,97])
    print(n,how,np.round(off,1),round(float(np.abs(W.astype(int)-r.astype(int)).mean(2)[ring].mean()),1),flush=True)
