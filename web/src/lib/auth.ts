import { AuthError, createClient, type SupabaseClient, type User } from "@supabase/supabase-js";
import { useEffect, useState } from "react";

const URL = process.env.NEXT_PUBLIC_SUPABASE_URL;
const PUBLISHABLE_KEY = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;
const REMEMBER_KEY = "traceward-remember";

const MESSAGES: Record<string, string> = {
  invalid_credentials: "The email or password is not correct.",
  user_already_exists: "This email already has an account. Log in instead.",
  email_exists: "This email already has an account. Log in instead.",
  otp_expired: "This code is wrong or has expired. Check it or send a new one.",
  weak_password: "Choose a stronger password, with letters and numbers.",
  same_password: "Choose a password you have not used here before.",
  signup_disabled: "Registration is closed at the moment.",
  email_address_invalid: "Enter a valid email address.",
  email_address_not_authorized: "We cannot send email to this address yet.",
  over_email_send_rate_limit: "Too many emails were requested. Wait a while and try again.",
  over_request_rate_limit: "Too many tries. Wait a few minutes and try again.",
};

const isAuthConfigured = Boolean(URL && PUBLISHABLE_KEY);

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

function getAuth() {
  if (!URL || !PUBLISHABLE_KEY) {
    throw new Error("Login is not set up on this website yet.");
  }
  client ??= createClient(URL, PUBLISHABLE_KEY, { auth: { storage: sessionStore } });
  return client.auth;
}

function check({ error }: { error: AuthError | null }) {
  if (error) throw error;
}

function setRemembered(isRemembered: boolean) {
  if (isRemembered) localStorage.setItem(REMEMBER_KEY, "1");
  else localStorage.removeItem(REMEMBER_KEY);
}

export function describeAuthError(error: unknown): string {
  if (error instanceof AuthError) {
    return MESSAGES[error.code ?? ""] ?? "Something went wrong. Check your connection and try again.";
  }
  return error instanceof Error ? error.message : "Something went wrong. Try again.";
}

export function isUnconfirmed(error: unknown): boolean {
  return error instanceof AuthError && error.code === "email_not_confirmed";
}

export async function logIn(email: string, password: string, isRemembered: boolean) {
  setRemembered(isRemembered);
  check(await getAuth().signInWithPassword({ email, password }));
}

export async function register(name: string, email: string, password: string) {
  setRemembered(false);
  check(await getAuth().signUp({ email, password, options: { data: { name } } }));
}

export async function sendSignupCode(email: string) {
  check(await getAuth().resend({ type: "signup", email }));
}

export async function sendResetCode(email: string) {
  setRemembered(false);
  check(await getAuth().resetPasswordForEmail(email));
}

export async function verifyCode(email: string, token: string, type: "email" | "recovery") {
  check(await getAuth().verifyOtp({ email, token, type }));
}

export async function setPassword(password: string) {
  check(await getAuth().updateUser({ password }));
}

export async function logOut() {
  check(await getAuth().signOut({ scope: "local" }));
}

export function useUser(): User | null {
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    if (!isAuthConfigured) return;
    const { data } = getAuth().onAuthStateChange((_event, session) => setUser(session?.user ?? null));
    return () => data.subscription.unsubscribe();
  }, []);

  return user;
}
