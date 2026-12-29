"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { DASHBOARD_PATH } from "@/components/site/links";
import { isUnconfirmed, logIn, sendSignupCode } from "@/lib/auth";
import { AuthForm } from "./auth-form";
import { CodeForm } from "./code-form";
import { EmailField, PasswordField } from "./fields";

export function LoginForm() {
  const router = useRouter();
  const [unconfirmedEmail, setUnconfirmedEmail] = useState<string>();
  const openApp = () => router.push(DASHBOARD_PATH);

  async function submit(values: FormData) {
    const email = String(values.get("email"));
    try {
      await logIn(email, String(values.get("password")), values.has("remember"));
      openApp();
    } catch (error) {
      if (!isUnconfirmed(error)) throw error;
      await sendSignupCode(email);
      setUnconfirmedEmail(email);
    }
  }

  if (unconfirmedEmail) {
    return <CodeForm email={unconfirmedEmail} type="email" onResend={sendSignupCode} onVerified={openApp} />;
  }
  return (
    <AuthForm
      title="Welcome to TraceWard AI"
      text="Log in to your account"
      submitLabel="Log in"
      onSubmit={submit}
      footer={
        <>
          New here?{" "}
          <Link href="/register" className="font-semibold text-white underline underline-offset-4">
            Create an account
          </Link>
        </>
      }
    >
      <EmailField />
      <PasswordField />
      <div className="flex flex-wrap items-center justify-between gap-3">
        <label className="flex cursor-pointer items-center gap-2">
          <input type="checkbox" name="remember" className="size-4 accent-ocean" />
          Remember me
        </label>
        <Link href="/forgot-password" className="rounded-md underline-offset-4 hover:underline">
          I forgot my password
        </Link>
      </div>
    </AuthForm>
  );
}
