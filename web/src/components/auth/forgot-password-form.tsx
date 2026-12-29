"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { DASHBOARD_PATH } from "@/components/site/links";
import { sendResetCode, setPassword } from "@/lib/auth";
import { AuthForm } from "./auth-form";
import { CodeForm } from "./code-form";
import { EmailField, PasswordField } from "./fields";

export function ForgotPasswordForm() {
  const router = useRouter();
  const [email, setEmail] = useState<string>();
  const [isVerified, setIsVerified] = useState(false);

  async function requestCode(values: FormData) {
    const accountEmail = String(values.get("email"));
    await sendResetCode(accountEmail);
    setEmail(accountEmail);
  }

  async function savePassword(values: FormData) {
    await setPassword(String(values.get("password")));
    router.push(DASHBOARD_PATH);
  }

  if (isVerified) {
    return (
      <AuthForm
        title="Choose a new password"
        text="You will be logged in after this"
        submitLabel="Save password"
        onSubmit={savePassword}
      >
        <PasswordField label="New password" isNew />
      </AuthForm>
    );
  }
  if (email) {
    return <CodeForm email={email} type="recovery" onResend={sendResetCode} onVerified={() => setIsVerified(true)} />;
  }
  return (
    <AuthForm
      title="Forgot your password?"
      text="Enter your email and we will send you a code"
      submitLabel="Send code"
      onSubmit={requestCode}
      footer={
        <Link href="/login" className="font-semibold text-white underline underline-offset-4">
          Back to login
        </Link>
      }
    >
      <EmailField />
    </AuthForm>
  );
}
