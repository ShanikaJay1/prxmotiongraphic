# OKS: Launch Film

An 18.4-second, 1920×1080, 60 fps launch film for OKS, the crypto casino and sportsbook. It is a seekable HTML timeline built from the OKS brand file (logo, spade mark, Archivo type, green `#23E484` on black `#141216`, diagonal stripes) and the app screens. Every cut sits on a 150 BPM beat.

- `index.html`: the film. Open it over HTTP to preview (space = play/pause, arrows = frame step, R = replay).
- `render.mjs`: frame-by-frame export through headless Chromium and ffmpeg.
- `sound.py`: the soundtrack, synthesised in numpy on the same scene times (no samples to license).
- `out/oks-launch.mp4`: final film with sound (−14 LUFS).
- `out/oks-launch-silent.mp4`, `out/oks-sound.wav`: picture and audio separately.

| Time | On screen |
| --- | --- |
| 0–2s | Word slams, one per beat: "Ready" / "For your" / "Next" / "Win?" |
| 2–3.6s | OKS logo on green · "Crypto casino & sportsbook. Built for speed, fairness and rewards." |
| 3.6–6.4s | Casino · lobby screen · Slots, Baccarat, Roulette |
| 6.4–9.2s | Sportsbook · odds screen · Soccer, Basketball, Volleyball |
| 9.2–12s | Rewards · level screen · level bar and loyalty points |
| 12–14.4s | Speed. Fairness. Rewards. |
| 14.4–18.4s | OKS · "Play smarter" · Play now · all three screens · 18+ |

All copy comes from the brand file and the app screens. The odds, level and points shown are the sample values in those screens.

## Re-render

```bash
for k in 0 1 2; do node oks/render.mjs seg $k 3 60 & done; wait     # three chunks in parallel -> oks/out/seg-*.mp4
python3 oks/sound.py oks/out/oks-sound.wav                           # needs numpy and scipy
node oks/render.mjs stills 1.8,6.2,23                                # PNG stills into oks/out/
```

Then join the chunks with ffmpeg's concat demuxer and mux the audio with `loudnorm` at −14 LUFS.
