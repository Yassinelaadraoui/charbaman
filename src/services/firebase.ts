import { FirebaseApp, getApps, initializeApp } from 'firebase/app';
import {
  Firestore,
  addDoc,
  collection,
  getDocs,
  initializeFirestore,
  limit,
  orderBy,
  query,
  serverTimestamp,
} from 'firebase/firestore';
import type { ScoreEntry } from './storage';

// Defaults to the charbaman-game project. These are public client keys; access is controlled by
// firebase/firestore.rules. Set the EXPO_PUBLIC_ vars (see .env.example) to use another project: they are
// inlined at build time, so they must be read with dot access. Override all of them together.
const config = {
  apiKey: process.env.EXPO_PUBLIC_FIREBASE_API_KEY || 'AIzaSyCjVJRNJ-M3HEykRptDbo6X3VVMddI32H8',
  authDomain: process.env.EXPO_PUBLIC_FIREBASE_AUTH_DOMAIN || 'charbaman-game.firebaseapp.com',
  projectId: process.env.EXPO_PUBLIC_FIREBASE_PROJECT_ID || 'charbaman-game',
  storageBucket: process.env.EXPO_PUBLIC_FIREBASE_STORAGE_BUCKET || 'charbaman-game.firebasestorage.app',
  messagingSenderId: process.env.EXPO_PUBLIC_FIREBASE_MESSAGING_SENDER_ID || '152437913027',
  appId: process.env.EXPO_PUBLIC_FIREBASE_APP_ID || '1:152437913027:web:831104854ca349783e7976',
};

export const firebaseEnabled = Boolean(config.apiKey && config.projectId);

let db: Firestore | null = null;

function getDb(): Firestore | null {
  if (!firebaseEnabled) return null;
  if (db) return db;
  const app: FirebaseApp = getApps()[0] ?? initializeApp(config);
  // Long polling is the most reliable transport inside React Native.
  db = initializeFirestore(app, { experimentalAutoDetectLongPolling: true });
  return db;
}

// One collection per mode (leaderboards/{mode}/scores) so ordering by score
// needs no composite index.
const scoresRef = (d: Firestore, mode: string) => collection(d, 'leaderboards', mode, 'scores');

export async function submitScore(mode: string, entry: ScoreEntry): Promise<boolean> {
  const d = getDb();
  if (!d) return false;
  try {
    await addDoc(scoresRef(d, mode), {
      name: entry.name.slice(0, 16),
      score: Math.floor(entry.score),
      cans: Math.floor(entry.cans),
      createdAt: serverTimestamp(),
    });
    return true;
  } catch (err) {
    console.warn('submitScore failed', err);
    return false;
  }
}

export async function fetchTop(mode: string, count = 20): Promise<ScoreEntry[] | null> {
  const d = getDb();
  if (!d) return null;
  try {
    const snap = await getDocs(query(scoresRef(d, mode), orderBy('score', 'desc'), limit(count)));
    return snap.docs.map((doc) => {
      const v = doc.data();
      return { id: doc.id, name: String(v.name ?? '???'), score: Number(v.score ?? 0), cans: Number(v.cans ?? 0), at: v.createdAt?.toMillis?.() ?? 0 };
    });
  } catch (err) {
    console.warn('fetchTop failed', err);
    return null;
  }
}

export type ReportReason = 'offensive' | 'cheating';

// A player flags a leaderboard name. Reports go to the reports collection, which only the developer can read
// (Firebase console); the score is then removed by hand. The app cannot read, change or delete reports.
export async function reportScore(mode: string, entry: ScoreEntry, reason: ReportReason): Promise<boolean> {
  const d = getDb();
  if (!d || !entry.id) return false;
  try {
    await addDoc(collection(d, 'reports'), {
      mode,
      scoreId: entry.id,
      name: entry.name.slice(0, 16),
      reason,
      createdAt: serverTimestamp(),
    });
    return true;
  } catch (err) {
    console.warn('reportScore failed', err);
    return false;
  }
}
