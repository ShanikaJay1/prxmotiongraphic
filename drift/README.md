# Drift Brewing Co. launch film

36 s, 1920x1080, 60 fps. Beach, rustic, easygoing: sunset open, bear badge, the story, three beers, postcards, badge wall, end card.

- `index.html` is the whole film as a seekable timeline (`window.seek(t)`). Open it in a browser to preview (space, arrows, R).
- `render.mjs` renders frames with Playwright: `node render.mjs stills 2.5,10` or `node render.mjs seg <k> <n> 60`.
- `sound.py` synthesises the soundtrack (surf, plucked guitar, soft groove) to `out/drift-sound.wav`.
- `out/drift-film.mp4` is the final cut, `out/drift-film-silent.mp4` the picture only.

Brand assets (lockups, badge, bottle shots, poster, bar and surfboard photos) come from the Drift Figma file. The opening sunset is Unsplash photo `1473116763249-2faaef81ccda`. Type is Barlow Condensed.

Copy is taken from the brand file, with "Lager" and "Electric" spelled correctly. ABV is left out because the file gives two different figures.
