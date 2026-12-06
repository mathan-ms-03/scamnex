"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Lock, LogIn } from "lucide-react";
import { PublicNavbar } from "@/components/layout/PublicNavbar";
import { ScamnexLogo } from "@/components/brand/ScamnexLogo";
import { apiRequest } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { User } from "@/types/scamnex";

export default function LoginPage() {
  const router = useRouter();
  const { loginWithToken } = useApp();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const performLogin = async (loginEmail: string, loginPass: string) => {
    setLoading(true);
    setError(null);
    try {
      const res = await apiRequest<{ access_token: string; user: User }>("/auth/login", {
        method: "POST",
        body: JSON.stringify({ email: loginEmail, password: loginPass }),
      });
      loginWithToken(res.access_token, res.user);
      router.push(res.user.role === "admin" ? "/admin" : "/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sign-in failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col scamnex-grid-bg">
      <PublicNavbar />
      <main className="flex-1 flex items-center justify-center p-4">
        <div className="w-full max-w-md scamnex-card rounded-3xl p-7 space-y-6 shadow-scamnex-card">
          <div className="space-y-2 text-center">
            <div className="flex justify-center">
              <ScamnexLogo size="md" href="" />
            </div>
            <h1 className="text-2xl font-extrabold pt-2">Sign In to SCAMNEX</h1>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Access your investigation history, awareness score, and security controls.
            </p>
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              performLogin(email, password);
            }}
            className="space-y-4"
          >
            <div>
              <label className="block text-xs font-semibold mb-1.5">Email Address</label>
              <input
                required
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@example.com"
                className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3.5 py-2.5 text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold mb-1.5">Password</label>
              <input
                required
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••••••"
                className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3.5 py-2.5 text-sm"
              />
            </div>

            {error && (
              <div className="text-xs text-[#FF5263] bg-[#FF5263]/10 border border-[#FF5263]/30 rounded-xl px-3 py-2">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full inline-flex items-center justify-center gap-2 py-3 rounded-xl font-bold text-sm bg-[#16D9F5] text-[#07111F] hover:bg-[#3ee3fa] transition-colors"
            >
              <LogIn className="w-4 h-4" />
              {loading ? "Signing In..." : "Sign In"}
            </button>
          </form>

          {/* Labeled Evaluation Accounts for Demo */}
          <div className="scamnex-elevated rounded-2xl p-4 space-y-2.5">
            <p className="text-[11px] font-bold uppercase tracking-wider text-slate-500 flex items-center gap-1.5">
              <Lock className="w-3.5 h-3.5 text-[#16D9F5]" />
              Demo Evaluation Accounts (RBAC)
            </p>
            <div className="grid grid-cols-3 gap-2 text-[11px]">
              {[
                { role: "Citizen User", e: "analyst@scamnex.dev", p: "ScamnexUser#2026" },
                { role: "Moderator", e: "moderator@scamnex.dev", p: "ScamnexMod#2026" },
                { role: "Admin", e: "admin@scamnex.dev", p: "ScamnexAdmin#2026" },
              ].map((acc) => (
                <button
                  key={acc.role}
                  type="button"
                  onClick={() => {
                    setEmail(acc.e);
                    setPassword(acc.p);
                    performLogin(acc.e, acc.p);
                  }}
                  className="px-2 py-2 rounded-lg border border-slate-300 dark:border-[#1A2E4B] hover:border-[#16D9F5] font-semibold transition-colors"
                >
                  {acc.role}
                </button>
              ))}
            </div>
          </div>

          <p className="text-center text-xs text-slate-500">
            New to SCAMNEX?{" "}
            <Link href="/auth/register" className="text-[#16D9F5] font-semibold hover:underline">
              Create an account
            </Link>
          </p>
        </div>
      </main>
    </div>
  );
}
