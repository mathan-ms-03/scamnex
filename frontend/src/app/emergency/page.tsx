"use client";

import React, { useState } from "react";
import { AlertTriangle, ExternalLink, PhoneCall, ShieldAlert, ShieldCheck } from "lucide-react";
import { PublicNavbar } from "@/components/layout/PublicNavbar";
import { PublicFooter } from "@/components/layout/PublicFooter";
import { apiRequest } from "@/lib/api";

interface GuidanceResponse {
  disclaimer: string;
  incident_type: string;
  immediate_steps: { priority: string; title: string; action: string }[];
  official_channels: { name: string; contact: string; url: string }[];
}

export default function EmergencyResponsePage() {
  const [incidentType, setIncidentType] = useState("UPI / Payment Deception");
  const [moneyLost, setMoneyLost] = useState(false);
  const [sharedOtp, setSharedOtp] = useState(false);
  const [remoteApp, setRemoteApp] = useState(false);
  const [clickedLink, setClickedLink] = useState(true);
  const [guidance, setGuidance] = useState<GuidanceResponse | null>(null);
  const [loading, setLoading] = useState(false);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await apiRequest<GuidanceResponse>("/emergency-guidance", {
        method: "POST",
        body: JSON.stringify({
          incident_type: incidentType,
          money_lost: moneyLost,
          shared_otp_or_pin: sharedOtp,
          installed_remote_app: remoteApp,
          clicked_suspicious_link: clickedLink,
          country: "India",
        }),
      });
      setGuidance(res);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col">
      <PublicNavbar />
      <main className="flex-1 max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 w-full">
        <div className="scamnex-card rounded-2xl p-6 border-l-4 border-l-[#FF5263] space-y-2">
          <div className="flex items-center gap-2 text-[#FF5263] text-xs font-bold uppercase tracking-wider">
            <ShieldAlert className="w-4 h-4" />
            Immediate Scam Response Assistant
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold">
            Suspect You Already Interacted With a Scam? Act Quickly & Safely.
          </h1>
          <p className="text-sm text-slate-600 dark:text-slate-300">
            <strong>Do NOT enter your passwords, UPI PINs, OTPs, or full bank/card numbers below.</strong>{" "}
            SCAMNEX cannot reverse transactions or freeze accounts—use the official bank and cybercrime steps generated below immediately.
          </p>
        </div>

        {/* Immediate India Helpline Banner */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="scamnex-card rounded-2xl p-5 border border-[#FF5263]/35">
            <p className="text-xs font-bold uppercase text-[#FF5263]">India Financial Fraud Helpline</p>
            <p className="text-3xl font-extrabold font-mono mt-1 flex items-center gap-2">
              <PhoneCall className="w-6 h-6 text-[#FF5263]" /> 1930
            </p>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
              Call immediately to report unauthorized UPI, card, or netbanking debits.
            </p>
          </div>
          <a
            href="https://cybercrime.gov.in/"
            target="_blank"
            rel="noreferrer"
            className="scamnex-card rounded-2xl p-5 hover:border-[#16D9F5] transition-colors"
          >
            <p className="text-xs font-bold uppercase text-[#16D9F5] flex items-center justify-between">
              Official Reporting Portal <ExternalLink className="w-3.5 h-3.5" />
            </p>
            <p className="text-lg font-bold mt-2">https://cybercrime.gov.in/</p>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
              Ministry of Home Affairs National Cyber Crime Reporting Portal.
            </p>
          </a>
          <div className="scamnex-card rounded-2xl p-5">
            <p className="text-xs font-bold uppercase text-[#FFB84D]">Preserve Evidence</p>
            <p className="text-xs text-slate-600 dark:text-slate-300 mt-2 leading-relaxed">
              Save screenshots of chats, caller numbers, SMS headers, website URLs, and 12-digit UPI UTR numbers before blocking contacts.
            </p>
          </div>
        </div>

        <form onSubmit={handleGenerate} className="scamnex-card rounded-2xl p-6 space-y-5">
          <h2 className="text-lg font-bold">Tell Us What Happened (No Sensitive Credentials)</h2>

          <div>
            <label className="block text-xs font-semibold mb-1.5">Incident Category</label>
            <select
              value={incidentType}
              onChange={(e) => setIncidentType(e.target.value)}
              className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3.5 py-2.5 text-sm"
            >
              <option>UPI / Payment Deception</option>
              <option>Fake Bank KYC / Card Phishing</option>
              <option>Remote Access App (AnyDesk / TeamViewer)</option>
              <option>Job / Prepaid Task Scam</option>
              <option>Fake Police / Digital Arrest Threat</option>
              <option>Social Media / Email Account Compromise</option>
            </select>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm">
            {[
              { state: moneyLost, set: setMoneyLost, label: "Money was transferred or debited" },
              { state: sharedOtp, set: setSharedOtp, label: "Shared an OTP, password, or entered UPI PIN" },
              { state: remoteApp, set: setRemoteApp, label: "Installed AnyDesk / TeamViewer / unknown APK" },
              { state: clickedLink, set: setClickedLink, label: "Clicked a suspicious link or scanned a QR" },
            ].map((item, i) => (
              <label key={i} className="scamnex-elevated rounded-xl p-3.5 flex items-center gap-3 cursor-pointer">
                <input
                  type="checkbox"
                  checked={item.state}
                  onChange={(e) => item.set(e.target.checked)}
                />
                <span className="text-xs sm:text-sm font-medium">{item.label}</span>
              </label>
            ))}
          </div>

          <button
            type="submit"
            disabled={loading}
            className="px-6 py-3 rounded-xl font-bold text-sm bg-[#FF5263] text-white hover:opacity-95"
          >
            {loading ? "Generating Action Plan..." : "Get Immediate Action Checklist"}
          </button>
        </form>

        {guidance && (
          <div className="space-y-4">
            <div className="scamnex-card rounded-2xl p-4 border border-[#FFB84D]/40 text-xs flex items-start gap-2.5">
              <AlertTriangle className="w-4 h-4 text-[#FFB84D] shrink-0 mt-0.5" />
              <span>{guidance.disclaimer}</span>
            </div>

            <div className="space-y-3">
              {guidance.immediate_steps.map((s, idx) => (
                <div key={idx} className="scamnex-card rounded-2xl p-5 flex items-start gap-3">
                  <ShieldCheck className="w-5 h-5 text-[#16D9F5] shrink-0 mt-0.5" />
                  <div>
                    <span className="text-[10px] font-mono font-bold uppercase px-2 py-0.5 rounded bg-[#FF5263]/15 text-[#FF5263]">
                      {s.priority}
                    </span>
                    <h3 className="text-base font-bold mt-1">{s.title}</h3>
                    <p className="text-sm text-slate-600 dark:text-slate-300 mt-1 leading-relaxed">
                      {s.action}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>
      <PublicFooter />
    </div>
  );
}
