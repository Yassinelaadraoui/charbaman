# Releasing Charbaman

The game, its store configuration and its store listing are ready. These steps need your accounts, your
devices or your decisions, so only you can do them. Do them in order; each takes minutes, except the store
reviews.

## 1. Contact address and privacy policy

Done: the contact address is in `src/config.ts` (shown in Settings › About › Privacy) and `public/privacy-policy.html`.
Change it in both places if it ever moves. The policy is live at https://charbaman-game.web.app/privacy-policy.html and
goes up with every `npm run deploy:web`.

## 2. Accounts

- Expo account (free): https://expo.dev/signup
- Apple Developer Program ($99 a year): https://developer.apple.com/programs/
- Google Play Console ($25 once): https://play.google.com/console/signup

Google Play note: new personal developer accounts must run a **closed test with at least 12 testers for 14
days** before they can publish to production. Start that as soon as you have a build (step 5).

## 3. EAS

Done: the project is linked (`projectId` and `owner` are in `app.json`). On a new computer, sign in with
`npx eas-cli@latest login`.

The bundle identifier and package name are `com.yassine.charbaman` (in `app.json`). They can never change after
the first upload, so change them now if you want a different one.

## 4. Online leaderboard

Done: it runs on its own Firebase project, `charbaman-game`, whose public web config is built in (README › Firebase
leaderboard). Answer the privacy questionnaires with the leaderboard on. To move it to another project:

1. Create a Firebase project, add a Web app, enable Cloud Firestore (README › Firebase leaderboard).
2. Deploy the rules: `npx firebase-tools deploy --only firestore:rules`.
3. Give the builds the config. Local `.env` files are not uploaded to EAS, so add each value from `.env.example`
   as an EAS environment variable (plain text, it is a public web config):
   `npx eas-cli@latest env:create --environment production --name EXPO_PUBLIC_FIREBASE_API_KEY --value ...`
   (repeat for each variable, and for `preview` too).

### Reports and blocking (App Store guideline 1.2)

Players tap a leaderboard name to report it (offensive name or impossible score) or block it. Blocking and
reporting hide that name on their phone at once (saved with their progress). Reports are written to the `reports`
collection, which the app cannot read. Apple expects reports to be acted on within 24 hours:

1. After changing `firebase/firestore.rules`, deploy them: `npx firebase-tools deploy --only firestore:rules --project charbaman-game`
   (or `npm run deploy:web`, which also deploys the website). Until then reports fail and only the block works.
2. Check Firebase console › Firestore › `reports` daily. Each report has `mode` and `scoreId`: delete
   `leaderboards/{mode}/scores/{scoreId}` if the name is offensive or the score is impossible, then delete the report.

## 5. Test builds on real phones

So far the game has been tested in the web build and by the headless bot (`npm test`), not on a phone.

**Quickest check, no accounts needed (10 minutes).** Install the free *Expo Go* app on your phone, then on your
computer, in your copy of the project:

```bash
git pull                      # get the latest code from GitHub
npm install
npx expo start                # shows a QR code
```

Scan the QR code with the phone's camera (iPhone) or from inside Expo Go (Android), with the phone on the same
Wi-Fi as the computer. The whole game runs this way; only the store rating prompt and, later, Game Center / Play
Games need a real build.

**Installable test builds** (needs the Expo account from step 3; the first build takes 15 to 30 minutes on Expo's
servers, and the free plan is enough):

```bash
npx eas-cli@latest build --profile preview --platform android   # an APK you can install directly
npx eas-cli@latest build --profile preview --platform ios       # needs your iPhone registered: eas device:create
```

Check on at least one older Android phone and one iPhone:

- [ ] Music starts on the title screen; sound, music and vibration switches work and are remembered
- [ ] A whole city plays smoothly; try Settings › Graphics › Fast on the older phone
- [ ] Locking the phone or getting a call pauses the run; the back button pauses it on Android
- [ ] The HUD clears the notch and the home bar
- [ ] French and Arabic read correctly (Settings › Language)
- [ ] Posting a score works (if Firebase is on)
- [ ] The new streets run smoothly: the redesign has more buildings and people than before and was only timed on a computer
- [ ] The Marrakech police-van chase and the Rabat night stage run smoothly (they are the heaviest scenes)
- [ ] Suits, daily challenges and achievements survive closing and reopening the app
- [ ] No warnings flood the logs (`npx expo start`, then open the build); the earlier expo-gl warnings are silenced

## 6. Production builds and submission

Android builds up to 3 have the old look. Use build 4 (4 December 2026) or later, which matches the icon and screenshots.

```bash
npx eas-cli@latest build --profile production --platform all
npx eas-cli@latest submit --platform ios       # uploads to App Store Connect / TestFlight
npx eas-cli@latest submit --platform android   # uploads to the Play internal track (see eas.json)
```

Version numbers are managed by EAS (`appVersionSource: remote`, `autoIncrement`), so each production build gets a
new build number automatically. Raise `version` in `app.json` for each public update.

## 7. Store pages

Everything to paste is in `store/listing.md`: names, subtitles, descriptions and keywords in English, French and
Arabic (all within the limits), plus the answers for the age rating, App Privacy and Data safety forms.
Every image the stores ask for is listed in `store/README.md`: screenshots in `store/screenshots/`, icons in
`store/ios/` and `store/android/`, the Play feature graphic in `store/android/feature-graphic.png`.

App Review notes: "No login required. Tap Play the Cities, then Casablanca."

## 8. Things worth a second look before launch

- **Names and brands.** "Charba" and the hero are original, and the game is inspired by the 1999 game Pepsiman
  without using its name or art. The hero is our own model (orange djellaba, red fez, a green
  zellige star), with nothing left of the silver suit or the round emblem of the old drawing. If "Charba" is, or becomes, a real drink brand in Morocco, check with them.
- **The 200 dirham note** is a stylised 3D model of real currency; banknote images are usually fine in games, but
  you can swap it for a generic coin pile if you prefer to avoid the question.
- **The danger signs** before each chase use a real landmine-warning design (skull and "خطر ألغام"). Given the real
  minefields in the south of Morocco, you may want a lighter sign (for example "Attention: bouteille géante !").
- **Non-commercial models** (cat, pigeon, seagull) and the ripped lamppost are no longer in the game; they are
  parked in `extras/noncommercial-models/` in case you get a commercial licence later.
- **Expo Router.** The project template recommends Expo Router; this game uses a simple screen switch in
  `App.tsx`, which is all a game of this size needs. There is no need to migrate before launch.

## 9. Game Center and Google Play Games (optional, after launch is fine)

The game already has its own achievements (Title screen › Achievements) and keeps them on the phone. Showing them in
Game Center and Google Play Games as well needs your developer accounts and a native module, so it is prepared but
not switched on. All the code has to do is call `connectPlatformAchievements` in `src/services/achievements.ts`.

1. **Create the achievements in both stores** with these ids, names and descriptions (English text is in
   `src/i18n.ts`, keys `ach.<id>.name` / `.desc`; points and icons are up to you):
   `first_clear`, `three_stars`, `all_cities`, `all_stars`, `combo_max`, `close_calls`, `bottles_1000`,
   `bottles_10000`, `endless_2000`, `first_suit`, `all_suits`, `dailies_10`.
   - App Store Connect › your app › Services › Game Center: turn Game Center on, add each achievement, and a
     leaderboard per city if you want them (ids `casablanca`, `rabat`, … , `endless`).
   - Play Console › Grow users › Play Games Services › Setup: create the Play Games project, link a Google Cloud
     project, add the achievements. Google gives each one its own id (like `CgkI…`); note them down, the code needs
     a table from our id to Google's.
2. **Add a native module.** Neither works in Expo Go. Pick a maintained React Native library for Game Center and
   for Play Games Services that has an Expo config plugin, add it with `npx expo install`, then build a
   development client: `npx eas-cli@latest build --profile development --platform all` (add a `development`
   profile with `"developmentClient": true` to `eas.json`). Ask Claude to wire it up once you have picked one and
   created the achievements; the change is small and contained in `src/services/achievements.ts` and `App.tsx`.
3. **Test** with a sandbox Game Center account on the iPhone and a tester account on the Play Games project, then
   publish the achievements in both consoles (they stay hidden until you do).
