"use client";

import React, { useState } from "react";
import Link from "next/link";
import { CheckCircle2, PhoneCall, Send } from "lucide-react";
import { PublicNavbar } from "@/components/layout/PublicNavbar";
import { PublicFooter } from "@/components/layout/PublicFooter";
import { apiRequest } from "@/lib/api";

export default function ContactPage() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [topic, setTopic] = useState("General Support");
  const [message, setMessage] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [receipt, setReceipt] = useState<{ reference: string; note: string } | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      const res = await apiRequest<{ reference: string; note: string }>("/contact", {
        method: "POST",
        body: JSON.stringify({ name, email, topic, message }),
      });
      setReceipt(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not send message.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col">
      <PublicNavbar />
      <main className="flex-1 max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-8 w-full">
        <div className="space-y-2">
          <span className="text-xs font-bold uppercase tracking-widest text-[#16D9F5]">Contact SCAMNEX</span>
          <h1 className="text-3xl font-extrabold">Support, Feedback & Partnerships</h1>
          <p className="text-sm text-slate-600 dark:text-slate-300">
            Never submit OTPs, UPI PINs, passwords, or full card numbers in any message.
          </p>
        </div>

        <div className="scamnex-card rounded-2xl p-4 border-l-4 border-l-[#FF5263] flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="flex items-start gap-3">
            <PhoneCall className="w-5 h-5 text-[#FF5263] shrink-0 mt-0.5" />
            <div className="text-xs">
              <p className="font-bold text-[#FF5263]">Experiencing active financial fraud right now?</p>
              <p className="text-slate-600 dark:text-slate-300">
                Do not wait for email support—contact your bank immediately, dial <strong>1930</strong> in India, and report at <strong>https://cybercrime.gov.in/</strong>.
              </p>
            </div>
          </div>
          <Link href="/emergency" className="px-3.5 py-2 rounded-lg text-xs font-bold bg-[#FF5263] text-white shrink-0">
            Emergency Steps
          </Link>
        </div>

        {receipt ? (
          <div className="scamnex-card rounded-2xl p-6 space-y-2 border border-[#20C997]/40">
            <p className="font-bold text-[#20C997] flex items-center gap-2">
              <CheckCircle2 className="w-5 h-5" />
              Inquiry Recorded ({receipt.reference})
            </p>
            <p className="text-sm text-slate-600 dark:text-slate-300">{receipt.note}</p>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="scamnex-card rounded-2xl p-6 space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold mb-1.5">Full Name</label>
                <input
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3.5 py-2.5 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold mb-1.5">Email Address</label>
                <input
                  required
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3.5 py-2.5 text-sm"
                />
              </div>
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1.5">Topic</label>
              <select
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3.5 py-2.5 text-sm"
              >
                <option>General Support</option>
                <option>False Positive Dispute</option>
                <option>Community Intelligence Inquiry</option>
                <option>Security Disclosure</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1.5">Message</label>
              <textarea
                required
                minLength={10}
                rows={4}
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] p-3.5 text-sm"
              />
            </div>
            {error && <p className="text-xs text-[#FF5263]">{error}</p>}
            <button
              type="submit"
              disabled={submitting}
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl font-bold text-sm bg-[#16D9F5] text-[#07111F]"
            >
              <Send className="w-4 h-4" />
              {submitting ? "Sending..." : "Submit Message"}
            </button>
          </form>
        )}
      </main>
      <PublicFooter />
    </div>
  );
}
