# Production plan

## What to send
- [ ] Team name, logo (transparent PNG), two colours
- [ ] Jersey, back view, without name or number
- [ ] 16 players: name, role as it should appear ("RIGHT-HAND BATTER"), number, photo
- [ ] 2 owners: name, title, photo, and a phone recording of their one line
- [ ] Optional: a 10-second phone clip of any player, looking up into the lens. It replaces the photo in their shot
- [ ] Everyone's permission to appear

## Photo guide
Waist up, 2000 pixels or taller, even soft light, plain background, arms inside the frame, serious face. Even light matters: the film adds its own.

## Steps
1. Put photos in `cast/photos/`, edit names and roles in `film.yaml`.
2. `python make_film.py --stills` for one frame of every shot.
3. `--draft`, then `--final` for 1080p.

Locations only need rendering once (`bash blender/render_all.sh`, about five hours on four CPU cores, including a 1.1 GB download of photographed surfaces).
