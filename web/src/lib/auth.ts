import { AuthError, type User } from "@supabase/supabase-js";
import { useEffect, useState } from "react";
import { getSupabase, isSupabaseConfigured, setRemembered } from "./supabase";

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

function getAuth() {
  return getSupabase().auth;
}

function check({ error }: { error: AuthError | null }) {
  if (error) throw error;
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

/** The logged-in user, null for a visitor, or undefined while this is not known yet. */
export function useUser(): User | null | undefined {
  const [user, setUser] = useState<User | null | undefined>(isSupabaseConfigured ? undefined : null);

  useEffect(() => {
    if (!isSupabaseConfigured) return;
    const { data } = getAuth().onAuthStateChange((_event, session) => setUser(session?.user ?? null));
    return () => data.subscription.unsubscribe();
  }, []);

  return user;
}
