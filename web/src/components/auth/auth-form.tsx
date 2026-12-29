"use client";

import { useState } from "react";
import { describeAuthError } from "@/lib/auth";

interface AuthFormProps {
  title: string;
  text: React.ReactNode;
  submitLabel: string;
  onSubmit: (values: FormData) => Promise<void>;
  children: React.ReactNode;
  footer?: React.ReactNode;
}

export function AuthForm({ title, text, submitLabel, onSubmit, children, footer }: AuthFormProps) {
  const [error, setError] = useState<string>();
  const [isPending, setIsPending] = useState(false);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    setError(undefined);
    setIsPending(true);
    try {
      await onSubmit(values);
    } catch (reason) {
      setError(describeAuthError(reason));
    } finally {
      setIsPending(false);
    }
  }

  return (
    <div className="rounded-2xl border border-white/10 bg-navy-bright/80 p-6 shadow-2xl shadow-midnight/50 sm:p-9">
      <h1 className="text-center text-2xl font-bold">{title}</h1>
      <p className="mt-1.5 text-center text-white/80">{text}</p>
      <form onSubmit={submit} className="mt-7 space-y-5">
        {children}
        <p role="alert" className="text-high empty:hidden">
          {error}
        </p>
        <button
          type="submit"
          disabled={isPending}
          className="h-12 w-full cursor-pointer rounded-full bg-white font-semibold text-navy transition-colors hover:bg-sky disabled:cursor-not-allowed disabled:opacity-60"
        >
          {isPending ? "Please wait" : submitLabel}
        </button>
      </form>
      {footer && <div className="mt-6 text-center text-white/80">{footer}</div>}
    </div>
  );
}
