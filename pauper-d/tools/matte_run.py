import sys, numpy as np, cv2, time
from PIL import Image
from rembg import new_session, remove
S='/tmp/claude-0/s/921603813878/scratchpad'
ses=new_session('birefnet-general-lite'); t=time.time()
for f in range(int(sys.argv[1]),int(sys.argv[2])+1):
    im=Image.open(f'{S}/mat/src/{f}.jpg').convert('RGB'); m=np.array(remove(im,session=ses,only_mask=True).convert('L'))
    n,lab,st,_=cv2.connectedComponentsWithStats((m>127).astype(np.uint8))
    if n>1:
        k=1+int(np.argmax(st[1:,cv2.CC_STAT_AREA])); m=np.where(cv2.dilate((lab==k).astype(np.uint8),np.ones((9,9),np.uint8))>0,m,0).astype(np.uint8)
    cv2.imwrite(f'{S}/mat/m/{f}.png',m)
print('done',time.time()-t)
