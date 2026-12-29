"use client";

import { ButtonLink } from "@/components/site/button-link";
import { useUser } from "@/lib/auth";

interface MemberPageProps {
  title?: string;
  children: React.ReactNode;
}

/** Shows its content to logged-in users only. */
export function MemberPage({ title = "Log in to see your history", children }: MemberPageProps) {
  const user = useUser();

  if (user === undefined) {
    return <p role="status">Loading</p>;
  }
  if (!user) {
    return (
      <div className="max-w-xl py-10">
        <h1 className="text-3xl font-bold">{title}</h1>
        <p className="mt-3 mb-6 text-slate">
          Logs you check while logged in are saved here, so you can open their results again.
        </p>
        <ButtonLink href="/login">Log in</ButtonLink>
      </div>
    );
  }
  return <div key={user.id}>{children}</div>;
}

export function LoadError({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <div role="alert" className="mt-8">
      <p className="font-medium text-danger">{message}</p>
      <button
        type="button"
        onClick={onRetry}
        className="mt-2 cursor-pointer rounded-md font-semibold text-ocean underline"
      >
        Try again
      </button>
    </div>
  );
}
