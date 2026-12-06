import React from "react";
import { PublicNavbar } from "@/components/layout/PublicNavbar";
import { PublicFooter } from "@/components/layout/PublicFooter";

export default function PrivacyPolicyPage() {
  return (
    <div className="min-h-screen flex flex-col">
      <PublicNavbar />
      <main className="flex-1 max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-6">
        <h1 className="text-3xl font-extrabold">Privacy Policy & Data Minimization</h1>
        <p className="text-xs font-mono text-slate-500">Effective Date: 2026 • SCAMNEX Security Architecture</p>

        <div className="scamnex-card rounded-2xl p-6 space-y-4 text-sm text-slate-700 dark:text-slate-300 leading-relaxed">
          <section className="space-y-1.5">
            <h2 className="text-base font-bold text-slate-900 dark:text-white">1. Data Minimization & Credential Exclusion</h2>
            <p>
              SCAMNEX never requests or intentionally stores passwords, UPI PINs, ATM PINs, OTP codes, or full payment card numbers. Automated sanitization redacts detected sensitive numeric patterns before preview storage.
            </p>
          </section>

          <section className="space-y-1.5">
            <h2 className="text-base font-bold text-slate-900 dark:text-white">2. Consent-Gated External Threat Intelligence</h2>
            <p>
              Submitted URLs and private text are never forwarded to third-party public threat-intelligence APIs (such as VirusTotal, URLScan, or Google Safe Browsing) unless you explicitly opt in via the lookup consent toggle.
            </p>
          </section>

          <section className="space-y-1.5">
            <h2 className="text-base font-bold text-slate-900 dark:text-white">3. Retention & Deletion Controls</h2>
            <p>
              Authenticated users can configure scan retention windows (1–365 days), disable raw scan text storage, and purge expired or all personal scan history directly from Settings or Protection Profile.
            </p>
          </section>

          <section className="space-y-1.5">
            <h2 className="text-base font-bold text-slate-900 dark:text-white">4. Community Reporting Privacy</h2>
            <p>
              Reporter identities are never exposed publicly. Private phone numbers and email addresses submitted in community reports are masked before moderator review or anonymized display.
            </p>
          </section>
        </div>
      </main>
      <PublicFooter />
    </div>
  );
}
