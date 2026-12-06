"use client";

import React, { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Menu, PhoneCall, ShieldAlert, X } from "lucide-react";
import { ScamnexLogo } from "@/components/brand/ScamnexLogo";
import { ThemeAndLanguageControls } from "@/components/layout/ThemeAndLanguageControls";
import { useApp } from "@/context/AppContext";

const PUBLIC_NAV = [
  { href: "/how-it-works", label: "How It Works" },
  { href: "/threat-intelligence", label: "Threat Intel" },
  { href: "/scam-library", label: "Scam Library" },
  { href: "/about", label: "About" },
  { href: "/contact", label: "Contact" },
];

export function PublicNavbar() {
  const pathname = usePathname();
  const { user } = useApp();
  const [open, setOpen] = useState(false);

  return (
    <header className="sticky top-0 z-40 border-b border-slate-200 dark:border-[#1A2E4B] bg-white/90 dark:bg-[#07111F]/90 backdrop-blur-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
        <ScamnexLogo size="md" />

        <nav className="hidden lg:flex items-center gap-6" aria-label="Public navigation">
          {PUBLIC_NAV.map((item) => {
            const active = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`text-sm font-medium transition-colors ${
                  active
                    ? "text-[#16D9F5]"
                    : "text-slate-600 dark:text-slate-300 hover:text-slate-900 dark:hover:text-white"
                }`}
              >
                {item.label}
              </Link>
            );
          })}
        </nav>

        <div className="hidden md:flex items-center gap-3">
          <Link
            href="/emergency"
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-[#FF5263]/15 text-[#FF5263] border border-[#FF5263]/35 hover:bg-[#FF5263]/25 transition-colors"
          >
            <PhoneCall className="w-3.5 h-3.5" />
            Scammed? 1930 Help
          </Link>
          <ThemeAndLanguageControls compact />
          {user ? (
            <Link
              href="/dashboard"
              className="px-4 py-2 rounded-lg text-sm font-semibold bg-[#16D9F5] text-[#07111F] hover:bg-[#3ee3fa] transition-colors"
            >
              Command Center
            </Link>
          ) : (
            <div className="flex items-center gap-2">
              <Link
                href="/auth/login"
                className="px-3.5 py-2 rounded-lg text-sm font-semibold text-slate-700 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-[#0B1728]"
              >
                Sign In
              </Link>
              <Link
                href="/scanner"
                className="px-4 py-2 rounded-lg text-sm font-semibold bg-[#16D9F5] text-[#07111F] hover:bg-[#3ee3fa] transition-colors"
              >
                Scan Now
              </Link>
            </div>
          )}
        </div>

        <button
          type="button"
          className="lg:hidden p-2 rounded-lg border border-slate-200 dark:border-[#1A2E4B]"
          onClick={() => setOpen((p) => !p)}
          aria-label="Toggle menu"
        >
          {open ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
        </button>
      </div>

      {open && (
        <div className="lg:hidden border-t border-slate-200 dark:border-[#1A2E4B] bg-white dark:bg-[#0B1728] px-4 py-4 space-y-3">
          {PUBLIC_NAV.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              onClick={() => setOpen(false)}
              className="block py-2 text-sm font-medium text-slate-700 dark:text-slate-200"
            >
              {item.label}
            </Link>
          ))}
          <Link
            href="/emergency"
            onClick={() => setOpen(false)}
            className="flex items-center gap-2 py-2 text-sm font-semibold text-[#FF5263]"
          >
            <ShieldAlert className="w-4 h-4" />
            Immediate Scam Help (India 1930)
          </Link>
          <div className="pt-2 flex items-center justify-between">
            <ThemeAndLanguageControls />
            <Link
              href={user ? "/dashboard" : "/auth/login"}
              onClick={() => setOpen(false)}
              className="px-4 py-2 rounded-lg text-sm font-semibold bg-[#16D9F5] text-[#07111F]"
            >
              {user ? "Dashboard" : "Sign In"}
            </Link>
          </div>
        </div>
      )}
    </header>
  );
}
