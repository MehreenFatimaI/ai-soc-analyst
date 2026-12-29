"use client";

import { LogIn, LogOut } from "lucide-react";
import Link from "next/link";
import { logOut, useUser } from "@/lib/auth";

export function AccountMenu() {
  const user = useUser();

  if (!user) {
    return (
      <Link href="/login" className="flex items-center gap-2 rounded-md hover:text-cyan">
        <LogIn className="size-4" aria-hidden />
        Login
      </Link>
    );
  }
  return (
    <div className="flex min-w-0 items-center gap-4">
      <span className="hidden truncate text-white/80 sm:block">{user.email}</span>
      <button
        type="button"
        onClick={() => void logOut()}
        className="flex shrink-0 cursor-pointer items-center gap-2 rounded-md hover:text-cyan"
      >
        <LogOut className="size-4" aria-hidden />
        Log out
      </button>
    </div>
  );
}
