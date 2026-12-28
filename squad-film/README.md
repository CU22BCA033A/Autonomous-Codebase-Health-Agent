# Squad reveal film: EIGHTEEN

Turns `film.yaml` plus real photos into a finished cinematic squad reveal: picture, narration, score, titles. Free tools only, nothing leaves the machine.

```bash
./setup.sh
bash blender/render_all.sh                # downloads the photo-scans (1.1 GB), renders locations and animation, once, about five hours
.venv/bin/python make_film.py --stills   # one frame per shot, seconds
.venv/bin/python make_film.py --draft    # full film, 540p
.venv/bin/python make_film.py --final    # full film, 1080p
```

Output goes to `out/`. Each department has its own file in `docs/`, numbered in reading order. The screenplay and shot list are regenerated on every build.
Photos, recordings and logos in `cast/` are git-ignored on purpose.

Earlier versions are kept in `stories/`. Build one with `--config stories/<name>.yaml`.

| Department | File |
|---|---|
| Script, cast, team colours | `film.yaml` |
| Casting (cutouts, pixel-exact face lock) | `tools/casting.py` |
| Narration, score, effects, mix | `tools/sound.py` |
| Real photographed surfaces and scanned objects (CC0, Poly Haven) | `tools/photoscans.py`, `tools/photoscans.json` |
| Ray-traced locations, physics, chase, train, bridge, forest, fort | `blender/` |
| Story shots: lighting plan, camera, weather, running figure | `engine/shots.js` |
| Other sets, titles, bloom, grade | `engine/film.js` |
| Edit and assembly | `make_film.py` |
