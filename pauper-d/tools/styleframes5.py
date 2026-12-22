import numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S='/tmp/claude-0/s/921603813878/scratchpad'
F=lambda n,s: ImageFont.truetype(f'{S}/fonts2/{n}',s)
ANTON='Anton-Regular.ttf'; MARK='PermanentMarker-Regular.ttf'; BRUSH='CaveatBrush-Regular.ttf'; BEBAS='BebasNeue-Regular.ttf'
RED=(196,30,36); GOLD=(250,196,40); GREEN=(0,146,70); CREAM=(246,238,216); INK=(20,15,12); WHITE=(250,248,240)
W,H=1080,1920
def fr(t): return Image.open(f'{S}/sf/s_{t}.jpg').convert('RGB')
def win(im,w): return im.crop((192,0,1728,1080)).resize((w,int(w*1080/1536)),Image.LANCZOS)
def sq(im,cx,s,y0=0.0,sz=1.0):
    p=int(sz*1080); x0=int(cx*1920-p/2); return im.crop((x0,int(y0*1080),x0+p,int(y0*1080)+p)).resize((s,s),Image.LANCZOS)
LOGO=Image.open(f'{S}/pauper-logo.png').convert('RGB')
def logo(d):
    im=LOGO.resize((d,d),Image.LANCZOS); m=Image.new('L',(d,d),0); ImageDraw.Draw(m).ellipse((0,0,d-1,d-1),fill=255); o=Image.new('RGBA',(d,d)); o.paste(im,(0,0),m); return o
def grain(im,a=8,seed=1):
    n=np.random.RandomState(seed).normal(0,a,(im.size[1],im.size[0],1)); return Image.fromarray(np.clip(np.array(im.convert('RGB')).astype(np.float32)+n,0,255).astype(np.uint8))
def place(c,lay,cx,cy,rot=0,shadow=18,sa=150):
    lay=lay.convert('RGBA').rotate(rot,resample=Image.BICUBIC,expand=True); x,y=int(cx-lay.size[0]/2),int(cy-lay.size[1]/2)
    if shadow:
        sh=Image.new('RGBA',c.size,(0,0,0,0)); sh.paste((0,0,0,sa),(x+8,y+14),lay.split()[3]); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(shadow)))
    c.alpha_composite(lay,(x,y))
def torn(w,h,col,seed,amp=10):
    r=np.random.RandomState(seed); pts=[]
    for x in range(0,w+1,22): pts.append((x,r.randint(0,amp)))
    for y in range(0,h+1,22): pts.append((w-r.randint(0,amp),y))
    for x in range(w,-1,-22): pts.append((x,h-r.randint(0,amp)))
    for y in range(h,-1,-22): pts.append((r.randint(0,amp),y))
    t=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(t).polygon(pts,fill=col+(255,)); return t
def torn_img(im,seed,amp=14,border=0):
    w,h=im.size[0]+2*border,im.size[1]+2*border; base=Image.new('RGB',(w,h),WHITE); base.paste(im,(border,border)); m=torn(w,h,(255,255,255),seed,amp).split()[3]; o=base.convert('RGBA'); o.putalpha(m); return o
def polaroid(im,s): p=Image.new('RGB',(s+44,s+130),WHITE); p.paste(im,(22,22)); return p
def card(t,w,b=20): im=win(fr(t),w); c=Image.new('RGB',(w+2*b,im.size[1]+2*b),WHITE); c.paste(im,(b,b)); return c
def text_layer(txt,font,fill,pad=20):
    d=ImageDraw.Draw(Image.new('RGB',(4,4))); bb=d.textbbox((0,0),txt,font=font); t=Image.new('RGBA',(bb[2]-bb[0]+2*pad,bb[3]-bb[1]+2*pad),(0,0,0,0)); ImageDraw.Draw(t).text((pad-bb[0],pad-bb[1]),txt,font=font,fill=fill); return t
def letters(c,word,x,y,step=74,size=84,box=(78,108)):
    cols=[(RED,CREAM),(INK,GOLD),(GREEN,CREAM),(GOLD,INK),(CREAM,RED),(RED,GOLD),(INK,CREAM),(GREEN,GOLD)]
    for i,ch in enumerate(word):
        bgc,fg=cols[i%8]; t=Image.new('RGBA',box,bgc+(255,)); ImageDraw.Draw(t).text((box[0]//2,box[1]//2+2),ch,font=F(ANTON if i%2 else MARK,size if i%2 else int(size*0.9)),fill=fg,anchor='mm')
        place(c,t,x+i*step,y+(i%3)*9,rot=(-6,4,-3,7,-5,3,-7,5)[i%8],shadow=5)
def washi(w=210,h=54):
    t=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(t)
    for i,col in enumerate((RED,GOLD,GREEN)): d.rectangle((0,i*h//3,w,(i+1)*h//3),fill=col+(225,))
    return t
def star(d,cx,cy,r,col,wd=7):
    pts=[(cx+r*(1 if k%2==0 else 0.42)*math.sin(k*math.pi/5),cy-r*(1 if k%2==0 else 0.42)*math.cos(k*math.pi/5)) for k in range(10)]; d.line(pts+[pts[0]],fill=col,width=wd,joint='curve')

# ---------------------------------------------------------------- 8: sketchbook page
def idea_notebook():
    c=grain(Image.new('RGB',(W,H),(64,46,34)),9,2).convert('RGBA')
    pg=Image.new('RGBA',(1000,1800),(250,246,232,255)); d=ImageDraw.Draw(pg)
    for y in range(150,1800,62): d.line((0,y,1000,y),fill=(170,196,226),width=3)
    d.line((92,0,92,1800),fill=(226,120,120),width=4)
    for x in range(60,1000,84): d.ellipse((x-17,26,x+17,60),fill=(64,46,34)); 
    place(c,pg,W//2,H//2+20,rot=-1.2,shadow=24)
    d=ImageDraw.Draw(c)
    for x in range(100,1040,84): d.arc((x-16,6,x+16,96),100,440,fill=(150,150,156),width=8)
    hl=Image.new('RGBA',(640,120),(255,232,60,200)); place(c,hl,560,330,rot=-3,shadow=0)
    place(c,text_layer('FAITHFUL',F(MARK,150),INK),560,322,rot=-3,shadow=0)
    place(c,text_layer('game day!',F(BRUSH,80),RED),830,470,rot=6,shadow=0)
    place(c,card('76.3',940),W//2,890,rot=1.2)
    place(c,washi(),140,560,rot=-36,shadow=4); place(c,washi(),950,575,rot=34,shadow=4)
    d=ImageDraw.Draw(c)
    place(c,text_layer('Red Gold Rise',F(MARK,112),RED),420,1360,rot=-4,shadow=0)
    d.line([(120,1440),(300,1452),(520,1436),(720,1450)],fill=INK,width=9,joint='curve')
    star(d,880,1340,54,GOLD,9); star(d,960,1440,30,GREEN,7); star(d,120,1250,34,RED,7)
    sn=Image.new('RGBA',(330,300),(255,226,90,255)); sd=ImageDraw.Draw(sn); sd.text((165,95),'ALL THE',font=F(BRUSH,76),fill=INK,anchor='mm'); sd.text((165,185),'FAITHFUL',font=F(BRUSH,84),fill=RED,anchor='mm')
    place(c,sn,780,1640,rot=7,shadow=10)
    place(c,logo(210),260,1650,rot=-8,shadow=8)
    return c.convert('RGB')

# ---------------------------------------------------------------- 9: cork pinboard
def pin(c,x,y,col=RED):
    d=ImageDraw.Draw(c); d.ellipse((x-10,y+4,x+30,y+36),fill=(0,0,0,90)); d.ellipse((x-20,y-20,x+20,y+20),fill=col,outline=INK,width=2); d.ellipse((x-11,y-13,x-1,y-3),fill=(255,255,255,200))
def idea_cork():
    r=np.random.RandomState(7); n1=np.array(Image.fromarray((r.rand(H//6,W//6)*255).astype(np.uint8)).resize((W,H),Image.BICUBIC)).astype(np.float32)/255; n2=r.rand(H,W)
    base=np.array((186,140,92),np.float32)*(0.82+0.22*n1[...,None]+0.10*(n2[...,None]>0.72))
    c=Image.fromarray(np.clip(base,0,255).astype(np.uint8)).convert('RGBA'); d=ImageDraw.Draw(c)
    d.rectangle((0,0,W-1,H-1),outline=(84,56,36),width=34); d.rectangle((34,34,W-35,H-35),outline=(50,32,20),width=4)
    # pennant
    pn=Image.new('RGBA',(700,240),(0,0,0,0)); pd=ImageDraw.Draw(pn); pd.polygon([(0,0),(700,120),(0,240)],fill=RED); pd.polygon([(0,0),(60,10),(60,230),(0,240)],fill=GOLD); pd.text((90,120),'FAITHFUL',font=F(ANTON,110),fill=GOLD,anchor='lm')
    place(c,pn,700,270,rot=4,shadow=10)
    place(c,polaroid(sq(fr('31.6'),0.40,300),300),200,400,rot=-10)
    place(c,card('76.3',960),W//2,930,rot=-1)
    # ticket stub
    tk=Image.new('RGBA',(430,250),CREAM+(255,)); td=ImageDraw.Draw(tk); td.rectangle((0,0,430,70),fill=RED); td.text((215,35),'RED GOLD RISE',font=F(ANTON,46),fill=CREAM,anchor='mm')
    td.text((215,115),'ADMIT ALL THE FAITHFUL',font=F(ANTON,34),fill=INK,anchor='mm'); td.text((215,180),'SEC 49  ·  ROW F  ·  GAME DAY',font=F(BEBAS,34),fill=(110,90,80),anchor='mm')
    for i,col in enumerate((RED,GOLD,GREEN)): td.rectangle((0,220+i*10,430,230+i*10),fill=col)
    place(c,tk,290,1480,rot=-7,shadow=10)
    place(c,polaroid(sq(fr('62.0'),0.50,330),330),800,1540,rot=7)
    place(c,logo(190),300,1730,rot=6,shadow=8)
    for x,y,col in ((84,596,GOLD),(996,580,GOLD),(180,212,GREEN),(380,236,GOLD),(112,1404,GREEN),(790,1322,RED)): pin(c,x,y,col)
    return c.convert('RGB')

# ---------------------------------------------------------------- 10: black craft paper
def idea_dark():
    c=grain(Image.new('RGB',(W,H),(26,24,24)),7,5).convert('RGBA')
    for i,(col,cy) in enumerate(((RED,330),(GOLD,470),(GREEN,610))): place(c,torn(1500,150,col,i),W//2,cy+1050,rot=-7,shadow=8)
    for i,(col,cy) in enumerate(((RED,330),(GOLD,470),(GREEN,610))): place(c,torn(1500,110,col,i+5),W//2,cy-170,rot=5,shadow=8)
    place(c,polaroid(sq(fr('31.6'),0.40,380),380),250,400,rot=-9)
    place(c,polaroid(sq(fr('44.0'),0.50,380,0.14,0.56),380),820,1560,rot=8)
    place(c,card('68.6',1000),W//2,960)
    for x,y,r in ((110,600,-38),(970,600,38)): place(c,washi(190,56),x,y,rot=r,shadow=4)
    letters(c,'FAITHFUL',470,300)
    place(c,text_layer('Red Gold Rise',F(MARK,96),WHITE),330,1480,rot=-5,shadow=6,sa=220)
    place(c,logo(190),250,1680,rot=-10,shadow=8)
    return c.convert('RGB')

# ---------------------------------------------------------------- 11: torn poster, clip at full width
def idea_tornposter():
    yy,xx=np.mgrid[0:H,0:W]; ang=np.arctan2(yy-560,xx-540); k=np.floor((ang+math.pi)/(2*math.pi)*32).astype(int)
    pal=np.array([RED,CREAM,GOLD,CREAM,GREEN,CREAM],np.float32); img=pal[k%6]*0.96
    c=grain(Image.fromarray(img.astype(np.uint8)),8,3).convert('RGBA')
    for i,(col,y,h) in enumerate(((GREEN,1700,520),(GOLD,1560,300),(RED,1420,260))): place(c,torn(1300,h,col,i+11,18),W//2,y+ (0 if i else 60),rot=(-3,2,-2)[i],shadow=10)
    letters(c,'FAITHFUL',118,330,step=120,size=150,box=(124,180))
    place(c,text_layer('PAUPER D',F(ANTON,70),INK),W//2,150,shadow=0)
    im=fr('76.3').crop((192,0,1728,1080)).resize((1080,759),Image.LANCZOS)
    place(c,torn_img(im,21,16,border=22),W//2,900,rot=-1.5,shadow=20)
    place(c,text_layer('Red Gold Rise',F(MARK,120),WHITE),W//2,1440,rot=-3,shadow=5,sa=230)
    place(c,logo(200),W//2,1650,rot=5,shadow=8)
    return c.convert('RGB')

ims=[(idea_notebook(),'8 — БЛОКНОТ'),(idea_cork(),'9 — ДОШКА З КНОПКАМИ'),(idea_dark(),'10 — ЧОРНИЙ КОЛАЖ'),(idea_tornposter(),'11 — РВАНА АФІША')]
Hh=1280; wv=1080*Hh//1920; sheet=Image.new('RGB',(40+4*(wv+40),Hh+150),(24,22,22)); d=ImageDraw.Draw(sheet); x=40
for im,lab in ims:
    sheet.paste(im.resize((wv,Hh),Image.LANCZOS),(x,130)); d.text((x+wv//2,65),lab,font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',46),fill=(255,255,255),anchor='mm'); x+=wv+40
sheet.save('/home/user/portfolio/pauper-d/ideas_v7_video3_collage.jpg',quality=90); print(sheet.size)
