# Charbaman

An orange, Moroccan take on the 1999 PS1 auto-runner *Pepsiman*, built with Expo for iOS and Android.
Charbaman runs through eight Moroccan cities collecting Charba bottles, and every city
ends with a chase from a giant rolling Charba bottle.

## Play it

```bash
npm install
npx expo start        # scan the QR code with Expo Go on your phone
```

Controls: drag left/right to steer (free steering, no lanes), swipe up or tap to jump, swipe down to slide.
On web: arrow keys / WASD, space to jump, P to pause.

Checks: `npm run typecheck`, `npm run lint` and `npm test` (the leaderboard name filter, plus a headless bot
that plays every stage and an endless run to make sure each can be cleared and nothing breaks).

## What is in the game

- 8 city stages (Casablanca, Rabat at night, Safi, Agadir, Marrakech, Fes, Chefchaouen, Tangier) with their own
  skyline, colours, taxis, music and difficulty, unlocked one after another; three stars to earn in each
- Endless mode that cycles through the cities and speeds up
- 3 hits of health, 3 lives, checkpoints, an extra life every 25 bottles
- Power-ups: skateboard (speed), bottle magnet, shield (takes one hit), and the tajine-on-the-head gag that flips
  your controls; a low dash (slide, then swipe up)
- Bottles go in a wallet to buy suits (`src/game/progression.ts`); three daily challenges a day; 12 local
  achievements, ready for Game Center / Play Games (`src/services/achievements.ts`, RELEASE.md §9)
- Giant Charba chase at the end of each city (get hit and it rolls closer); in Marrakech a police van instead
- Obstacles: market crates or Safi pottery (jump), rugs hung low across the street (slide), petit taxis, grand taxis,
  police vans, scooters, donkey carts
- Street life: women in djellabas and headscarves, old men with canes, boys in the national shirt, Sahrawis in blue
  gandouras, water sellers, Gnawa musicians, friends over mint tea, cats, chickens, pigeons, gulls over the port
  cities; orange-juice, spice, lantern and pottery stalls, argan trees with goats in them, flags and feast-day pennants
- Every city has its own buildings and monuments: Hassan II in Casablanca, the Hassan Tower in Rabat, the Koutoubia in
  Marrakech, Bab Boujloud in Fes, the blue lanes of Chefchaouen
- Original music (`scripts/compose-music.py`) and Kenney sound effects, both switchable
- English, French and Arabic, following the phone's language or picked in Settings
- Settings: sound, music, vibration, language, Fast graphics for older phones, reset progress; About screen with
  privacy notice and credits
- Online leaderboard per mode with Firebase Firestore (names go through a filter for insults in English, French,
  Darija and Arabic), with an on-device leaderboard as fallback
- Asks once for a store rating, after the player clears a second city
- Pauses itself when the phone takes the app away, handles Android's back button, keeps the screen awake while
  running, respects notches and home bars, and shows a friendly screen instead of crashing

## Releasing

Everything for the App Store and Google Play is ready: `app.json` (versions, permissions trimmed to internet,
audio and vibration), `eas.json` (preview and production builds), and the `store/` folder (listing text in
English, French and Arabic, screenshots, feature graphic, privacy policy and questionnaire answers).
**RELEASE.md** lists the steps only you can do: accounts, signing, a contact address and submitting.

## Firebase leaderboard

The game uses its own Firebase project, `charbaman-game`; its public web config is the default in
`src/services/firebase.ts`, so no setup is needed. `npm run deploy:web` deploys the web build
(https://charbaman-game.web.app) and the rules in `firebase/firestore.rules`.

To use another project, copy `.env.example` to `.env`, fill in every value, deploy the rules to that project and
restart `npx expo start`.

Scores live at `leaderboards/{endless|casablanca|safi|marrakech|fes|tangier}/scores`. Offline, the game
keeps working and the leaderboard shows scores saved on the phone.

## Models made in Blender

Charbaman, the people, the buildings, monuments, stalls, trees and obstacles are modelled, posed and baked by Python
scripts in `scripts/blender/` (Blender 5, no add-ons), which write the files in `src/game/three/morocco/`:

```bash
blender -b --python scripts/blender/hero.py              # Charbaman: rig, eight animations, art/charbaman.blend
blender -b --python scripts/blender/hero.py -- --art     # his pictures for the menus and the shop (assets/)
blender -b --python scripts/blender/street.py            # nine street people, 8 poses of movement each
blender -b --python scripts/blender/buildings.py         # eight houses, 7 m wide
blender -b --python scripts/blender/landmarks.py         # monuments for the skyline
blender -b --python scripts/blender/props.py             # stalls, trees, lamps, obstacles
python scripts/blender/atlas.py                          # the shared texture: zellige, plaster, tiles, rugs, shop shelves
```

Add `-- --preview DIR` to render what a script makes; `--only NAME,NAME` limits it (and writes no game file).

Every vertex carries a colour *role* (wall, trim, zellige, robe...) and baked ambient occlusion, and the game picks the
colours: `src/game/three/morocco/city.ts` holds each city's buildings, washes, tiles and pavement furniture, so one model
serves all eight cities in one draw call each. Suits (`dressHero`) and people's wardrobes work the same way.

Charbaman is a skinned mesh (`hero.ts`): clips for running, jumping, landing, sliding, skating, stumbling, the greeting
before a run and the dance after it are blended by the game's state; the hood and the tassel swing on springs.

## Backdrop

`src/game/three/backdrop.ts` builds each city's far background: two hazy rows of medina rooftops (parapets,
domes, little minarets, water tanks), far hills for inland cities, the sun or the moon and stars, and drifting
clouds, merged into a few draw calls.

## Animated props

The donkey and the chickens are baked as a few poses of one mesh with one texture, and the game
blends between them (morph targets). Pose the skinned model at a few times with `skin-to-static.py`, then bake
the first pose and pass the rest with `--frames`:

```bash
for i in 0 1 2 3 4 5 6 7; do python3 scripts/skin-to-static.py walk.glb /tmp/walk$i.glb 0 $(python3 -c "print(0.36 + $i * 0.18)"); done
python3 scripts/bake-model.py /tmp/walk0.glb src/game/three/models/walker.ts WALKER --tris 1500 --atlas 512 \
  --quality 90 --lift 1.25 --lock-xz --frames /tmp/walk{1,2,3,4,5,6,7}.glb
```

`--lock-xz` keeps a walk on the spot; the game moves the walker instead, at the clip's own speed so the feet
don't slide. For models with an interior behind the bodywork (the police van),
add `--outside`; for scan-like textures with dark speckle, `--denoise`.

Cats, pigeons and gulls are built from simple shapes in `props.ts` and move their own parts. The
non-commercial and ripped models they replaced are parked in `extras/noncommercial-models/` and are not shipped.

## Music

`python3 scripts/compose-music.py assets/music` writes the two loops: a chiptune lead in the Hijaz scale over a
darbuka maqsum rhythm, with Gnawa qraqeb in the run theme. They are original, so they are free to ship.

## Credits

- Taxi: "Hong Kong Taxi" (https://sketchfab.com/3d-models/hong-kong-taxi-b4e5ecc01a6e41e9a383302e728c8535)
  by Goedude (https://sketchfab.com/Goedude), licensed under CC-BY-4.0. Decimated and recoloured per city
  with `scripts/convert-taxi.py`.

The other models were simplified and their textures baked into small atlases with `scripts/bake-model.py`
(files in `src/game/three/models/`). All are licensed under CC-BY-4.0 and come from Sketchfab:

- "dacia lodgy 2024 moroccan" by abdelghani.0 (https://sketchfab.com/abdelghani.0), repainted as a grand taxi
- "Moroccan National Police Car Low Poly Game Ready" by FF 3DMODEL (https://sketchfab.com/threedjaj)
- "A bottle juice" by Spacesea (https://sketchfab.com/-Spacesea-), used as the Charba bottle

- "Traditional Moroccan Terracotta Tagine" by laabidate (https://sketchfab.com/laabidate)
- "Realistic Animated Donkey 3D Model" by WildMesh 3D (https://sketchfab.com/WildMesh_3D), its `H_Walk` clip baked
  as 8 poses
- "Chicken" by MAXDESIGN-3D (https://sketchfab.com/MAXDESIGN)
- "Bus Stop" by evtushenko (https://sketchfab.com/evtushenko)
- "Landmine sign" by AbouAli (https://sketchfab.com/abouali), the danger signs before the chase

Sound effects and particle sprites: Kenney (https://kenney.nl) Impact Sounds, Interface Sounds, RPG Audio and
Particle Pack, CC0. Converted to m4a in `assets/sounds/` and to `src/game/three/particleTextures.ts`.

Music, Charbaman, the people, the buildings, monuments, stalls and trees, the cats, pigeons and gulls were made for the game.

The 200 dirham note is "200Dhs Moroccan money" by lordmehemedz (https://sketchfab.com/lordmehemedz), under the
Sketchfab Standard license (allowed inside a game, not for redistribution as a model).

## Code map

- `src/game/engine.ts` game rules: physics, collisions, track generation, chase
- `src/game/three/scene.ts` 3D renderer: camera, curved street, skyline, pooled props, giant bottle
- `src/game/three/hero.ts` skinned hero: blends his animation clips
- `src/game/three/morocco/` the Blender models, and per city what stands in the street and in which colours (`city.ts`)
- `src/game/three/props.ts` obstacles, bottles, traffic, animals and far landmarks
- `src/game/sprites.tsx` 2D bottle icon used in menus and the HUD
- `src/game/cities.ts` stage definitions
- `src/game/progression.ts` stars, suits, daily challenges and achievements (pure functions)
- `src/screens/*` title, city select, game, results, suit shop, achievements, leaderboard, how to play, settings, about
- `src/i18n.ts` English, French and Arabic text
- `src/services/` local save and settings, Firebase scores, name filter, sound effects and music
- `src/config.ts` release settings (contact address)
- `scripts/` Blender models (`blender/`), model baking, music, tests
