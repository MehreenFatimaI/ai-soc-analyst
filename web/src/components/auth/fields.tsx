"use client";

import { Eye, EyeOff, LockKeyhole, type LucideIcon, Mail } from "lucide-react";
import { type InputHTMLAttributes, useId, useState } from "react";

const MIN_PASSWORD_LENGTH = 8;

interface FieldProps extends InputHTMLAttributes<HTMLInputElement> {
  label: string;
  icon: LucideIcon;
  hint?: string;
  action?: React.ReactNode;
}

export function Field({ label, icon: Icon, hint, action, ...input }: FieldProps) {
  const id = useId();
  return (
    <div>
      <label htmlFor={id} className="mb-1.5 block font-semibold">
        {label}
      </label>
      <div className="relative">
        <Icon className="absolute top-4 left-4 size-4 text-white/70" aria-hidden />
        <input
          id={id}
          required
          aria-describedby={hint && `${id}-hint`}
          className="h-12 w-full rounded-lg border border-white/45 bg-navy-deep/60 pr-12 pl-11 text-white placeholder:text-white/60"
          {...input}
        />
        {action}
      </div>
      {hint && (
        <p id={`${id}-hint`} className="mt-1.5 text-sm text-white/75">
          {hint}
        </p>
      )}
    </div>
  );
}

export function EmailField() {
  return (
    <Field label="Email" icon={Mail} name="email" type="email" autoComplete="email" placeholder="Enter your email" />
  );
}

export function PasswordField({ label = "Password", isNew = false }: { label?: string; isNew?: boolean }) {
  const [isVisible, setIsVisible] = useState(false);
  const Icon = isVisible ? EyeOff : Eye;
  return (
    <Field
      label={label}
      icon={LockKeyhole}
      name="password"
      type={isVisible ? "text" : "password"}
      autoComplete={isNew ? "new-password" : "current-password"}
      placeholder={isNew ? "Choose a password" : "Enter your password"}
      minLength={isNew ? MIN_PASSWORD_LENGTH : undefined}
      hint={isNew ? `At least ${MIN_PASSWORD_LENGTH} characters` : undefined}
      action={
        <button
          type="button"
          onClick={() => setIsVisible(!isVisible)}
          aria-label={isVisible ? "Hide password" : "Show password"}
          className="absolute top-1 right-1 grid size-10 cursor-pointer place-items-center rounded-md text-white/75 hover:text-white"
        >
          <Icon className="size-4" aria-hidden />
        </button>
      }
    />
  );
}
