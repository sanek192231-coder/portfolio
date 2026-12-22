import numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S='/tmp/claude-0/s/921603813878/scratchpad'
F=lambda n,s: ImageFont.truetype(f'{S}/fonts2/{n}',s)
ANTON='Anton-Regular.ttf'; MARK='PermanentMarker-Regular.ttf'; BRUSH='CaveatBrush-Regular.ttf'; BEBAS='BebasNeue-Regular.ttf'
RED=(196,30,36); GOLD=(250,196,40); GREEN=(0,146,70); CREAM=(246,238,216); INK=(20,15,12)
W,H=1080,1920
def fr(t): return Image.open(f'{S}/sf/s_{t}.jpg').convert('RGB')
def win(im,w): return im.crop((192,0,1728,1080)).resize((w,int(w*1080/1536)),Image.LANCZOS)
def sq(im,cx,s): 
    x0=int(cx*1920-540); return im.crop((x0,0,x0+1080,1080)).resize((s,s),Image.LANCZOS)
LOGO=Image.open(f'{S}/pauper-logo.png').convert('RGB')
def logo(d):
    im=LOGO.resize((d,d),Image.LANCZOS); m=Image.new('L',(d,d),0); ImageDraw.Draw(m).ellipse((0,0,d-1,d-1),fill=255); o=Image.new('RGBA',(d,d)); o.paste(im,(0,0),m); return o
def grain(im,a=8,seed=1):
    n=np.random.RandomState(seed).normal(0,a,(im.size[1],im.size[0],1)); return Image.fromarray(np.clip(np.array(im.convert('RGB')).astype(np.float32)+n,0,255).astype(np.uint8))
def stripes(d,x0,y0,x1,h):
    for i,c in enumerate((RED,GOLD,GREEN)): d.rectangle((x0,y0+i*h,x1,y0+(i+1)*h),fill=c)
def place(c,lay,cx,cy,rot=0,shadow=22):
    lay=lay.convert('RGBA').rotate(rot,resample=Image.BICUBIC,expand=True); x,y=int(cx-lay.size[0]/2),int(cy-lay.size[1]/2)
    if shadow:
        sh=Image.new('RGBA',c.size,(0,0,0,0)); sh.paste((0,0,0,150),(x+10,y+16),lay.split()[3]); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(shadow)))
    c.alpha_composite(lay,(x,y))

# ---------------------------------------------------------------- 4: film strip
def idea_film():
    c=Image.new('RGBA',(W,H),(58,44,30,255)); c=grain(c,10,2).convert('RGBA'); d=ImageDraw.Draw(c)
    d.rectangle((0,0,W,H),fill=(22,17,14)); PW=64; fw=W-2*PW-16; fh=int(fw*1080/1536); gap=34
    ys=[H//2-fh//2+k*(fh+gap) for k in (-1,0,1)]; shots=['31.6','76.3','62.0']
    for y,t in zip(ys,shots):
        im=win(fr(t),fw)
        if t!='76.3': im=Image.blend(im,Image.new('RGB',im.size,(22,17,14)),0.45)
        c.paste(im,(PW+8,y))
    for y in range(-10,H,74):
        for x in (14,W-PW+14): d.rounded_rectangle((x,y,x+36,y+48),8,fill=(232,222,200))
    d.rectangle((PW+8-5,ys[1]-5,PW+8+fw+5,ys[1]+fh+5),outline=GOLD,width=5)
    stripes(d,PW+8,ys[1]-gap+8,PW+8+fw,6); stripes(d,PW+8,ys[1]+fh+8,PW+8+fw,6)
    for y,n in zip(ys,('11','12','13')):
        t=Image.new('RGBA',(300,40),(0,0,0,0)); ImageDraw.Draw(t).text((0,20),f'PAUPER D   {n}A',font=F(BEBAS,34),fill=GOLD,anchor='lm')
        t=t.rotate(90,expand=True); c.alpha_composite(t,(PW+12,y+fh-320))
    return c.convert('RGB')

# ---------------------------------------------------------------- 5: mixtape cassette
def idea_tape():
    yy,xx=np.mgrid[0:H,0:W]; img=np.zeros((H,W,3),np.float32)+np.array(GOLD,np.float32)
    k=((xx+yy)//90)%2; img=img*(1-0.06*k[...,None])
    c=grain(Image.fromarray(img.astype(np.uint8)),7,4).convert('RGBA'); d=ImageDraw.Draw(c)
    w=win(fr('68.6'),1000); card=Image.new('RGB',(1040,w.size[1]+40),CREAM); card.paste(w,(20,20)); ImageDraw.Draw(card).rectangle((0,0,1039,card.size[1]-1),outline=INK,width=5)
    place(c,card,W//2,540)
    # cassette
    cw,ch=960,610; t=Image.new('RGBA',(cw,ch),(0,0,0,0)); td=ImageDraw.Draw(t)
    td.rounded_rectangle((0,0,cw-1,ch-1),34,fill=(28,24,22),outline=INK,width=6)
    td.rounded_rectangle((38,34,cw-38,ch-150),18,fill=CREAM,outline=INK,width=4)
    stripes(td,38+4,54,cw-38-4,16)
    td.text((cw//2,152),'Red Gold Rise',font=F(MARK,74),fill=INK,anchor='mm')
    td.rounded_rectangle((170,214,cw-170,ch-176),40,fill=(46,40,36),outline=INK,width=4)
    for rx in (300,cw-300):
        td.ellipse((rx-72,ch-340-18,rx+72,ch-340+126),fill=(232,226,214),outline=INK,width=4)
        for a in range(6):
            aa=a*math.pi/3+0.3; td.line((rx,ch-286,rx+50*math.cos(aa),ch-286+50*math.sin(aa)),fill=INK,width=10)
        td.ellipse((rx-22,ch-308,rx+22,ch-264),fill=(28,24,22))
    td.text((cw//2,ch-286),'SIDE A',font=F(ANTON,34),fill=GOLD,anchor='mm')
    td.polygon([(150,ch-6),(210,ch-128),(cw-210,ch-128),(cw-150,ch-6)],fill=(40,34,31),outline=INK)
    for x in (300,400,cw-400,cw-300): td.ellipse((x-14,ch-80,x+14,ch-52),fill=(12,10,9))
    for x,y in ((26,26),(cw-26,26),(26,ch-26),(cw-26,ch-26)): td.ellipse((x-10,y-10,x+10,y+10),fill=(120,112,100))
    place(c,t,W//2,1500,rot=-4)
    lg=logo(170); c.alpha_composite(lg,(W-250,950))
    d.text((70,1000),'PAUPER D',font=F(ANTON,96),fill=INK,anchor='lm'); d.text((70,1090),'MIXTAPE FOR ALL THE FAITHFUL',font=F(ANTON,40),fill=RED,anchor='lm')
    return c.convert('RGB')

# ---------------------------------------------------------------- 6: postcard from San Francisco
def idea_postcard():
    bg=fr('44.0').crop((420,0,1027,1080)).resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(24)); bg=Image.blend(bg,Image.new('RGB',(W,H),(18,24,40)),0.5)
    c=bg.convert('RGBA'); cw,ch=980,1560; t=Image.new('RGBA',(cw,ch),CREAM+(255,)); td=ImageDraw.Draw(t)
    # airmail border in reggae colours
    b=26; cols=(RED,CREAM,GOLD,CREAM,GREEN,CREAM)
    for i,x in enumerate(range(-ch,cw+ch,44)):
        col=cols[i%6]
        td.polygon([(x,0),(x+44,0),(x+44-b,b),(x-b,b)],fill=col); td.polygon([(x,ch-b),(x+44,ch-b),(x+44-b,ch),(x-b,ch)],fill=col)
    for i,y in enumerate(range(-cw,ch+cw,44)):
        col=cols[i%6]
        td.polygon([(0,y),(0,y+44),(b,y+44-b),(b,y-b)],fill=col); td.polygon([(cw-b,y),(cw-b,y+44),(cw,y+44-b),(cw,y-b)],fill=col)
    td.text((cw//2,120),'GREETINGS FROM FAITHFUL CITY',font=F(ANTON,62),fill=RED,anchor='mm')
    w=win(fr('44.0'),880); t.paste(w,(50,190)); td.rectangle((50,190,50+880,190+w.size[1]),outline=INK,width=4)
    y=190+w.size[1]+60
    td.text((70,y+40),'To: all the Faithful',font=F(BRUSH,84),fill=(30,40,90),anchor='lm')
    td.text((70,y+150),'Red Gold Rise —',font=F(BRUSH,84),fill=(30,40,90),anchor='lm'); td.text((70,y+250),'turn it up!',font=F(BRUSH,84),fill=(30,40,90),anchor='lm')
    td.text((70,y+370),'— Pauper D',font=F(BRUSH,84),fill=(30,40,90),anchor='lm')
    for k in range(3): td.line((70,y+92+k*105,620,y+92+k*105),fill=(170,160,140),width=3)
    # stamp + postmark
    sx,sy=cw-260,y+10; td.rectangle((sx,sy,sx+190,sy+230),fill=GOLD,outline=INK,width=3)
    for k in range(0,190,19): td.ellipse((sx+k-2,sy-8,sx+k+12,sy+6),fill=CREAM); td.ellipse((sx+k-2,sy+224,sx+k+12,sy+238),fill=CREAM)
    for k in range(0,230,19): td.ellipse((sx-8,sy+k-2,sx+6,sy+k+12),fill=CREAM); td.ellipse((sx+184,sy+k-2,sx+198,sy+k+12),fill=CREAM)
    lg=logo(150); t.alpha_composite(lg,(sx+20,sy+22)); td.text((sx+95,sy+200),'49¢',font=F(ANTON,34),fill=INK,anchor='mm')
    pm=Image.new('RGBA',(260,260),(0,0,0,0)); pd=ImageDraw.Draw(pm); pd.ellipse((6,6,254,254),outline=(40,40,60,210),width=5); pd.ellipse((40,40,220,220),outline=(40,40,60,210),width=3)
    pd.text((130,112),'SAN FRANCISCO',font=F(BEBAS,30),fill=(40,40,60,220),anchor='mm'); pd.text((130,150),'GAME DAY',font=F(BEBAS,38),fill=(40,40,60,220),anchor='mm')
    pm=pm.rotate(-14,resample=Image.BICUBIC); t.alpha_composite(pm,(sx-170,sy+120))
    place(c,t,W//2,H//2-10,rot=2.2)
    return c.convert('RGB')

# ---------------------------------------------------------------- 7: scrapbook collage
def torn(w,h,col,seed):
    r=np.random.RandomState(seed); pts=[]
    for x in range(0,w+1,22): pts.append((x,r.randint(0,10)))
    for y in range(0,h+1,22): pts.append((w-r.randint(0,10),y))
    for x in range(w,-1,-22): pts.append((x,h-r.randint(0,10)))
    for y in range(h,-1,-22): pts.append((r.randint(0,10),y))
    t=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(t).polygon(pts,fill=col+(255,)); return t
def idea_collage():
    c=grain(Image.new('RGB',(W,H),(238,228,204)),9,5).convert('RGBA')
    for i,(col,cy) in enumerate(((RED,330),(GOLD,470),(GREEN,610))): place(c,torn(1500,150,col,i),W//2,cy+1050,rot=-7,shadow=8)
    for i,(col,cy) in enumerate(((RED,330),(GOLD,470),(GREEN,610))): place(c,torn(1500,110,col,i+5),W//2,cy-170,rot=5,shadow=8)
    def polaroid(im,s):
        p=Image.new('RGB',(s+44,s+130),(250,248,240)); p.paste(im,(22,22)); return p
    place(c,polaroid(sq(fr('31.6'),0.40,380),380),250,400,rot=-9)
    place(c,polaroid(sq(fr('62.0'),0.50,380),380),820,1560,rot=8)
    w=win(fr('76.3'),1000); card=Image.new('RGB',(1040,w.size[1]+40),(250,248,240)); card.paste(w,(20,20)); place(c,card,W//2,960,rot=0)
    for x,y,r in ((110,600,-38),(970,600,38)):
        tp=Image.new('RGBA',(190,56),(250,214,90,215)); place(c,tp,x,y,rot=r,shadow=4)
    # cut-out letters
    x=470; cols=[(RED,CREAM),(INK,GOLD),(GREEN,CREAM),(GOLD,INK),(CREAM,RED),(RED,GOLD),(INK,CREAM),(GREEN,GOLD)]
    for i,ch in enumerate('FAITHFUL'):
        bgc,fg=cols[i]; t=Image.new('RGBA',(78,108),bgc+(255,)); ImageDraw.Draw(t).text((39,56),ch,font=F(ANTON if i%2 else MARK,84 if i%2 else 76),fill=fg,anchor='mm')
        place(c,t,x+i*74,300+(i%3)*9,rot=(-6,4,-3,7,-5,3,-7,5)[i],shadow=5)
    d=ImageDraw.Draw(c); t=Image.new('RGBA',(700,130),(0,0,0,0)); ImageDraw.Draw(t).text((350,65),'Red Gold Rise',font=F(MARK,96),fill=INK,anchor='mm'); place(c,t,330,1480,rot=-5,shadow=0)
    lg=logo(190); place(c,lg,250,1680,rot=-10,shadow=8)
    return c.convert('RGB')

ims=[(idea_film(),'4 — КІНОПЛІВКА'),(idea_tape(),'5 — МІКСТЕЙП'),(idea_postcard(),'6 — ЛИСТІВКА З SF'),(idea_collage(),'7 — КОЛАЖ')]
Hh=1280; wv=1080*Hh//1920; sheet=Image.new('RGB',(40+4*(wv+40),Hh+150),(24,22,22)); d=ImageDraw.Draw(sheet); x=40
for im,lab in ims:
    sheet.paste(im.resize((wv,Hh),Image.LANCZOS),(x,130)); d.text((x+wv//2,65),lab,font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',48),fill=(255,255,255),anchor='mm'); x+=wv+40
sheet.save('/home/user/portfolio/pauper-d/ideas_v7_video3_more.jpg',quality=90); print(sheet.size)
