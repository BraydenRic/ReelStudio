"use client";

import { getApps, initializeApp, type FirebaseApp } from "firebase/app";
import { getAuth, GoogleAuthProvider, type Auth } from "firebase/auth";

export interface PublicFirebaseConfig {
  apiKey: string;
  authDomain: string;
  projectId: string;
  appId: string;
}

export function getFirebaseClient(config: PublicFirebaseConfig): {
  app: FirebaseApp;
  auth: Auth;
  googleProvider: GoogleAuthProvider;
} {
  const existing = getApps();
  const app = existing.length > 0 ? existing[0] : initializeApp(config);
  const auth = getAuth(app);
  const googleProvider = new GoogleAuthProvider();
  googleProvider.setCustomParameters({ prompt: "select_account" });
  return { app, auth, googleProvider };
}
