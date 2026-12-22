import cv2, numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S='/tmp/claude-0/s/921603813878/scratchpad'
F=lambda n,s: ImageFont.truetype(f'{S}/fonts2/{n}',s)
ANTON='Anton-Regular.ttf'; BEBAS='BebasNeue-Regular.ttf'; ARCH='ArchivoBlack-Regular.ttf'
RED=(196,30,36); GOLD=(250,196,40); GREEN=(0,146,70); CREAM=(246,238,216); INK=(20,15,12)
W,H=1080,1920
def fr(t): return Image.open(f'{S}/sf/s_{t}.jpg').convert('RGB')
def win(im,w): return im.crop((192,0,1728,1080)).resize((w,int(w*1080/1536)),Image.LANCZOS)   # centre 80% keeps the lyric line whole
LOGO=Image.open(f'{S}/pauper-logo.png').convert('RGB')
def logo(d):
    im=LOGO.resize((d,d),Image.LANCZOS); m=Image.new('L',(d,d),0); ImageDraw.Draw(m).ellipse((0,0,d-1,d-1),fill=255); o=Image.new('RGBA',(d,d)); o.paste(im,(0,0),m); return o
def grain(im,a=10,seed=1):
    n=np.random.RandomState(seed).normal(0,a,(im.size[1],im.size[0],1)); return Image.fromarray(np.clip(np.array(im).astype(np.float32)+n,0,255).astype(np.uint8))
def stripes(d,x0,y0,x1,h):
    for i,c in enumerate((RED,GOLD,GREEN)): d.rectangle((x0,y0+i*h,x1,y0+(i+1)*h),fill=c)

# ---------------------------------------------------------------- D: reggae sunburst poster
def idea_poster():
    yy,xx=np.mgrid[0:H,0:W]; ang=np.arctan2(yy-960,xx-540); k=np.floor((ang+math.pi)/(2*math.pi)*36).astype(int)
    pal=np.array([RED,CREAM,GOLD,CREAM,GREEN,CREAM],np.float32); img=pal[k%6]
    r=np.hypot(xx-540,yy-960)/1100; img=img*(1-0.28*np.clip(r,0,1)[...,None]**2)
    c=grain(Image.fromarray(img.astype(np.uint8)),7).convert('RGBA'); d=ImageDraw.Draw(c)
    def big(y,txt,size,fill,sh=RED):
        f=F(ANTON,size); d.text((W//2+9,y+10),txt,font=f,fill=INK,anchor='mm'); d.text((W//2,y),txt,font=f,fill=fill,anchor='mm',stroke_width=6,stroke_fill=INK)
    d.rounded_rectangle((300,200,780,272),36,fill=INK); d.text((W//2,236),'PAUPER D  PRESENTS',font=F(ANTON,40),fill=GOLD,anchor='mm')
    big(420,'FAITHFUL',270,CREAM)
    w=win(fr('68.6'),1016); x0,y0=(W-1016)//2,620
    sh=Image.new('RGBA',c.size,(0,0,0,0)); ImageDraw.Draw(sh).rectangle((x0-4,y0+10,x0+1016+24,y0+w.size[1]+40),fill=(0,0,0,150)); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d.rectangle((x0-20,y0-20,x0+1016+20,y0+w.size[1]+20),fill=CREAM,outline=INK,width=6); c.paste(w,(x0,y0)); d.rectangle((x0,y0,x0+1016,y0+w.size[1]),outline=INK,width=4)
    y=y0+w.size[1]+175
    f=F(ANTON,190); parts=[('RED ',RED),('GOLD ',GOLD),('RISE',GREEN)]; tw=sum(d.textlength(p,font=f) for p,_ in parts); x=(W-tw)/2
    for p,col in parts:
        d.text((x+8,y+9),p,font=f,fill=INK,anchor='lm'); d.text((x,y),p,font=f,fill=col,anchor='lm',stroke_width=6,stroke_fill=INK); x+=d.textlength(p,font=f)
    c.alpha_composite(logo(150),(W//2-75,y+125))
    return c.convert('RGB')

# ---------------------------------------------------------------- E: triptych - three live clip rows
def idea_triptych():
    c=Image.new('RGB',(W,H),INK); d=ImageDraw.Draw(c); hR=608
    rows=[fr('31.6'),fr('20.2'),fr('62.0')]
    for i,im in enumerate(rows):
        y=i*(hR+48); c.paste(im.resize((W,hR),Image.LANCZOS),(0,y))
        if i<2: stripes(d,0,y+hR,W,16)
    # small tag on the main row
    y=hR+48
    d.rounded_rectangle((28,y+24,300,y+82),29,fill=INK); c.paste(logo(50),(34,y+28),logo(50)); d.text((96,y+54),'PAUPER D',font=F(ANTON,34),fill=GOLD,anchor='lm')
    return c

# ---------------------------------------------------------------- F: sound system speaker stack
def woofer(c,cx,cy,R):
    d=ImageDraw.Draw(c)
    d.ellipse((cx-R-26,cy-R-26,cx+R+26,cy+R+26),fill=(34,30,28),outline=(70,64,58),width=5)
    for k in range(8):
        a=k*math.pi/4+0.4; d.ellipse((cx+(R+12)*math.cos(a)-7,cy+(R+12)*math.sin(a)-7,cx+(R+12)*math.cos(a)+7,cy+(R+12)*math.sin(a)+7),fill=(120,112,100))
    yy,xx=np.mgrid[-R:R,-R:R]; r=np.hypot(xx,yy)/R; g=np.clip(34+70*(1-r)**1.5+26*np.sin(r*30)*(r>0.82),10,160)
    lit=1+0.35*np.clip((-xx-yy)/(1.4*R),-1,1)
    cone=np.stack([g*lit*1.02,g*lit,g*lit*0.96],-1); cone=np.clip(cone,0,255).astype(np.uint8)
    m=Image.fromarray(((r<1)*255).astype(np.uint8)); c.paste(Image.fromarray(cone),(cx-R,cy-R),m)
    rc=int(R*0.36); d.ellipse((cx-rc,cy-rc,cx+rc,cy+rc),fill=GOLD,outline=INK,width=5); lg=logo(int(rc*1.7)); c.paste(lg,(cx-lg.size[0]//2,cy-lg.size[1]//2),lg)
def idea_sound():
    c=Image.new('RGB',(W,H),(26,22,20)); c=grain(c,6,3); d=ImageDraw.Draw(c)
    # top cabinet = clip screen
    w=win(fr('76.3'),1016); x0,y0=32,250
    d.rounded_rectangle((12,150,W-12,y0+w.size[1]+34),26,fill=(44,38,34),outline=(8,6,6),width=6)
    stripes(d,32,176,W-32,14); d.text((W//2,208+10),'',font=F(ANTON,10),fill=GOLD)
    c.paste(w,(x0,y0)); d.rectangle((x0,y0,x0+1016,y0+w.size[1]),outline=(8,6,6),width=5)
    # middle plate
    y=y0+w.size[1]+34+18
    d.rounded_rectangle((12,y,W-12,y+150),20,fill=(44,38,34),outline=(8,6,6),width=6)
    d.text((W//2,y+75),'PAUPER D  SOUND  SYSTEM',font=F(ANTON,72),fill=GOLD,anchor='mm')
    # bass bins
    y2=y+168
    d.rounded_rectangle((12,y2,W-12,H-150),26,fill=(44,38,34),outline=(8,6,6),width=6)
    woofer(c,290,y2+305,215); woofer(c,790,y2+305,215)
    d=ImageDraw.Draw(c); stripes(d,32,H-150-64,W-32,14)
    return c

a=idea_poster(); b=idea_triptych(); s=idea_sound()
a.save(f'{S}/ideas/D_poster.jpg',quality=92); b.save(f'{S}/ideas/E_triptych.jpg',quality=92); s.save(f'{S}/ideas/F_sound.jpg',quality=92)
Hh=1280; wv=1080*Hh//1920; sheet=Image.new('RGB',(40+3*(wv+40),Hh+150),(24,22,22)); d=ImageDraw.Draw(sheet); x=40
for im,lab in ((a,'1 — РЕГГІ-ПОСТЕР'),(b,'2 — ТРИ КАДРИ'),(s,'3 — САУНД-СИСТЕМА')):
    sheet.paste(im.resize((wv,Hh),Image.LANCZOS),(x,130)); d.text((x+wv//2,65),lab,font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',50),fill=(255,255,255),anchor='mm'); x+=wv+40
sheet.save('/home/user/portfolio/pauper-d/ideas_v7_video3.jpg',quality=90); print(sheet.size)
