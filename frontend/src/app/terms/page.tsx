import React from "react";
import { PublicNavbar } from "@/components/layout/PublicNavbar";
import { PublicFooter } from "@/components/layout/PublicFooter";

export default function TermsPage() {
  return (
    <div className="min-h-screen flex flex-col">
      <PublicNavbar />
      <main className="flex-1 max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-6">
        <h1 className="text-3xl font-extrabold">Terms & Conditions</h1>
        <p className="text-xs font-mono text-slate-500">SCAMNEX Platform Usage Terms</p>

        <div className="scamnex-card rounded-2xl p-6 space-y-4 text-sm text-slate-700 dark:text-slate-300 leading-relaxed">
          <section className="space-y-1.5">
            <h2 className="text-base font-bold text-slate-900 dark:text-white">1. Informational & Decision-Support Scope</h2>
            <p>
              SCAMNEX provides automated cybersecurity risk indicators and educational guidance. A result of &ldquo;No Known Threat Detected&rdquo; does not guarantee that any URL, message, email, QR code, or screenshot is safe.
            </p>
          </section>

          <section className="space-y-1.5">
            <h2 className="text-base font-bold text-slate-900 dark:text-white">2. No Financial Recovery or Account Action</h2>
            <p>
              SCAMNEX is not a bank, payment intermediary, or law enforcement agency. SCAMNEX cannot reverse financial transactions, freeze accounts, or guarantee recovery of funds. Victims should immediately contact their bank and official authorities (such as India Helpline 1930 / cybercrime.gov.in).
            </p>
          </section>

          <section className="space-y-1.5">
            <h2 className="text-base font-bold text-slate-900 dark:text-white">3. Acceptable Use & Community Reporting</h2>
            <p>
              Users may not submit malicious scanning floods, attempt SSRF against internal infrastructure, or file defamatory community reports. Unverified community submissions are strictly labeled as user-reported pending moderation.
            </p>
          </section>
        </div>
      </main>
      <PublicFooter />
    </div>
  );
}
