import React from "react";
import Link from "next/link";
import { Cpu, Lock, ShieldCheck, Users } from "lucide-react";
import { PublicNavbar } from "@/components/layout/PublicNavbar";
import { PublicFooter } from "@/components/layout/PublicFooter";

export default function AboutPage() {
  return (
    <div className="min-h-screen flex flex-col">
      <PublicNavbar />
      <main className="flex-1 max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-10">
        <div className="space-y-3">
          <span className="text-xs font-bold uppercase tracking-widest text-[#16D9F5]">
            About SCAMNEX
          </span>
          <h1 className="text-3xl sm:text-4xl font-extrabold">
            Detect. Understand. Stay Protected.
          </h1>
          <p className="text-slate-600 dark:text-slate-300 max-w-3xl leading-relaxed">
            SCAMNEX is an explainable cybersecurity platform built to protect everyday citizens from phishing links, payment-app manipulation, fraudulent job offers, spoofed emails, and QR deception—with special emphasis on Indian digital scam patterns and multilingual clarity.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {[
            {
              icon: Cpu,
              title: "Deterministic Checks + AI Reasoning",
              body: "We never rely solely on an LLM to decide if a link is dangerous. Independent domain, punycode, typosquatting, email header, QR URI, and social-engineering rule engines form our core detection foundation.",
            },
            {
              icon: Lock,
              title: "Privacy & Consent by Design",
              body: "Private messages and internal URLs are not sent to public reputation APIs without explicit user consent, and sensitive digit patterns are masked automatically.",
            },
            {
              icon: ShieldCheck,
              title: "No False Certainties",
              body: "SCAMNEX separates evidence confidence from risk scores and never guarantees any site or payment screenshot is completely safe.",
            },
            {
              icon: Users,
              title: "Accessible Bilingual Protection",
              body: "Citizens and families can read explanations in English, Tamil, Tanglish, or Hindi and learn proactively through structured RBI-aligned modules.",
            },
          ].map((item) => {
            const Icon = item.icon;
            return (
              <div key={item.title} className="scamnex-card rounded-2xl p-6 space-y-2.5">
                <Icon className="w-6 h-6 text-[#16D9F5]" />
                <h2 className="text-lg font-bold">{item.title}</h2>
                <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
                  {item.body}
                </p>
              </div>
            );
          })}
        </div>

        <div className="scamnex-card rounded-2xl p-6 flex flex-col sm:flex-row items-center justify-between gap-4">
          <div>
            <h3 className="text-lg font-bold">Ready to test a suspicious message or URL?</h3>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Start an instant scan or explore our interactive awareness lessons.
            </p>
          </div>
          <Link href="/scanner" className="px-5 py-2.5 rounded-xl font-bold text-sm bg-[#16D9F5] text-[#07111F]">
            Launch Scanner
          </Link>
        </div>
      </main>
      <PublicFooter />
    </div>
  );
}
