# Takshashila Titans squad film: MATTOMME (ಮತ್ತೊಮ್ಮೆ, "Once More")

Turns `film.yaml`, the team jersey and real photos into a finished Kannada action film: picture, voices, score, titles. Free tools only, nothing leaves the machine.

```bash
./setup.sh
bash blender/render_all.sh                # downloads the photo-scans (1.1 GB), renders every shot once, about ten hours on four CPU cores
.venv/bin/python make_film.py --stills   # frames from every shot
.venv/bin/python make_film.py --draft    # full film, 540p
.venv/bin/python make_film.py --final    # full film, 1080p
```

Output goes to `out/`. Each department has its own file in `docs/`, in reading order. The screenplay and shot list are regenerated on every build.
Photos, recordings, jersey and logo in `cast/` are git-ignored on purpose. Earlier versions are in `stories/`; build one with `--config stories/<name>.yaml`.

| Department | File |
|---|---|
| Script, cast, team colours | `film.yaml` |
| Casting (cutouts, pixel-exact face lock) | `tools/casting.py` |
| Kannada voices, score, effects, mix | `tools/kn_speak.py`, `tools/sound.py` |
| The players' and supporters' stunts, vehicles, crowds | `blender/titans.py` |
| People and the jersey print; their rig | `blender/people.py`, `blender/actor.py` |
| Hunters, fort, falling bridge, train, forest | `blender/physics.py`, `blender/journeys.py`, `blender/sets.py` |
| Names riding with the action, photos on displays | `engine/shots.js` |
| Titles, lockers, bloom, grade | `engine/film.js` |
| Edit and assembly | `make_film.py` |

**Free materials used:** surfaces, objects and skies from Poly Haven (CC0); people from Microsoft Rocketbox (MIT); Kannada voices from AI4Bharat Indic-TTS (MIT); Anton, Barlow Condensed, Cinzel and Anek Kannada typefaces (OFL).
