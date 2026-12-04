# Store assets

Everything App Store Connect and the Google Play Console ask for, in one place. Texts to paste are in
[`listing.md`](listing.md). All pictures come from the game itself: the hero is the Blender model that runs in it,
and the screenshots are taken from the real web build, so one command carries a change everywhere (see Rebuilding).

## Logo (`store/logo/`)

| File | Use |
| --- | --- |
| `logo-stacked.png` (1800 × 1500) | Main logo: badge above the wordmark |
| `logo-horizontal.png` (2277 × 600) | Banners, website header |
| `logo-mark-1024.png` | The round badge on its own (avatars, social profile pictures) |
| `logo-wordmark.png`, `svg/logo-wordmark.svg` | The name only; the SVG scales to any size and needs no fonts |
| `hero.png` | Charbaman, full height, on a transparent ground |

**Design notes.** Charbaman holds up a fresh Charba in front of a khatam, the eight-point star of Moroccan tilework,
on the orange sunburst of the title screen. The icon is cropped to what still reads at 60 px: the red fez, the shades,
the moustache and the bottle. A cream outline lifts his orange djellaba off the orange ground. The wordmark is Inter
Black Italic in white with a dark-brown outline, with "شربة مان" underneath. Colours come from `src/theme.ts`.

## Apple App Store

| Asset | File | Notes |
| --- | --- | --- |
| App icon 1024 × 1024 | `store/ios/app-icon-1024.png` | RGB, no transparency, square corners (iOS rounds them). Same image as `assets/icon.png`, which EAS builds into the app. |
| iPhone 6.9" screenshots | `store/screenshots/ios-6.7/` (English), `ios-6.7-fr/`, `ios-6.7-ar/` | 1290 × 2796, accepted in the 6.9" slot; App Store Connect scales them down for smaller iPhones. |
| iPad screenshots | not needed | `ios.supportsTablet` is `false` in `app.json`, so the app is iPhone-only. |

## Google Play

| Asset | File | Notes |
| --- | --- | --- |
| Hi-res icon 512 × 512 | `store/android/play-icon-512.png` | 32-bit PNG, full square (Play applies its own mask) |
| Feature graphic 1024 × 500 | `store/android/feature-graphic.png` | Required |
| Phone screenshots | `store/screenshots/android-phone/` | 1080 × 1920 (9:16), 8 shots, the most Play takes |
| Adaptive icon layers | `assets/android-icon-foreground.png`, `-background.png`, `-monochrome.png` | 1024 × 1024, wired up in `app.json`. His face and the bottle stay inside the 66 % safe circle. The monochrome layer is used for Android 13 themed icons. |

## In the app (`assets/`, referenced by `app.json`)

- `icon.png` (iOS and fallback icon), the three `android-icon-*` layers, `splash-icon.png` (the badge on the
  orange `#FF7A00` splash), `favicon.png` (web).

## Rebuilding

```bash
blender -b --python scripts/blender/hero.py -- --brand   # only if the hero's model changed: renders store/logo/hero.png
bash scripts/brand/build.sh                              # everything; add --icons to skip the screenshots
```

It needs Python with pillow and numpy, Chrome, and `playwright-core` (`npm i --no-save playwright-core`). To change
where a screenshot is taken, edit `SHOTS` in `scripts/brand/screenshots.js`.

Optional: Play also accepts a 7" and 10" tablet set and a promo video; neither is required.
