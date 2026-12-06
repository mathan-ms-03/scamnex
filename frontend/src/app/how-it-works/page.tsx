import React from "react";
import Link from "next/link";
import { CheckCircle2, Lock, ShieldAlert, ShieldCheck } from "lucide-react";
import { PublicNavbar } from "@/components/layout/PublicNavbar";
import { PublicFooter } from "@/components/layout/PublicFooter";

const PIPELINE = [
  "1. Input Validation & Sanitization — Strips unsafe control bytes, validates file magic bytes & max upload sizes.",
  "2. Auto-Detection — Distinguishes URL, email headers, SMS/chat text, UPI QR URI, job offer, or screenshot.",
  "3. Content & Metadata Extraction — Extracts embedded URLs, UPI VPAs, Reply-To domains, EXIF, QR codes, and local OCR text.",
  "4. Rule-Based Indicator Detection — Independent of the LLM, checks typosquatting, punycode, shorteners, and multilingual scam tactics.",
  "5. Isolated Security Checks — Performs SSRF-guarded redirect inspection without opening dangerous pages in your browser.",
  "6. Consented Threat Intelligence — Queries Google Safe Browsing, VirusTotal, and URLScan ONLY if API keys exist and you consent.",
  "7. Gemini AI Contextual Reasoning — Generates structured multilingual explanations (English, Tamil, Tanglish, Hindi) or uses deterministic fallback.",
  "8. Explainable Risk Scoring — Computes 0–100 risk score alongside an independent Low/Medium/High evidence confidence rating.",
  "9. Attack Storyboard Generation — Maps likely manipulation stages directly to detected evidence.",
  "10. Actionable Protection & Education — Provides tailored next steps, RBI/1930 guidance, and learning links.",
];

export default function HowItWorksPage() {
  return (
    <div className="min-h-screen flex flex-col">
      <PublicNavbar />
      <main className="flex-1 max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-10">
        <div className="space-y-3">
          <span className="text-xs font-bold uppercase tracking-widest text-[#16D9F5]">
            Architecture & Methodology
          </span>
          <h1 className="text-3xl sm:text-4xl font-extrabold">How SCAMNEX Works</h1>
          <p className="text-slate-600 dark:text-slate-300 max-w-3xl">
            SCAMNEX pairs deterministic cybersecurity verification with explainable AI so everyday users can inspect suspicious content safely—without guessing or trusting opaque scores.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {PIPELINE.map((item) => (
            <div key={item} className="scamnex-card rounded-2xl p-4 flex items-start gap-3">
              <CheckCircle2 className="w-5 h-5 text-[#20C997] shrink-0 mt-0.5" />
              <p className="text-sm text-slate-700 dark:text-slate-200 leading-relaxed">{item}</p>
            </div>
          ))}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
          <div className="scamnex-card rounded-2xl p-6 space-y-2">
            <Lock className="w-5 h-5 text-[#16D9F5]" />
            <h2 className="text-base font-bold">SSRF & Isolated Inspection</h2>
            <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
              User-submitted URLs are blocked from targeting localhost, private subnets, or cloud metadata endpoints before any server-side HTTP inspection occurs.
            </p>
          </div>
          <div className="scamnex-card rounded-2xl p-6 space-y-2">
            <ShieldAlert className="w-5 h-5 text-[#FFB84D]" />
            <h2 className="text-base font-bold">Honest Limitations</h2>
            <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
              Screenshots cannot prove a bank transfer occurred or verify email SPF/DKIM/DMARC headers. Clean scans report &ldquo;No Known Threat Detected&rdquo;, never &ldquo;100% safe&rdquo;.
            </p>
          </div>
          <div className="scamnex-card rounded-2xl p-6 space-y-2">
            <ShieldCheck className="w-5 h-5 text-[#20C997]" />
            <h2 className="text-base font-bold">Zero Credential Collection</h2>
            <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
              SCAMNEX never requests passwords, UPI PINs, OTPs, or full card numbers, and redacts sensitive digit sequences in stored previews.
            </p>
          </div>
        </div>

        <div className="pt-2">
          <Link href="/scanner" className="inline-flex px-6 py-3 rounded-xl font-bold text-sm bg-[#16D9F5] text-[#07111F]">
            Try the Universal Scanner →
          </Link>
        </div>
      </main>
      <PublicFooter />
    </div>
  );
}
