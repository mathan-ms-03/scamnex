"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  ChevronDown,
  Eye,
  Globe,
  Image as ImageIcon,
  Layers,
  Lock,
  Mail,
  MessageSquareWarning,
  QrCode,
  ShieldAlert,
  ShieldCheck,
  Smartphone,
} from "lucide-react";
import { PublicNavbar } from "@/components/layout/PublicNavbar";
import { PublicFooter } from "@/components/layout/PublicFooter";
import { HeroShieldVisual } from "@/components/brand/HeroShieldVisual";
import { apiRequest } from "@/lib/api";

interface DemoCampaign {
  id: string;
  title: string;
  scam_category: string;
  severity: string;
  verification_status: string;
  is_demo_data: boolean;
  description: string;
}

const SUPPORTED_SCAN_TYPES = [
  { title: "Suspicious URLs", desc: "Typosquatting, punycode, shorteners, redirect chains, and SSRF-safe inspection.", icon: Globe, href: "/scanner/url" },
  { title: "Messages & Chats", desc: "WhatsApp, Telegram, SMS & social messages in English, Tamil, Tanglish & Hindi.", icon: MessageSquareWarning, href: "/scanner/message" },
  { title: "Emails & Headers", desc: "Display-name spoofing, Reply-To mismatch, attachment risk & SPF/DKIM/DMARC.", icon: Mail, href: "/scanner/email" },
  { title: "Screenshots & OCR", desc: "Offline OCR for fake payment confirmations, delivery alerts & bank notices.", icon: ImageIcon, href: "/scanner/image" },
  { title: "QR & UPI Codes", desc: "Safe QR decoding and RBI-grounded UPI payment URI inspection before scanning.", icon: QrCode, href: "/scanner/qr" },
  { title: "Job & Payment Offers", desc: "Prepaid task traps, registration fees, and deceptive collect-request detection.", icon: Smartphone, href: "/scanner" },
];

const FAQS = [
  {
    q: "Does SCAMNEX guarantee that a link or message is 100% safe?",
    a: "No cybersecurity tool can guarantee absolute safety. When SCAMNEX finds no indicators across its checks, it reports 'No Known Threat Detected' and still advises verification for unfamiliar senders.",
  },
  {
    q: "Are my suspicious URLs automatically submitted to public scanning databases?",
    a: "No. External lookups (Google Safe Browsing, VirusTotal, URLScan) are strictly opt-in and only run when you explicitly grant consent.",
  },
  {
    q: "Does SCAMNEX protect against Indian UPI and KYC scams?",
    a: "Yes. SCAMNEX includes a dedicated 15-category India Digital Scam Intelligence engine, Tamil/Tanglish/Hindi pattern detection, UPI URI parsing, and RBI-grounded consumer safety education.",
  },
  {
    q: "What if I already transferred money or shared an OTP?",
    a: "Use our Immediate Response Assistant immediately. Never share OTPs or PINs anywhere. In India, contact your bank directly, call 1930, and report at https://cybercrime.gov.in/. SCAMNEX cannot reverse payments or freeze accounts.",
  },
];

export default function LandingPage() {
  const [campaigns, setCampaigns] = useState<DemoCampaign[]>([]);
  const [openFaq, setOpenFaq] = useState<number | null>(0);

  useEffect(() => {
    apiRequest<{ campaigns: DemoCampaign[] }>("/intelligence")
      .then((d) => setCampaigns(d.campaigns.slice(0, 4)))
      .catch(() => {
        setCampaigns([
          {
            id: "fallback-1",
            title: "Bank KYC Expiration & PAN Re-verification Lure (Demo)",
            scam_category: "Fake KYC updates",
            severity: "high",
            verification_status: "demonstration",
            is_demo_data: true,
            description: "SMS/WhatsApp lure threatening account freeze unless KYC is updated via unofficial link.",
          },
          {
            id: "fallback-2",
            title: "UPI Collect Request Disguised as Refund (Demo)",
            scam_category: "UPI payment scams",
            severity: "critical",
            verification_status: "demonstration",
            is_demo_data: true,
            description: "Deceptive QR/collect prompt claiming PIN entry is required to receive funds.",
          },
        ]);
      });
  }, []);

  return (
    <div className="min-h-screen flex flex-col">
      <PublicNavbar />

      <main className="flex-1">
        {/* 1. HERO SECTION */}
        <section className="relative overflow-hidden scamnex-grid-bg py-16 sm:py-24">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
            <div className="lg:col-span-7 space-y-6">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full border border-[#16D9F5]/35 bg-[#16D9F5]/10 text-[#16D9F5] text-xs font-semibold">
                <ShieldCheck className="w-4 h-4" />
                <span>SCAMNEX • Detect. Understand. Stay Protected.</span>
              </div>

              <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight leading-[1.1]">
                Think Before You Trust.{" "}
                <span className="text-transparent bg-clip-text bg-gradient-to-r from-[#16D9F5] via-[#4F8CFF] to-[#20C997]">
                  Detect Before You Click.
                </span>
              </h1>

              <p className="text-base sm:text-lg text-slate-600 dark:text-slate-300 max-w-2xl leading-relaxed">
                Your intelligent digital safety companion. Analyze suspicious links, messages, emails and online offers before they become a threat.
              </p>

              <div className="flex flex-wrap items-center gap-4 pt-2">
                <Link
                  href="/scanner"
                  className="inline-flex items-center gap-2 px-6 py-3.5 rounded-xl text-sm font-bold bg-[#16D9F5] text-[#07111F] hover:bg-[#3ee3fa] transition-all shadow-scamnex-cyan"
                >
                  SCAN A THREAT
                  <ArrowRight className="w-4 h-4" />
                </Link>
                <Link
                  href="/scam-library"
                  className="inline-flex items-center gap-2 px-6 py-3.5 rounded-xl text-sm font-bold border border-slate-300 dark:border-[#1A2E4B] hover:border-[#16D9F5] bg-white/80 dark:bg-[#0B1728]/80 transition-all"
                >
                  EXPLORE PROTECTION
                </Link>
              </div>

              <div className="grid grid-cols-3 gap-4 pt-4 max-w-lg text-xs">
                <div className="scamnex-card rounded-xl p-3">
                  <p className="font-bold text-[#16D9F5]">Hybrid Engine</p>
                  <p className="text-slate-500 dark:text-slate-400 mt-0.5">Rules + AI Reasoning</p>
                </div>
                <div className="scamnex-card rounded-xl p-3">
                  <p className="font-bold text-[#20C997]">Multilingual</p>
                  <p className="text-slate-500 dark:text-slate-400 mt-0.5">EN, Tamil, Tanglish, HI</p>
                </div>
                <div className="scamnex-card rounded-xl p-3">
                  <p className="font-bold text-[#4F8CFF]">Privacy First</p>
                  <p className="text-slate-500 dark:text-slate-400 mt-0.5">Consent-Gated Lookups</p>
                </div>
              </div>
            </div>

            <div className="lg:col-span-5">
              <HeroShieldVisual />
            </div>
          </div>
        </section>

        {/* 2. THREAT INTELLIGENCE OVERVIEW (Explicitly labeled Demonstration Data) */}
        <section className="py-16 border-t border-slate-200 dark:border-[#1A2E4B] bg-white/50 dark:bg-[#0B1728]/40">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-6">
            <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
              <div>
                <span className="text-xs font-bold uppercase tracking-widest text-[#FFB84D]">
                  Labeled Demonstration Intelligence
                </span>
                <h2 className="text-2xl sm:text-3xl font-bold mt-1">
                  Threat Intelligence Overview
                </h2>
                <p className="text-sm text-slate-600 dark:text-slate-400 mt-1 max-w-2xl">
                  Pattern briefings below represent clearly labeled demonstration data for evaluation until live community & external API feeds are connected.
                </p>
              </div>
              <Link href="/threat-intelligence" className="text-sm font-semibold text-[#16D9F5] hover:underline">
                Explore Full Threat Explorer →
              </Link>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              {campaigns.map((c) => (
                <div key={c.id} className="scamnex-card rounded-2xl p-5 space-y-3 flex flex-col justify-between">
                  <div className="space-y-2">
                    <div className="flex items-center justify-between gap-2">
                      <span className="px-2 py-0.5 rounded text-[10px] font-bold uppercase bg-[#FFB84D]/15 text-[#FFB84D] border border-[#FFB84D]/35">
                        {c.is_demo_data ? "DEMO PATTERN" : c.verification_status}
                      </span>
                      <span className="text-[10px] font-mono uppercase text-[#FF5263] font-semibold">
                        {c.severity}
                      </span>
                    </div>
                    <h3 className="text-sm font-bold leading-snug">{c.title}</h3>
                    <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
                      {c.description}
                    </p>
                  </div>
                  <p className="text-[11px] font-mono text-[#16D9F5] pt-2 border-t border-slate-200 dark:border-[#1A2E4B]">
                    Category: {c.scam_category}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* 3. HOW SCAMNEX WORKS */}
        <section className="py-16 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
          <div className="text-center max-w-2xl mx-auto space-y-2">
            <span className="text-xs font-bold uppercase tracking-widest text-[#16D9F5]">
              10-Step Explainable Pipeline
            </span>
            <h2 className="text-2xl sm:text-3xl font-bold">How SCAMNEX Investigates Threats</h2>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Never relying on an LLM alone—every verdict combines deterministic cybersecurity checks, isolated SSRF-safe inspection, and transparent reasoning.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-4 gap-5">
            {[
              { step: "01", title: "Validate & Classify", desc: "Auto-detects URLs, SMS, emails, screenshots, or UPI QR payloads with strict SSRF and file checks.", icon: Lock },
              { step: "02", title: "Extract & Inspect", desc: "Extracts embedded links, punycode, reply-to mismatches, OCR text, and QR payment URIs safely.", icon: Eye },
              { step: "03", title: "Multi-Engine Scoring", desc: "Combines rule detections with consented threat intel and Gemini contextual reasoning.", icon: Layers },
              { step: "04", title: "Explain & Protect", desc: "Outputs Risk Score (0-100), separate Confidence level, Attack Storyboard, and next actions.", icon: ShieldCheck },
            ].map((item) => {
              const Icon = item.icon;
              return (
                <div key={item.step} className="scamnex-card rounded-2xl p-6 space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-mono font-bold text-[#16D9F5]">STEP {item.step}</span>
                    <Icon className="w-5 h-5 text-[#4F8CFF]" />
                  </div>
                  <h3 className="text-base font-bold">{item.title}</h3>
                  <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">{item.desc}</p>
                </div>
              );
            })}
          </div>
        </section>

        {/* 4. SUPPORTED SCANNING TYPES */}
        <section className="py-16 border-t border-slate-200 dark:border-[#1A2E4B] bg-white/50 dark:bg-[#0B1728]/40">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
            <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
              <div>
                <h2 className="text-2xl sm:text-3xl font-bold">Supported Scanning Types</h2>
                <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
                  One universal analyzer plus specialized deep-inspection workflows.
                </p>
              </div>
              <Link href="/scanner" className="text-sm font-semibold text-[#16D9F5] hover:underline">
                Open Universal Scanner →
              </Link>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
              {SUPPORTED_SCAN_TYPES.map((st) => {
                const Icon = st.icon;
                return (
                  <Link
                    key={st.title}
                    href={st.href}
                    className="scamnex-card rounded-2xl p-6 hover:border-[#16D9F5] transition-colors group space-y-3"
                  >
                    <div className="w-10 h-10 rounded-xl bg-[#16D9F5]/10 border border-[#16D9F5]/25 flex items-center justify-center text-[#16D9F5]">
                      <Icon className="w-5 h-5" />
                    </div>
                    <h3 className="text-base font-bold group-hover:text-[#16D9F5] transition-colors">
                      {st.title}
                    </h3>
                    <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">{st.desc}</p>
                  </Link>
                );
              })}
            </div>
          </div>
        </section>

        {/* 5. AI EXPLANATION PREVIEW */}
        <section className="py-16 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="scamnex-card rounded-3xl p-6 sm:p-10 grid grid-cols-1 lg:grid-cols-2 gap-8 items-center">
            <div className="space-y-4">
              <span className="text-xs font-bold uppercase tracking-widest text-[#16D9F5]">
                Explainable AI Investigation Preview
              </span>
              <h2 className="text-2xl sm:text-3xl font-bold">
                Know <em>Why</em> Something Is Risky — In Simple Language
              </h2>
              <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
                Instead of opaque red or green popups, SCAMNEX breaks down every observed indicator, separates Risk Score from Evidence Confidence, maps the manipulation sequence, and explains precautions in English, Tamil, Tanglish, or Hindi.
              </p>
              <div className="space-y-2 text-xs">
                <div className="flex items-center gap-2 text-[#20C997]">
                  <CheckCircle2 className="w-4 h-4" />
                  <span>Never equates Confidence with Risk Score</span>
                </div>
                <div className="flex items-center gap-2 text-[#20C997]">
                  <CheckCircle2 className="w-4 h-4" />
                  <span>Explicitly lists which checks ran vs skipped/unavailable</span>
                </div>
                <div className="flex items-center gap-2 text-[#20C997]">
                  <CheckCircle2 className="w-4 h-4" />
                  <span>Never claims &ldquo;100% safe&rdquo; when no known threat is detected</span>
                </div>
              </div>
            </div>

            <div className="scamnex-elevated rounded-2xl p-5 space-y-4 border border-[#16D9F5]/30">
              <div className="flex items-center justify-between">
                <span className="px-3 py-1 rounded-full text-xs font-bold bg-[#FF5263]/15 text-[#FF5263] border border-[#FF5263]/35">
                  High Risk • Sample Preview
                </span>
                <span className="font-mono text-lg font-extrabold text-[#FF5263]">78 / 100</span>
              </div>
              <p className="text-xs font-mono text-slate-400">
                Sample Input: &ldquo;Your KYC expires in 2h. Scan QR & enter UPI PIN to receive cashback.&rdquo;
              </p>
              <div className="space-y-2 text-xs">
                <div className="p-3 rounded-xl bg-white/80 dark:bg-[#07111F] border border-slate-200 dark:border-[#1A2E4B]">
                  <p className="font-bold text-[#FF5263]">1. PIN-to-Receive Contradiction</p>
                  <p className="text-slate-600 dark:text-slate-400 mt-0.5">
                    Entering a UPI PIN only authorizes outgoing payments—never incoming cashbacks.
                  </p>
                </div>
                <div className="p-3 rounded-xl bg-white/80 dark:bg-[#07111F] border border-slate-200 dark:border-[#1A2E4B]">
                  <p className="font-bold text-[#FFB84D]">2. Artificial KYC Urgency</p>
                  <p className="text-slate-600 dark:text-slate-400 mt-0.5">
                    2-hour threat language pressures victims to act before contacting their bank.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* 6. INDIA-SPECIFIC SCAM PROTECTION + 7. SECURITY AWARENESS */}
        <section className="py-16 border-t border-slate-200 dark:border-[#1A2E4B] bg-white/50 dark:bg-[#0B1728]/40">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 grid grid-cols-1 lg:grid-cols-2 gap-8">
            <div className="scamnex-card rounded-2xl p-7 space-y-4">
              <div className="flex items-center gap-2 text-[#FFB84D] text-xs font-bold uppercase tracking-wider">
                <AlertTriangle className="w-4 h-4" />
                India Digital Scam Protection
              </div>
              <h2 className="text-2xl font-bold">Built for UPI, KYC, Courier & Task Scams</h2>
              <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
                Explore 15 documented Indian scam playbooks, RBI-grounded UPI Safety Assistant rules, Tamil & Tanglish detection, and rapid-response guidance linking directly to helpline <strong>1930</strong> and <strong>cybercrime.gov.in</strong>.
              </p>
              <div className="flex flex-wrap gap-3 pt-2">
                <Link href="/scam-library" className="px-4 py-2 rounded-xl text-xs font-bold bg-[#16D9F5] text-[#07111F]">
                  Browse 15 India Categories
                </Link>
                <Link href="/emergency" className="px-4 py-2 rounded-xl text-xs font-bold bg-[#FF5263]/15 text-[#FF5263] border border-[#FF5263]/35">
                  Immediate Fraud Response
                </Link>
              </div>
            </div>

            <div className="scamnex-card rounded-2xl p-7 space-y-4">
              <div className="flex items-center gap-2 text-[#20C997] text-xs font-bold uppercase tracking-wider">
                <BookOpen className="w-4 h-4" />
                Bilingual Security Awareness Center
              </div>
              <h2 className="text-2xl font-bold">Interactive Lessons & Quizzes (English & தமிழ்)</h2>
              <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
                Build real digital safety intuition across Beginner, Intermediate, and Advanced modules covering UPI safety, lookalike links, password/MFA hardening, digital-arrest fraud, and family protection.
              </p>
              <div className="flex flex-wrap gap-3 pt-2">
                <Link href="/awareness" className="px-4 py-2 rounded-xl text-xs font-bold bg-[#4F8CFF] text-white">
                  Start Learning Modules
                </Link>
                <Link href="/auth/register" className="px-4 py-2 rounded-xl text-xs font-bold border border-slate-300 dark:border-[#1A2E4B]">
                  Create Free Protection Profile
                </Link>
              </div>
            </div>
          </div>
        </section>

        {/* 8. FAQ */}
        <section className="py-16 max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 space-y-6">
          <div className="text-center space-y-2">
            <h2 className="text-2xl sm:text-3xl font-bold">Frequently Asked Questions</h2>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Transparent answers about accuracy, privacy, and safe handling.
            </p>
          </div>
          <div className="space-y-3">
            {FAQS.map((faq, idx) => (
              <div key={idx} className="scamnex-card rounded-2xl overflow-hidden">
                <button
                  type="button"
                  onClick={() => setOpenFaq(openFaq === idx ? null : idx)}
                  className="w-full px-5 py-4 flex items-center justify-between text-left text-sm font-bold"
                >
                  <span>{faq.q}</span>
                  <ChevronDown
                    className={`w-4 h-4 text-[#16D9F5] transition-transform ${openFaq === idx ? "rotate-180" : ""}`}
                  />
                </button>
                {openFaq === idx && (
                  <div className="px-5 pb-4 text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed border-t border-slate-200 dark:border-[#1A2E4B] pt-3">
                    {faq.a}
                  </div>
                )}
              </div>
            ))}
          </div>
        </section>
      </main>

      <PublicFooter />
    </div>
  );
}
