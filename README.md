# Charbaman

An orange, Moroccan take on the 1999 PS1 auto-runner *Pepsiman*, built with Expo for iOS and Android.
Charbaman runs through Casablanca, Safi, Marrakech, Fes and Tangier collecting Charba bottles, and every city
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
- Obstacles: crates of oranges (jump), market awnings (slide), petit taxis, grand taxis, police vans, scooters,
  donkey carts
- Street life: cheering kids, a strolling old man, cats, chickens, pigeons, gulls over the port cities, bus stops,
  tea tables, fruit and spice stalls in the souks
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

## 3D hero model

Charbaman is built from three.js primitives in `src/game/three/hero.ts`: a chunky cartoon runner in a tracksuit
with white stripes, a red fez with a swinging tassel, sport shades and a moustache, white gloves and sneakers,
a khatam (eight-point star) on the chest and a cape with a gold hem that streams back with speed. Each limb is
one merged, vertex-coloured mesh on a joint (about twenty draw calls, toon shading, nothing to decode at load).
Suits recolour the vertex colours (`dressHero`). Running, jumping, landing, sliding and skating are posed in
code and blend into each other; the cape and tassel are simulated every frame.

## Backdrop

`src/game/three/backdrop.ts` builds each city's far background: two hazy rows of medina rooftops (parapets,
domes, little minarets, water tanks), far hills for inland cities, the sun or the moon and stars, and drifting
clouds, merged into a few draw calls.

## Animated props

The old man, the donkey and the chickens are baked as a few poses of one mesh with one texture, and the game
blends between them (morph targets). Pose the skinned model at a few times with `skin-to-static.py`, then bake
the first pose and pass the rest with `--frames`:

```bash
for i in 0 1 2 3 4 5 6 7; do python3 scripts/skin-to-static.py walk.glb /tmp/walk$i.glb 0 $(python3 -c "print(0.36 + $i * 0.18)"); done
python3 scripts/bake-model.py /tmp/walk0.glb src/game/three/models/oldMan.ts OLD_MAN --tris 1500 --atlas 512 \
  --quality 90 --lift 1.25 --lock-xz --frames /tmp/walk{1,2,3,4,5,6,7}.glb
```

`--lock-xz` keeps a walk on the spot; the game moves the walker instead, at the clip's own speed so the feet
don't slide (`OLD_MAN_CYCLE` in `props.ts`). For models with an interior behind the bodywork (the police van),
add `--outside`; for scan-like textures with dark speckle, `--denoise`.

Cats, pigeons, gulls and street lamps are built from simple shapes in `props.ts` and move their own parts. The
non-commercial and ripped models they replaced are parked in `extras/noncommercial-models/` and are not shipped.

## Music

`python3 scripts/compose-music.py assets/music` writes the two loops: a chiptune lead in the Hijaz scale over a
darbuka maqsum rhythm, with Gnawa qraqeb in the run theme. They are original, so they are free to ship.

## Credits

- Hero: "Casual LowPoly Male Rig T-pose" and "Male Running (20 frames loop)" by Denys Almaral
  (https://sketchfab.com/denysalmaral), Sketchfab Standard licence (fine inside the game, not to be shared as
  separate model files). The hero is built in code (`src/game/three/hero.ts`).

- Taxi: "Hong Kong Taxi" (https://sketchfab.com/3d-models/hong-kong-taxi-b4e5ecc01a6e41e9a383302e728c8535)
  by Goedude (https://sketchfab.com/Goedude), licensed under CC-BY-4.0. Decimated and recoloured per city
  with `scripts/convert-taxi.py`.

The other models were simplified and their textures baked into small atlases with `scripts/bake-model.py`
(files in `src/game/three/models/`). All are licensed under CC-BY-4.0 and come from Sketchfab:

- "Hassan II Mosque: Casablanca Architectural", "Casablanca Derby House: Wydad & Raja Culture",
  "Moroccan Popular House - Casablanca Style", "Old Moroccan Neighborhood House - Detailed Asset" and
  "morocco house high quality" by abdlilah ben (https://sketchfab.com/m152027350)
- "Hassan Tower - Rabat, Morocco" by Ysn.Aitaddi (https://sketchfab.com/Ysn.Aitaddi), used as the Marrakech skyline tower
- "Moroccan City Gate (Bab)", "Moroccan Mixed Facade" and "Moroccan Boy" (Stylized Tier I) by Mrigua Mohamed (https://sketchfab.com/mrigua)
- "Moroccan culture" by medbunz (https://sketchfab.com/medbunz), city walls
- "dacia lodgy 2024 moroccan" by abdelghani.0 (https://sketchfab.com/abdelghani.0), repainted as a grand taxi
- "Moroccan National Police Car Low Poly Game Ready" by FF 3DMODEL (https://sketchfab.com/threedjaj)
- "Stylized Palm Tree" by KrazzyElf (https://sketchfab.com/KrazzyElf)
- "Maple tree" by atrodler (https://sketchfab.com/atrodler)
- "A Moroccan style table" by A9908244 (https://sketchfab.com/A9908244)
- "Low Poly Apple box" by Pixxellab (https://sketchfab.com/Pixxellab), recoloured
- "A bottle juice" by Spacesea (https://sketchfab.com/-Spacesea-), used as the Charba bottle

- "Traditional Moroccan Terracotta Tagine" by laabidate (https://sketchfab.com/laabidate)
- "Majmar - Stylized Prop Tier I" by Mrigua Mohamed (https://sketchfab.com/mrigua)
- "fruit market stall" by Isa_van_den_Bosch (https://sketchfab.com/Isa_van_den_Bosch)
- "Realistic Animated Donkey 3D Model" by WildMesh 3D (https://sketchfab.com/WildMesh_3D), its `H_Walk` clip baked
  as 8 poses
- "Chicken" by MAXDESIGN-3D (https://sketchfab.com/MAXDESIGN)
- "Bus Stop" by evtushenko (https://sketchfab.com/evtushenko)
- "Landmine sign" by AbouAli (https://sketchfab.com/abouali), the danger signs before the chase
- "Indian Old man walking" by anandmohan662 (https://sketchfab.com/anandmohan662)
- "Spice Market" by zeroual.elmehdi (https://sketchfab.com/zeroual.elmehdi), in the Marrakech and Fes souks

Sound effects and particle sprites: Kenney (https://kenney.nl) Impact Sounds, Interface Sounds, RPG Audio and
Particle Pack, CC0. Converted to m4a in `assets/sounds/` and to `src/game/three/particleTextures.ts`.

Music, the suit, the cats, pigeons, gulls and street lamps were made for the game.

The 200 dirham note is "200Dhs Moroccan money" by lordmehemedz (https://sketchfab.com/lordmehemedz), under the
Sketchfab Standard license (allowed inside a game, not for redistribution as a model).

## Code map

- `src/game/engine.ts` game rules: physics, collisions, track generation, chase
- `src/game/three/scene.ts` 3D renderer: camera, curved street, skyline, pooled props, giant bottle
- `src/game/three/hero.ts` skinned hero: the run clip blended with code-posed jumps, slides and skating
- `src/game/three/props.ts` obstacles, bottles, houses, street life and landmarks
- `src/game/sprites.tsx` 2D bottle icon used in menus and the HUD
- `src/game/cities.ts` stage definitions
- `src/game/progression.ts` stars, suits, daily challenges and achievements (pure functions)
- `src/screens/*` title, city select, game, results, suit shop, achievements, leaderboard, how to play, settings, about
- `src/i18n.ts` English, French and Arabic text
- `src/services/` local save and settings, Firebase scores, name filter, sound effects and music
- `src/config.ts` release settings (contact address)
- `scripts/` model baking, hero building, music, tests
