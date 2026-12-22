# board of 10 Pinterest references (thumbnails + links) for the video-3 framing options
import sys, cv2, numpy as np
sys.path.insert(0, '/tmp/claude-0/s/921603813878/scratchpad/tools')
from v3lib import *
P = S + '/pin/d/'
R = [('752030837755012503', 'Таймс-сквер', 'кліп одразу на всіх екранах площі'),
     ('553450241702275006', 'Дирижабль з екраном', 'летить над стадіоном, як у кліпі'),
     ('272467846203394318', 'Вітрина з теліками', 'перехожий зупиняється подивитись'),
     ('823244006943283327', 'Концертний екран', 'кліп над натовпом з вогниками'),
     ('669066088363761057', 'Проєкція на будівлю', 'кліп на стіні будинку ввечері'),
     ('179581103892670986', 'Аркадний автомат', 'кліп на екрані ігрового автомата'),
     ('95983035803372650', 'Бумбокс на плечі', 'вулиця, музика грає з бумбокса'),
     ('784048616381715074', 'Вантажівка з екраном', 'їде містом, на борту кліп'),
     ('831054937518908265', 'Зупинка з афішею', 'жива афіша треку на зупинці'),
     ('18788523422243653', 'Game Boy у руці', 'кліп на екрані старої консолі')]
A = {2: 0.75, 3: 0.72, 5: 0.6, 6: 0.25, 8: 0.45, 9: 0.2}
CW, IH, G, TOP = 640, 460, 36, 200; W = 2 * CW + 3 * G; CH = IH + 150; H = TOP + 5 * (CH + G)
c = Image.new('RGB', (W, H), (246, 241, 232)); d = ImageDraw.Draw(c)
d.text((G, 66), 'PAUPER D — RED GOLD RISE', font=ANTON(70), fill=RED, anchor='lm'); d.text((G, 136), 'Відео 3 · ще 10 варіантів · референси з Pinterest', font=INTER('Medium', 32), fill=INK, anchor='lm')
for k, (pid, t, s) in enumerate(R):
    x = G + (k % 2) * (CW + G); y = TOP + (k // 2) * (CH + G); im = cv2.imread(P + pid + '.jpg'); h, w = im.shape[:2]
    if h / w > 1.3 and k in (3,):                                             # tall pin: show it whole on a dark field
        q = IH / h; im = cv2.resize(im, (int(w * q), IH), interpolation=cv2.INTER_AREA); c.paste(Image.new('RGB', (CW, IH), (22, 20, 20)), (x, y)); c.paste(rgb(im), (x + (CW - im.shape[1]) // 2, y))
    else:
        q = max(CW / w, IH / h); im = cv2.resize(im, (int(w * q + 1), int(h * q + 1)), interpolation=cv2.INTER_AREA); oy = int((im.shape[0] - IH) * A.get(k, 0.5)); ox = (im.shape[1] - CW) // 2; c.paste(rgb(im[oy:oy + IH, ox:ox + CW]), (x, y))
    d.text((x, y + IH + 36), f'{k + 1}. {t}', font=INTER('Bold', 36), fill=RED, anchor='lm'); d.text((x, y + IH + 80), s, font=INTER('Regular', 28), fill=INK, anchor='lm'); d.text((x, y + IH + 118), f'pinterest.com/pin/{pid}', font=INTER('Regular', 22), fill=(120, 110, 100), anchor='lm')
c.save(S + '/pin/refs_board3.jpg', quality=90); print(c.size)
