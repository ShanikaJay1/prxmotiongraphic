# Clearline Capital: Brand Film

A 36-second, 1920×1080, 60 fps brand film for Clearline Capital. It is a seekable HTML timeline built from the Clearline brand file (arrow-and-line mark, Figtree type, navy and Clearline blue gradients) and the copy on the website pages. One blue line carries the whole film: it draws as the picture clears, becomes the line in the logo, then marks each section.

- `index.html`: the film. Open it over HTTP to preview (space = play/pause, arrows = frame step, R = replay).
- `render.mjs`: frame-by-frame export through headless Chromium and ffmpeg.
- `sound.py`: a calm ambient score, synthesised in numpy on the same scene times (no samples to license).
- `out/clearline-film.mp4`: final film with sound (−14 LUFS).
- `out/clearline-film-silent.mp4`, `out/clearline-sound.wav`: picture and audio separately.

| Time | On screen |
| --- | --- |
| 0–4.6s | A property lost in haze · "Too many good decisions die in the fog." |
| 4.6–9.8s | The line draws, the picture clears · "Clarity is the whole point." |
| 9.8–14.6s | The line becomes the logo · "Where capital and strategy intersect." |
| 14.6–18.2s | 01 Property Strategy |
| 18.2–21.8s | 02 Private Capital |
| 21.8–25.4s | 03 Guided SMSF Pathways |
| 25.4–30.6s | "Quietly building a reputation for getting it right." · 100+ clients guided, Perth-based, Structure-first, Trusted network |
| 30.6–36s | Logo · "Start with a conversation." · contact email · general-information line |

All headlines and figures come from the website pages in the brand file. No returns, outcomes or dollar figures are claimed.

## Photography

Four photos from Unsplash (free to use under the Unsplash licence), in `assets/img/`:

| File | Unsplash photo ID |
| --- | --- |
| `hero.jpg` | `1600596542815-ffad4c1539a9` |
| `property.jpg` | `1613490493576-7fde63acd811` |
| `capital.jpg` | `1486406146926-c627a92ad1ab` |
| `smsf.jpg` | `1600585154340-be6161a56a0c` |

## Re-render

```bash
for k in 0 1 2; do node clearline/render.mjs seg $k 3 60 & done; wait     # three chunks -> clearline/out/seg-*.mp4
python3 clearline/sound.py clearline/out/clearline-sound.wav               # needs numpy and scipy
node clearline/render.mjs stills 2.5,8.5,16.5                              # PNG stills into clearline/out/
```

Then join the chunks with ffmpeg's concat demuxer and mux the audio with `loudnorm` at −14 LUFS.
