"use client";

import React from "react";
import Link from "next/link";
import { ShieldAlert } from "lucide-react";
import { useApp } from "@/context/AppContext";

export function AdminGate({
  children,
  adminOnly = false,
}: {
  children: React.ReactNode;
  adminOnly?: boolean;
}) {
  const { user, authLoading } = useApp();

  if (authLoading) {
    return <div className="scamnex-card rounded-2xl p-8 text-center text-sm">Verifying session permissions...</div>;
  }

  if (!user) {
    return (
      <div className="scamnex-card rounded-2xl p-6 space-y-3">
        <p className="text-sm font-bold flex items-center gap-2 text-[#FF5263]">
          <ShieldAlert className="w-4 h-4" /> Authentication Required
        </p>
        <p className="text-xs text-slate-500">Sign in with an Administrator or Moderator account to access this section.</p>
        <Link href="/auth/login" className="inline-block px-4 py-2 rounded-lg bg-[#16D9F5] text-[#07111F] font-bold text-xs">
          Sign In
        </Link>
      </div>
    );
  }

  const allowed = adminOnly ? user.role === "admin" : user.role === "admin" || user.role === "moderator";
  if (!allowed) {
    return (
      <div className="scamnex-card rounded-2xl p-6 space-y-2 border border-[#FF5263]/35">
        <p className="text-sm font-bold text-[#FF5263]">Access Denied (RBAC Policy)</p>
        <p className="text-xs text-slate-500">
          Your current role (<span className="font-mono uppercase">{user.role}</span>) does not have permission for this administrative panel.
        </p>
      </div>
    );
  }

  return <>{children}</>;
}
