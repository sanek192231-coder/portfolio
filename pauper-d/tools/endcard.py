from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
import sys
W,H=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (1920,1080)
out=sys.argv[3] if len(sys.argv)>3 else 'endcard_169.png'
F='/usr/share/fonts/opentype/inter/Inter-'
f0=Image.open('f0.png').convert('RGB'); bg=Image.open('f82.png').convert('RGB')
# background: clip outro, blurred, slightly darkened
s=max(W/bg.width,H/bg.height); bg=bg.resize((int(bg.width*s)+1,int(bg.height*s)+1))
bg=bg.crop(((bg.width-W)//2,(bg.height-H)//2,(bg.width-W)//2+W,(bg.height-H)//2+H)).filter(ImageFilter.GaussianBlur(18))
bg=ImageEnhance.Brightness(bg).enhance(0.55)
img=bg.convert('RGBA')
cover=f0.crop((390,0,1530,1080)).resize((1000,1000))  # placeholder cover (title frame of the clip)
vert=H>W
cs=int(W*0.62) if vert else int(H*0.56)
cover=cover.resize((cs,cs))
m=Image.new('L',(cs,cs),0); ImageDraw.Draw(m).rounded_rectangle((0,0,cs-1,cs-1),radius=int(cs*0.04),fill=255)
cx=(W-cs)//2 if vert else int(W*0.12); cy=int(H*0.14) if vert else (H-cs)//2-20
sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((cx+10,cy+24,cx+cs+10,cy+cs+24),radius=int(cs*0.04),fill=(0,0,0,150))
img=Image.alpha_composite(img,sh.filter(ImageFilter.GaussianBlur(26)))
img.paste(cover,(cx,cy),m)
d=ImageDraw.Draw(img)
def T(sz,w='Bold'): return ImageFont.truetype(F+w+'.otf',sz)
if vert:
    tx=W//2; ty=cy+cs+int(H*0.035); anchor='ma'
else:
    tx=cx+cs+int(W*0.07); ty=cy+30; anchor='la'
u=H/1080 if not vert else W/1080
d.text((tx,ty),'PAUPER D',font=T(int(40*u),'SemiBold'),fill=(255,214,120),anchor=anchor)
ty+=int(58*u); d.text((tx,ty),'Red Gold Rise',font=T(int(104*u),'ExtraBold'),fill='white',anchor=anchor)
ty+=int(150*u)
bt='Listen on Spotify'; bf=T(int(46*u),'Bold'); bw=d.textlength(bt,font=bf); pw,ph=int(bw+110*u),int(96*u)
bx=tx-pw//2 if vert else tx
d.rounded_rectangle((bx,ty,bx+pw,ty+ph),radius=ph//2,fill=(30,215,96))
d.text((bx+pw//2,ty+ph//2),bt,font=bf,fill=(10,10,10),anchor='mm')
# arrow down (towards the ad's button under the video)
ax=bx+pw//2; ay=ty+ph+int(40*u); L=int(110*u); wd=int(12*u)
d.line((ax,ay,ax,ay+L),fill='white',width=wd)
d.polygon([(ax-int(34*u),ay+L-int(30*u)),(ax+int(34*u),ay+L-int(30*u)),(ax,ay+L+int(16*u))],fill='white')
img.convert('RGB').save(out)
print(out)
