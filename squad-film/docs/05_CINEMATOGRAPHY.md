# Cinematography and lighting

2.35:1 inside 16:9, 24 fps, every cut on a 120 bpm beat.

## Who is lit how
| Shot | Place | Lighting |
|---|---|---|
| Owner One | Top floor | Venetian blinds |
| 1 | Top floor | Practicals only |
| 2 | Rooftop | Lightning flash |
| 3 | Rooftop | Hard top light |
| 4 | Neon alley | Coloured gels |
| 5 | Alley doorway | Split lighting |
| 6 | Garage | Sodium vapour |
| 7 | Garage | Direct flash |
| 8 | Grid control | Red emergency |
| 9 | Grid control | Fluorescent, with face scan |
| 10 | Night train | Passing lamps |
| 11 | Last carriage | Low key |
| 12 | Forest | Moonlight |
| 13 | Deep forest | Flashlight |
| 14 | Fort gate | Firelight |
| 15 | Ramparts | Backlit silhouette, then reveal |
| Final run | Hall | Candlelight |
| 16, Captain | Hall | Underlighting, from the stone |
| Owner Two | Hall | Rembrandt |
| All sixteen again | The morning after | Golden hour, overcast, high key, clamshell, dappled |

Rim light runs through every setup.

## How a face is lit
1. The photo is cut out. A check proves no pixel inside it changed.
2. A depth scan of the photo produces a surface map.
3. Lights are placed around that surface with soft shadows and ambient occlusion. They only brighten, darken or tint the photograph. Nothing is redrawn.

## Techniques, and where to see them
| Technique | Where |
|---|---|
| Ray tracing, soft shadows, ambient occlusion | Every location and every animated shot |
| Fractal trees, alpha-masked leaves | The light gliding through the forest; fort, train |
| Displacement, voxel remeshing, stone wear, weathering | Fort and hall stonework; the running figure is one voxel-remeshed body |
| Procedural textures, noise, normal and roughness | Every surface |
| Boolean cutting, modular modelling | Car wheel arches, Seal carving, buildings, carriages |
| Planar reflection | The skyline, giant screens and fireworks in the river; wet roof, alley, grid control |
| Flow map | Drifting fog |
| Volumetric lighting | Hall shaft, forest, headlights |
| Emissive lights and bloom | Neon, server lights, the stone |
| Depth of field, focus pulls | Every player's entrance |
| Fracture, rigid-body physics | The Seal bursting; the bridge, broken into about 200 falling pieces |
| Dust and fire simulation | The bridge: a fluid solver carrying thousands of particles |
| Reverse physics | The Seal rebuilding |
| Point cloud, meshing | The drone scan of the fort: half a million real surface points, then the real mesh, then stone |
| Rigging | The running figure: 11 joints with smooth skinning |
| Particles, embers, fireworks | Garage, hall, finale |
| Real photographs as the source | Stone, brick, bark, asphalt, concrete, wood and metal are photographed surfaces (colour, roughness and height), and rocks, ferns, furniture, tyres, barrels, tools and the covered car are photo-scanned objects. All CC0 from Poly Haven, fetched by `tools/photoscans.py` |
| HDRI sky | The morning after, the bridge, the city at night |
| Light animation, colour grading | Throughout |
