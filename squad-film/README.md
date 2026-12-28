# Squad reveal film: EIGHTEEN

Turns `film.yaml` plus real photos into a finished cinematic squad reveal: picture, narration, score, titles. Free tools only, nothing leaves the machine.

```bash
./setup.sh
.venv/bin/python make_film.py --stills   # one frame per shot, seconds
.venv/bin/python make_film.py --draft    # full film, 540p
.venv/bin/python make_film.py --final    # full film, 1080p
```

Output goes to `out/`. Each department has its own file in `docs/`, numbered in reading order. The screenplay and shot list are regenerated on every build.
Photos, recordings and logos in `cast/` are git-ignored on purpose.

The earlier detective story is kept in `stories/one_number.yaml`.

| Department | File |
|---|---|
| Script, cast, team colours | `film.yaml` |
| Casting (cutouts, pixel-exact face lock) | `tools/casting.py` |
| Narration, score, effects, mix | `tools/sound.py` |
| Sets, light, camera, titles, grade | `engine/film.js` |
| Edit and assembly | `make_film.py` |
