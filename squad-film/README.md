# Squad reveal film

Turns `film.yaml` plus real photos into a finished cinematic squad reveal: picture, narration, score, titles. Free tools only, nothing leaves the machine.

```bash
./setup.sh
.venv/bin/python make_film.py --stills   # one frame per shot, seconds
.venv/bin/python make_film.py --draft    # full film, 540p
.venv/bin/python make_film.py --final    # full film, 1080p
```

Output goes to `out/`. Story, screenplay, shots, wardrobe and the photo brief are in `docs/PRODUCTION_BIBLE.md`.
Photos, recordings and logos in `cast/` are git-ignored on purpose.

| Department | File |
|---|---|
| Script, cast, team colours | `film.yaml` |
| Casting (cutouts, pixel-exact face lock) | `tools/casting.py` |
| Narration, score, effects, mix | `tools/sound.py` |
| Sets, light, camera, titles, grade | `engine/film.js` |
| Edit and assembly | `make_film.py` |
