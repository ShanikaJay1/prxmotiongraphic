# OKS: Launch Film

A 24-second, 1080×1920, 60 fps launch film for OKS, the crypto casino and sportsbook. It is a seekable HTML timeline built from the OKS brand file (logo, spade mark, Archivo type, green `#23E484` on black `#141216`, diagonal stripes) and the app screens.

- `index.html`: the film. Open it over HTTP to preview (space = play/pause, arrows = frame step, R = replay).
- `render.mjs`: frame-by-frame export through headless Chromium and ffmpeg.
- `sound.py`: the soundtrack, synthesised in numpy on the same scene times (120 BPM, no samples to license).
- `out/oks-launch.mp4`: final film with sound (−14 LUFS).
- `out/oks-launch-silent.mp4`, `out/oks-sound.wav`: picture and audio separately.

| Time | On screen |
| --- | --- |
| 0–2.5s | Spade mark · "Ready for your next win?" |
| 2.5–5s | OKS logo on green · "Crypto casino & sportsbook. Built for speed, fairness and rewards." |
| 5–9s | Casino · lobby screen · Slots, Baccarat, Roulette |
| 9–13s | Sportsbook · odds screen · Soccer, Basketball, Volleyball |
| 13–16.5s | Rewards · level screen · level bar and loyalty points |
| 16.5–19.5s | Speed. Fairness. Rewards. |
| 19.5–24s | OKS · "Play smarter" · Play now · 18+ |

All copy comes from the brand file and the app screens. The odds, level and points shown are the sample values in those screens.

## Re-render

```bash
for k in 0 1 2; do node oks/render.mjs seg $k 3 60 & done; wait     # three chunks in parallel -> oks/out/seg-*.mp4
python3 oks/sound.py oks/out/oks-sound.wav                           # needs numpy and scipy
node oks/render.mjs stills 1.8,6.2,23                                # PNG stills into oks/out/
```

Then join the chunks with ffmpeg's concat demuxer and mux the audio with `loudnorm` at −14 LUFS.
