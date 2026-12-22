import cv2, numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S='/tmp/claude-0/s/921603813878/scratchpad'
F=lambda n,s: ImageFont.truetype(f'{S}/fonts2/{n}',s)
BANG='Bangers-Regular.ttf'; ANTON='Anton-Regular.ttf'; BEBAS='BebasNeue-Regular.ttf'; ARCH='ArchivoBlack-Regular.ttf'
RED=(170,22,28); GOLD=(246,190,40); GREEN=(0,140,69); CREAM=(245,236,214); INK=(18,14,12)
def fr(t): return Image.open(f'{S}/sf/s_{t}.jpg').convert('RGB')
def crop(im,x0,y0,x1,y1,size):
    w,h=im.size; c=im.crop((int(x0*w),int(y0*h),int(x1*w),int(y1*h))); return c.resize(size,Image.LANCZOS)
def halftone(size,step=14,col=(0,0,0),a=40,ang=0.5):
    w,h=size; lay=Image.new('RGBA',size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    for j in range(-2,h//step+3):
        for i in range(-2,w//step+3):
            x=i*step+(j%2)*step/2; y=j*step; r=step*0.28*(0.4+0.6*(y/h))
            d.ellipse((x-r,y-r,x+r,y+r),fill=col+(a,))
    return lay
def poly_panel(canvas,img,quad,border=10,shadow=True):
    # img is mapped to the bounding box of quad and masked by quad
    xs=[p[0] for p in quad]; ys=[p[1] for p in quad]; x0,y0,x1,y1=int(min(xs)),int(min(ys)),int(max(xs)),int(max(ys))
    im=img.resize((x1-x0,y1-y0),Image.LANCZOS)
    m=Image.new('L',canvas.size,0); ImageDraw.Draw(m).polygon(quad,fill=255)
    if shadow:
        sh=Image.new('RGBA',canvas.size,(0,0,0,0)); ImageDraw.Draw(sh).polygon([(x+12,y+14) for x,y in quad],fill=(0,0,0,150)); canvas.alpha_composite(sh)
    lay=Image.new('RGBA',canvas.size,(0,0,0,0)); lay.paste(im,(x0,y0)); lay.putalpha(m); canvas.alpha_composite(lay)
    ImageDraw.Draw(canvas).line(quad+[quad[0],quad[1]],fill=INK+(255,),width=border,joint='curve')
def burst(canvas,cx,cy,r,text,font,fill=GOLD,n=16,rot=-8):
    lay=Image.new('RGBA',canvas.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    pts=[]
    for i in range(n*2):
        a=math.pi*i/n; rr=r*(1.0 if i%2==0 else 0.72); pts.append((cx+rr*1.25*math.cos(a),cy+rr*math.sin(a)))
    d.polygon([(x+8,y+10) for x,y in pts],fill=INK+(255,)); d.polygon(pts,fill=fill+(255,)); d.line(pts+[pts[0]],fill=INK+(255,),width=7)
    d.text((cx+5,cy+6),text,font=font,fill=INK+(255,),anchor='mm'); d.text((cx,cy),text,font=font,fill=RED+(255,),anchor='mm',stroke_width=3,stroke_fill=INK+(255,))
    lay=lay.rotate(rot,resample=Image.BICUBIC,center=(cx,cy)); canvas.alpha_composite(lay)

# ---------------------------------------------------------------- A: comic page, 1:1
def idea_comic():
    W=H=1080; c=Image.new('RGBA',(W,H),CREAM+(255,)); c.alpha_composite(halftone((W,H),16,(190,40,30),38))
    main=fr('14.9')
    poly_panel(c,main,[(34,40),(1046,28),(1040,596),(40,612)])
    p1=crop(fr('76.3'),0.33,0.30,0.70,1.0,(600,640)); poly_panel(c,p1,[(40,640),(372,634),(338,1044),(40,1046)])
    p2=crop(fr('63.2'),0.22,0.10,0.78,0.98,(640,560)); poly_panel(c,p2,[(398,634),(742,628),(716,1044),(364,1044)])
    p3=crop(fr('31.6'),0.02,0.20,0.52,1.0,(560,620)); poly_panel(c,p3,[(768,628),(1042,624),(1042,1046),(742,1044)])
    burst(c,905,118,120,'FAITHFUL!',F(BANG,62))
    lay=Image.new('RGBA',c.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    d.rectangle((56,54,470,112),fill=GOLD+(255,),outline=INK+(255,),width=5); d.text((70,60),'PAUPER D  •  RED GOLD RISE',font=F(BANG,40),fill=INK+(255,))
    c.alpha_composite(lay)
    return c.convert('RGB')

# ---------------------------------------------------------------- B: game-day broadcast, 9:16
def led_text(size,text,font,col=(255,196,40),step=9):
    w,h=size; m=Image.new('L',(w,h),0); ImageDraw.Draw(m).text((0,h//2),text,font=font,fill=255,anchor='lm')
    a=np.array(m); out=Image.new('RGB',(w,h),(14,6,6)); d=ImageDraw.Draw(out)
    for y in range(step//2,h,step):
        for x in range(step//2,w,step):
            on=a[y,x]>120; r=step*0.36
            d.ellipse((x-r,y-r,x+r,y+r),fill=col if on else (52,18,16))
    return out
def idea_broadcast():
    W,H=1080,1920
    bg=crop(fr('31.6'),0.2,0,0.76,1,(W,H)).filter(ImageFilter.GaussianBlur(26)); bg=Image.blend(bg,Image.new('RGB',(W,H),(60,6,10)),0.62)
    c=bg.convert('RGBA'); d=ImageDraw.Draw(c)
    # top score bug
    d.rectangle((0,150,W,300),fill=(16,12,12,255)); d.rectangle((0,296,W,304),fill=GOLD+(255,))
    d.rectangle((40,180,170,270),fill=(226,30,36,255)); d.ellipse((58,214,80,236),fill=(255,255,255,255)); d.text((92,225),'LIVE',font=F(ANTON,44),fill=(255,255,255,255),anchor='lm')
    d.text((205,225),'GAME DAY',font=F(ANTON,56),fill=CREAM+(255,),anchor='lm')
    d.rectangle((560,176,1040,274),fill=RED+(255,)); d.text((580,225),'FAITHFUL',font=F(ANTON,58),fill=(255,255,255,255),anchor='lm')
    d.rectangle((880,176,1040,274),fill=GOLD+(255,)); d.text((960,225),'49',font=F(ANTON,74),fill=INK+(255,),anchor='mm')
    # main clip
    y0=380; main=fr('20.2').resize((W,608),Image.LANCZOS); c.paste(main,(0,y0)); d.rectangle((0,y0-6,W,y0),fill=GOLD+(255,)); d.rectangle((0,y0+608,W,y0+614),fill=GOLD+(255,))
    # lower third
    ly=y0+614
    d.polygon([(0,ly),(760,ly),(700,ly+150),(0,ly+150)],fill=(16,12,12,255)); d.polygon([(0,ly),(300,ly),(260,ly+56),(0,ly+56)],fill=GOLD+(255,))
    d.text((30,ly+28),'NOW PLAYING',font=F(ANTON,38),fill=INK+(255,),anchor='lm'); d.text((30,ly+104),'PAUPER D — RED GOLD RISE',font=F(ANTON,50),fill=(255,255,255,255),anchor='lm')
    # cam 2 window
    cy=ly+210; cam=crop(fr('63.2'),0.10,0.12,0.90,0.97,(960,510)); d.rectangle((54,cy-6,1026,cy+516),fill=INK+(255,)); c.paste(cam,(60,cy))
    d.rectangle((60,cy,250,cy+62),fill=(226,30,36,255)); d.text((155,cy+31),'REPLAY',font=F(ANTON,40),fill=(255,255,255,255),anchor='mm')
    # LED ribbon
    led=led_text((W,120),' FAITHFUL  ●  RED GOLD RISE  ●  NINERS A GO RISE  ●',F(ANTON,96)); c.paste(led,(0,1760))
    d.rectangle((0,1752,W,1760),fill=GOLD+(255,))
    return c.convert('RGB')

# ---------------------------------------------------------------- C: match ticket / gig poster, 9:16
def idea_ticket():
    W,H=1080,1920
    bg=crop(fr('28.0'),0.3,0,0.86,1,(W,H)).filter(ImageFilter.GaussianBlur(22)); bg=Image.blend(bg,Image.new('RGB',(W,H),(30,6,8)),0.55); c=bg.convert('RGBA')
    T=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(T)
    x0,x1,y0,y1=90,990,170,1750; perf=1430
    d.rounded_rectangle((x0,y0,x1,y1),radius=36,fill=CREAM+(255,))
    d.rounded_rectangle((x0,y0,x1,y0+330),radius=36,fill=RED+(255,)); d.rectangle((x0,y0+200,x1,y0+330),fill=RED+(255,))
    for i,col in enumerate((RED,GOLD,GREEN)): d.rectangle((x0,y0+330+i*14,x1,y0+344+i*14),fill=(206,32,41) if i==0 else col+(255,))
    d.text((W//2,y0+70),'PAUPER D  PRESENTS',font=F(ANTON,40),fill=GOLD+(255,),anchor='mm')
    d.text((W//2,y0+205),'RED GOLD RISE',font=F(ANTON,150),fill=CREAM+(255,),anchor='mm')
    vy=y0+400; main=fr('68.6').resize((860,484),Image.LANCZOS); d.rectangle((x0+14,vy-6,x1-14,vy+490),fill=INK+(255,)); T.paste(main,(x0+20,vy))
    iy=vy+530
    for k,(lab,val) in enumerate((('SECTION','49'),('ROW','FAITHFUL'),('SEAT','RISE'))):
        cx=x0+150+k*300; d.text((cx,iy),lab,font=F(ANTON,30),fill=(120,100,90,255),anchor='mm'); d.text((cx,iy+62),val,font=F(ANTON,70),fill=INK+(255,),anchor='mm')
    d.text((W//2,iy+170),'ADMIT ALL THE FAITHFUL',font=F(ANTON,58),fill=RED+(255,),anchor='mm')
    # perforation + notches
    for x in range(x0+30,x1-20,26): d.ellipse((x,perf-4,x+10,perf+6),fill=(150,130,110,255))
    for cx in (x0,x1): d.ellipse((cx-34,perf-34,cx+34,perf+34),fill=(0,0,0,0))
    # stub
    d.rounded_rectangle((W//2-330,perf+60,W//2+330,perf+170),radius=55,fill=(30,215,96,255)); d.text((W//2,perf+115),'LISTEN ON SPOTIFY',font=F(ARCH,48),fill=INK+(255,),anchor='mm')
    rng=np.random.RandomState(4); bx=x0+110
    while bx<x1-110:
        w=int(rng.choice([3,5,8,11])); d.rectangle((bx,perf+215,bx+w,perf+285),fill=INK+(255,)); bx+=w+int(rng.choice([4,6,9]))
    T=T.rotate(-3.2,resample=Image.BICUBIC,center=(W//2,H//2))
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.paste((0,0,0,170),(18,26),T.split()[3]); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18))); c.alpha_composite(T)
    return c.convert('RGB')

a=idea_comic(); b=idea_broadcast(); t=idea_ticket()
a.save(f'{S}/ideas/A_comic_1x1.jpg',quality=92); b.save(f'{S}/ideas/B_broadcast_9x16.jpg',quality=92); t.save(f'{S}/ideas/C_ticket_9x16.jpg',quality=92)
# overview sheet
Hh=1280; sheet=Image.new('RGB',(40+ 1080*Hh//1920*2 + Hh + 80, Hh+150),(24,22,22)); d=ImageDraw.Draw(sheet); x=20
for im,lab in ((a,'A — КОМІКС'),(b,'B — ТРАНСЛЯЦІЯ МАТЧУ'),(t,'C — КВИТОК НА МАТЧ')):
    w=im.size[0]*Hh//1920 if im.size[1]==1920 else Hh; h=Hh if im.size[1]==1920 else Hh
    r=im.resize((w,h),Image.LANCZOS); sheet.paste(r,(x,130)); d.text((x+w//2,65),lab,font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',54),fill=(255,255,255),anchor='mm'); x+=w+40
sheet.save(f'/home/user/portfolio/pauper-d/ideas_v7_styleframes.jpg',quality=90); print(sheet.size)
