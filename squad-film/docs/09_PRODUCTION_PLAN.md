# Production plan

## What to send
- [x] Team jersey, front
- [ ] Jersey, back view; team logo as a transparent PNG
- [ ] 16 players: name, role, shirt number, photo, and which one is captain
- [ ] 2 owners: name, title, photo, and a phone recording of their line
- [ ] Optional: a 10-second phone clip of any player looking into the lens
- [ ] A Kannada speaker to check the lines in `docs/03_SCREENPLAY.md`
- [ ] Everyone's permission to appear

## Photo guide
Waist up, 2000 pixels or taller, even soft light, plain background, arms inside the frame, serious face. Even light matters: the film adds its own.

## Steps
1. Put photos in `cast/photos/`, edit names and roles in `film.yaml`.
2. `python make_film.py --stills` for one frame of every shot.
3. `--draft`, then `--final` for 1080p.

Locations only need rendering once (`bash blender/render_all.sh`, about ten hours on four CPU cores, including a 1.1 GB download of photographed surfaces).
