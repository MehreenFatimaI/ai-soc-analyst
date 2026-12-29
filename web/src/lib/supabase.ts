import { createClient, type SupabaseClient } from "@supabase/supabase-js";

const PROJECT_URL = process.env.NEXT_PUBLIC_SUPABASE_URL;
const PUBLISHABLE_KEY = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;
const REMEMBER_KEY = "traceward-remember";

export const isSupabaseConfigured = Boolean(PROJECT_URL && PUBLISHABLE_KEY);

// Without "remember me" the session lives in sessionStorage, so it ends with the browser tab.
const sessionStore = {
  getItem: (key: string) => sessionStorage.getItem(key) ?? localStorage.getItem(key),
  setItem: (key: string, value: string) => {
    const isRemembered = localStorage.getItem(REMEMBER_KEY) !== null;
    (isRemembered ? sessionStorage : localStorage).removeItem(key);
    (isRemembered ? localStorage : sessionStorage).setItem(key, value);
  },
  removeItem: (key: string) => {
    sessionStorage.removeItem(key);
    localStorage.removeItem(key);
  },
};

let client: SupabaseClient | undefined;

export function getSupabase(): SupabaseClient {
  if (!PROJECT_URL || !PUBLISHABLE_KEY) {
    throw new Error("Login is not set up on this website yet.");
  }
  client ??= createClient(PROJECT_URL, PUBLISHABLE_KEY, { auth: { storage: sessionStore } });
  return client;
}

export function setRemembered(isRemembered: boolean) {
  if (isRemembered) localStorage.setItem(REMEMBER_KEY, "1");
  else localStorage.removeItem(REMEMBER_KEY);
}
