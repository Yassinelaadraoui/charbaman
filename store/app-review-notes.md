# App Review reply (Guideline 2.1, Information Needed)

Paste the reply below in App Store Connect › App Review (Resolution Center) **and** in
App Store Connect › your app › App Review Information › Notes. Attach the screen recording to the reply.

---

**1. Screen recording**
Attached. It was recorded on an iPhone running the latest iOS. It starts at launch and shows: the title screen, a
full Casablanca run, the results screen, posting a score to the online leaderboard, and reporting and blocking a
leaderboard name. The app has no accounts or login, and nothing to buy.

**2. Purpose and audience**
Charbaman is an arcade endless-runner set in Moroccan cities (Casablanca, Rabat, Marrakech, Fes, Chefchaouen,
Tangier and others). The player steers a hero through the streets, jumps and slides past obstacles, collects
bottles for points, and escapes a giant rolling bottle at the end of each city. It is for casual players aged 9 and
up who want short, replayable runs with a local, Moroccan setting. The game is in English, French and Arabic.

**3. How to access the main features**
No login, account or sample files are needed.
- Tap **Play the Cities**, then **Casablanca**, to start the first stage. Drag left and right to steer, swipe up (or tap) to
  jump, and swipe down to slide. Each city you finish unlocks the next one.
- **Endless Run** is on the title screen.
- After a run, the results screen lets the player type a nickname and tap **Post score** to send it to the
  online leaderboard. **Leaderboard** on the title screen shows the top scores for each city.
- **User-generated content (nicknames):** on the leaderboard, tap any name to choose **Report offensive name**,
  **Report impossible score** or **Block this player**. A blocked or reported name is hidden on that device at once. Reports reach
  the developer, who reviews them every day and removes offending entries within 24 hours.
- Suits (bought with bottles collected in the game, never with money), daily challenges and achievements are
  on the title screen. Settings has sound, music, vibration, graphics quality and language.

**4. External services**
- Google Firebase Cloud Firestore stores the online leaderboard (the nickname, score and bottle count a player
  chooses to post) and the reports players send. No other third-party services are used. There is no
  authentication, analytics, advertising, payment processor or AI service.

**5. Regional differences**
The app works the same in every region. Only the language changes, following the device setting or the
choice in Settings.

**6. Regulated industry or third-party material**
Not applicable. The app is not in a regulated industry. All characters, art, music and names are original, and
"Charba" is a fictional drink.

**7. In-App Purchase**
None. The app is free, with no in-app purchases and no ads.

---

## Recording script (iPhone, latest iOS)

Use a production build, from TestFlight or the App Store review build, not Expo Go. Start the recording from
Control Center › Screen Recording, then:

1. Start with the home screen showing, then tap the Charbaman icon so the launch is recorded.
2. On the title screen, tap Play the Cities › Casablanca. Play through to the results screen. Dying early
   is fine.
3. Type a nickname and tap Post score.
4. Open Leaderboard and tap a name, then Report offensive name. Show the name disappear.
5. Tap another name, then Block this player. Show it disappear.
6. Open Settings and show the language switch and Settings › About › Privacy.
7. Stop recording. Keep it under about 3 minutes.

Do this **after** the Firestore rules with the `reports` collection are deployed
(`npx firebase-tools deploy --only firestore:rules --project charbaman-game`). Until then, step 4 shows an error.
