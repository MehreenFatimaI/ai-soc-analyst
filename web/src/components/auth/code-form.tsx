"use client";

import { KeyRound } from "lucide-react";
import { useEffect, useState } from "react";
import { describeAuthError, verifyCode } from "@/lib/auth";
import { AuthForm } from "./auth-form";
import { Field } from "./fields";

const RESEND_SECONDS = 60;

interface CodeFormProps {
  email: string;
  type: "email" | "recovery";
  onResend: (email: string) => Promise<void>;
  onVerified: () => void;
}

function ResendButton({ onResend }: { onResend: () => Promise<void> }) {
  const [secondsLeft, setSecondsLeft] = useState(RESEND_SECONDS);
  const [error, setError] = useState<string>();

  useEffect(() => {
    if (!secondsLeft) return;
    const timer = setTimeout(() => setSecondsLeft(secondsLeft - 1), 1000);
    return () => clearTimeout(timer);
  }, [secondsLeft]);

  async function resend() {
    setSecondsLeft(RESEND_SECONDS);
    setError(undefined);
    try {
      await onResend();
    } catch (reason) {
      setError(describeAuthError(reason));
    }
  }

  return (
    <>
      <button
        type="button"
        disabled={secondsLeft > 0}
        onClick={() => void resend()}
        className="cursor-pointer rounded-md font-semibold text-white underline underline-offset-4 disabled:cursor-default disabled:font-normal disabled:text-white/75 disabled:no-underline"
      >
        {secondsLeft ? `Send a new code in ${secondsLeft} seconds` : "Send a new code"}
      </button>
      <p role="alert" className="mt-2 text-high empty:hidden">
        {error}
      </p>
    </>
  );
}

export function CodeForm({ email, type, onResend, onVerified }: CodeFormProps) {
  async function submit(values: FormData) {
    await verifyCode(email, String(values.get("code")).trim(), type);
    onVerified();
  }

  return (
    <AuthForm
      title="Enter your code"
      text={
        <>
          If <span className="font-semibold wrap-anywhere text-white">{email}</span> can be used here, a code is on its
          way to it.
        </>
      }
      submitLabel="Confirm code"
      onSubmit={submit}
      footer={<ResendButton onResend={() => onResend(email)} />}
    >
      <Field
        label="Code from the email"
        icon={KeyRound}
        name="code"
        inputMode="numeric"
        autoComplete="one-time-code"
        pattern="[0-9]{6,10}"
        title="The code has only numbers"
        placeholder="Numbers only"
        autoFocus
      />
    </AuthForm>
  );
}
