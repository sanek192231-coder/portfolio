# Got It Agency — reklama „Taniej niż kawa”

- `edit/gotit_kawa_25s_916_v1.mp4` — główny spot, 25 s, 1080×1920
- `edit/gotit_kawa_15s_916_v1.mp4` — skrót 15 s

Źródła: cała animacja to strona `src/index.html` + `src/ad.js` (każda klatka = `seek(t)`), renderowana klatka po klatce.

```
python tools/prep_assets.py .            # gen/ + dl/ -> src/assets (zdjęcia, zrzuty stron, fonty, logo)
node tools/render.js src 25 frames25     # albo: src 15 frames15
python tools/audio.py 25 audio25.wav     # muzyka i dźwięki, syntezowane od zera
ffmpeg -framerate 30 -i frames25/%04d.jpg -i audio25.wav -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest out.mp4
```

Teksty, czasy scen i napisy: obiekt `CFG` na górze `src/ad.js` (te same czasy są w `tools/audio.py`).
`gen/` — trzy kadry kawiarni wygenerowane AI; `dl/` — zrzuty stron, fonty i logo pobrane ze strony Got It Agency.
