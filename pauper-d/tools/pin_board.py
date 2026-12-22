# board of 10 Pinterest references (thumbnails + links) for the video-3 framing options
import sys, cv2, numpy as np
sys.path.insert(0, '/tmp/claude-0/s/921603813878/scratchpad/tools')
from v3lib import *
P = S + '/pin/c/'
R = [('1117103882592218861', 'Телік у кімнаті', 'рука вмикає, перешкоди → кліп'),
     ('754212268851036856', 'Перемикання каналів', 'зміна кадру = клац каналу'),
     ('578008933409084169', 'Касета / відик', 'PLAY ▶, касета «Red Gold Rise»'),
     ('276689970850644266', 'Домашній перегляд', 'вітальня, диван, гра на теліку'),
     ('991003092977855443', 'Зал з великим екраном', 'кліп на екрані, повний зал фанатів'),
     ('762867624356257167', 'Спорт-бар', 'фанати зі спини, руки вгору'),
     ('453104412489395197', 'Тейлгейт біля стадіону', 'телік у багажнику, день гри'),
     ('1128362881621114199', 'Автокінотеатр', 'екран просто неба, ряди машин'),
     ('461126449323822035', 'Стіна з теліків', 'той самий кліп на всіх екранах'),
     ('890657263807377896', 'Картка релізу', 'обкладинка, назва, Spotify')]
CW, IH, G, TOP = 640, 460, 36, 200; W = 2 * CW + 3 * G; CH = IH + 150; H = TOP + 5 * (CH + G)
c = Image.new('RGB', (W, H), (246, 241, 232)); d = ImageDraw.Draw(c)
d.text((G, 66), 'PAUPER D — RED GOLD RISE', font=ANTON(70), fill=RED, anchor='lm'); d.text((G, 136), 'Відео 3 · 10 варіантів оформлення · референси з Pinterest', font=INTER('Medium', 32), fill=INK, anchor='lm')
for k, (pid, t, s) in enumerate(R):
    x = G + (k % 2) * (CW + G); y = TOP + (k // 2) * (CH + G); im = cv2.imread(P + pid + '.jpg'); h, w = im.shape[:2]
    if h / w > 1.3:                                             # tall pin: show it whole on a dark field
        q = IH / h; im = cv2.resize(im, (int(w * q), IH), interpolation=cv2.INTER_AREA); c.paste(Image.new('RGB', (CW, IH), (22, 20, 20)), (x, y)); c.paste(rgb(im), (x + (CW - im.shape[1]) // 2, y))
    else:
        q = max(CW / w, IH / h); im = cv2.resize(im, (int(w * q + 1), int(h * q + 1)), interpolation=cv2.INTER_AREA); oy = int((im.shape[0] - IH) * (0.08 if k == 6 else 0.5)); ox = (im.shape[1] - CW) // 2; c.paste(rgb(im[oy:oy + IH, ox:ox + CW]), (x, y))
    d.text((x, y + IH + 36), f'{k + 1}. {t}', font=INTER('Bold', 36), fill=RED, anchor='lm'); d.text((x, y + IH + 80), s, font=INTER('Regular', 28), fill=INK, anchor='lm'); d.text((x, y + IH + 118), f'pinterest.com/pin/{pid}', font=INTER('Regular', 22), fill=(120, 110, 100), anchor='lm')
c.save(S + '/pin/refs_board.jpg', quality=90); print(c.size)
