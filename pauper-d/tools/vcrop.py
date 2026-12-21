# pre-bakes caption-free crops of the clip for the vinyl disc (the compositor takes the centre 1.08:1 of these frames)
import cv2, numpy as np, sys, os
S='/tmp/claude-0/s/921603813878/scratchpad'
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def lerp(a,b,x): return a+(b-a)*x
def win_v2(n):
    return (0.0,0.675,0.56)
KY=[(0,0.40),(92,0.40),(120,0.33),(150,0.16),(165,0.07),(176,0.015),(210,0.015)]
_y=np.interp(np.arange(0,211),[k[0] for k in KY],[k[1] for k in KY])
_k=np.exp(-0.5*(np.arange(-12,13)/5.0)**2); _k/=_k.sum()
_y=np.convolve(np.pad(_y,12,mode='edge'),_k,mode='valid')
def win_v3(n):
    cx=lerp(0.60,0.52,ease((n-18)/16))
    y0=float(_y[n]); return (y0,y0+0.6,cx)
which,src,dst,a,b=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
os.makedirs(f'{S}/{dst}',exist_ok=True); win={'v2':win_v2,'v3':win_v3}[which]
for n in range(a,b+1):
    im=cv2.imread(f'{S}/{src}/{n+1:04d}.jpg'); y0,y1,cx=win(n)
    h=(y1-y0)*1080; w=1.08*h; x0=min(max(cx*1920-w/2,0),1920-w)
    M=np.float32([[1166/w,0,377-x0*1166/w],[0,1080/h,-y0*1080*1080/h]])
    out=cv2.warpAffine(im,M,(1920,1080),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    cv2.imwrite(f'{S}/{dst}/{n+1:04d}.jpg',out,[cv2.IMWRITE_JPEG_QUALITY,96])
