"use client";

import { UserRound } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { register, sendSignupCode } from "@/lib/auth";
import { AuthForm } from "./auth-form";
import { CodeForm } from "./code-form";
import { EmailField, Field, PasswordField } from "./fields";

export function RegisterForm() {
  const router = useRouter();
  const [email, setEmail] = useState<string>();

  async function submit(values: FormData) {
    const newEmail = String(values.get("email"));
    await register(String(values.get("name")).trim(), newEmail, String(values.get("password")));
    setEmail(newEmail);
  }

  if (email) {
    return <CodeForm email={email} type="email" onResend={sendSignupCode} onVerified={() => router.push("/dashboard/analyze")} />;
  }
  return (
    <AuthForm
      title="Create your account"
      text="We will email you a code to confirm it"
      submitLabel="Create account"
      onSubmit={submit}
      footer={
        <>
          Already have an account?{" "}
          <Link href="/login" className="font-semibold text-white underline underline-offset-4">
            Log in
          </Link>
          <p className="mt-3 text-sm">
            See how we use your data in the{" "}
            <Link href="/privacy" className="underline underline-offset-4">
              privacy policy
            </Link>
          </p>
        </>
      }
    >
      <Field
        label="Name"
        icon={UserRound}
        name="name"
        autoComplete="name"
        maxLength={80}
        placeholder="Enter your name"
      />
      <EmailField />
      <PasswordField isNew />
    </AuthForm>
  );
}
