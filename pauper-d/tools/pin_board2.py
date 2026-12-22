# board of 10 Pinterest references (thumbnails + links) for the video-3 framing options
import sys, cv2, numpy as np
sys.path.insert(0, '/tmp/claude-0/s/921603813878/scratchpad/tools')
from v3lib import *
P = S + '/pin/d/'
R = [('461126449323822035', 'Стіна з теліків', 'той самий кліп на всіх екранах'),
     ('666814288624957931', 'Автокінотеатр', 'великий екран, машини, захід сонця'),
     ('609252655856808363', 'Плеєр як у Spotify', 'обкладинка оживає кліпом, внизу кнопки'),
     ('592364157229258614', 'Скляний плеєр у руці', 'прозора табличка-плеєр на тлі стадіону'),
     ('584482857913590764', 'Екран у машині', 'трек грає на екрані авто, за склом місто'),
     ('21110692000696767', 'iPod у руці', 'кліп на екрані старого плеєра'),
     ('304485624834306629', 'Кіно на подвірʼї', 'проєктор, гірлянди, вечір з друзями'),
     ('624170829651427265', 'Джукбокс у дайнері', 'американський музичний автомат'),
     ('30891947431587283', 'Галерея', 'кліп як картина, глядач зі спини'),
     ('92957179800541318', 'Старий медіаплеєр', 'вікно програвача з 2000-х')]
A = {5: 0.75, 6: 0.35, 7: 0.45, 3: 0.35}
CW, IH, G, TOP = 640, 460, 36, 200; W = 2 * CW + 3 * G; CH = IH + 150; H = TOP + 5 * (CH + G)
c = Image.new('RGB', (W, H), (246, 241, 232)); d = ImageDraw.Draw(c)
d.text((G, 66), 'PAUPER D — RED GOLD RISE', font=ANTON(70), fill=RED, anchor='lm'); d.text((G, 136), 'Відео 3 · нові 10 варіантів · референси з Pinterest', font=INTER('Medium', 32), fill=INK, anchor='lm')
for k, (pid, t, s) in enumerate(R):
    x = G + (k % 2) * (CW + G); y = TOP + (k // 2) * (CH + G); im = cv2.imread(P + pid + '.jpg'); h, w = im.shape[:2]
    if h / w > 1.3 and k in (2,):                                             # tall pin: show it whole on a dark field
        q = IH / h; im = cv2.resize(im, (int(w * q), IH), interpolation=cv2.INTER_AREA); c.paste(Image.new('RGB', (CW, IH), (22, 20, 20)), (x, y)); c.paste(rgb(im), (x + (CW - im.shape[1]) // 2, y))
    else:
        q = max(CW / w, IH / h); im = cv2.resize(im, (int(w * q + 1), int(h * q + 1)), interpolation=cv2.INTER_AREA); oy = int((im.shape[0] - IH) * A.get(k, 0.5)); ox = (im.shape[1] - CW) // 2; c.paste(rgb(im[oy:oy + IH, ox:ox + CW]), (x, y))
    d.text((x, y + IH + 36), f'{k + 1}. {t}', font=INTER('Bold', 36), fill=RED, anchor='lm'); d.text((x, y + IH + 80), s, font=INTER('Regular', 28), fill=INK, anchor='lm'); d.text((x, y + IH + 118), f'pinterest.com/pin/{pid}', font=INTER('Regular', 22), fill=(120, 110, 100), anchor='lm')
c.save(S + '/pin/refs_board2.jpg', quality=90); print(c.size)
