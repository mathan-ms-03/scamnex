"use client";

import React, { useState } from "react";
import {
  AlertCircle,
  CheckCircle2,
  Globe,
  Image as ImageIcon,
  Loader2,
  Mail,
  MessageSquareWarning,
  QrCode,
  ScanSearch,
  ShieldCheck,
  UploadCloud,
} from "lucide-react";
import { apiRequest } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { LanguageCode, ScanInvestigation } from "@/types/scamnex";
import { InvestigationReportView } from "@/components/scanner/InvestigationReportView";

const SAMPLE_TEST_CASES = [
  {
    label: "Fake Bank KYC SMS",
    type: "message",
    value:
      "Dear Customer, your SBI bank account KYC is suspended today. Update PAN immediately at http://sbi-kyc-verify-demo.xyz within 2 hours to prevent permanent freeze.",
  },
  {
    label: "UPI PIN-to-Receive Trap (Tanglish)",
    type: "message",
    value:
      "Ungalukku Rs. 4,500 cashback kidaikka udane QR code scan panni UPI PIN enter pannunga!",
  },
  {
    label: "Fake Delivery Customs Fee",
    type: "message",
    value:
      "IndiaPost: Your parcel could not be delivered due to incomplete address. Pay Rs. 25 redelivery fee at https://indiapost-track-demo.top/update",
  },
  {
    label: "Prepaid WFH Task Offer",
    type: "job_offer",
    value:
      "Earn Rs. 5,000 daily from home by liking YouTube videos and rating products! Pay Rs. 999 security deposit to our Telegram receptionist.",
  },
  {
    label: "Legitimate Message (Control)",
    type: "message",
    value:
      "Hi team, tomorrow's architecture review meeting is scheduled at 10:30 AM in Conference Room B. Please bring your design notes.",
  },
];

export function UniversalScannerWidget({
  defaultMode = "universal",
  compact = false,
  onScanCompleted,
}: {
  defaultMode?: "universal" | "url" | "message" | "email" | "image" | "qr";
  compact?: boolean;
  onScanCompleted?: (inv: ScanInvestigation) => void;
}) {
  const { language, setLanguage, user } = useApp();
  const [mode, setMode] = useState<"universal" | "url" | "message" | "email" | "image" | "qr">(defaultMode);
  const [textInput, setTextInput] = useState("");
  const [platform, setPlatform] = useState("whatsapp");
  const [emailSender, setEmailSender] = useState("");
  const [emailDisplayName, setEmailDisplayName] = useState("");
  const [emailReplyTo, setEmailReplyTo] = useState("");
  const [emailSubject, setEmailSubject] = useState("");
  const [emailHeaders, setEmailHeaders] = useState("");
  const [emailAttachments, setEmailAttachments] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [allowExternal, setAllowExternal] = useState(user?.profile?.allow_external_lookup ?? false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ScanInvestigation | null>(null);

  const handleScan = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      let data: ScanInvestigation;
      if (mode === "image" || mode === "qr") {
        if (!file && mode === "qr" && textInput.trim()) {
          data = await apiRequest<ScanInvestigation>("/scan/qr/payload", {
            method: "POST",
            body: JSON.stringify({
              payload: textInput.trim(),
              language,
              allow_external_lookup: allowExternal,
            }),
          });
        } else {
          if (!file) {
            throw new Error("Please upload a JPG, PNG, or WEBP file first.");
          }
          const fd = new FormData();
          fd.append("file", file);
          fd.append("language", language);
          fd.append("allow_external_lookup", String(allowExternal));
          data = await apiRequest<ScanInvestigation>(mode === "qr" ? "/scan/qr" : "/scan/image", {
            method: "POST",
            body: fd,
          });
        }
      } else if (mode === "url") {
        data = await apiRequest<ScanInvestigation>("/scan/url", {
          method: "POST",
          body: JSON.stringify({
            url: textInput.trim(),
            language,
            allow_external_lookup: allowExternal,
          }),
        });
      } else if (mode === "message") {
        data = await apiRequest<ScanInvestigation>("/scan/message", {
          method: "POST",
          body: JSON.stringify({
            message: textInput.trim(),
            platform,
            language,
            allow_external_lookup: allowExternal,
          }),
        });
      } else if (mode === "email") {
        data = await apiRequest<ScanInvestigation>("/scan/email", {
          method: "POST",
          body: JSON.stringify({
            raw_email_or_body: textInput.trim(),
            sender_address: emailSender.trim() || null,
            sender_display_name: emailDisplayName.trim() || null,
            reply_to: emailReplyTo.trim() || null,
            subject: emailSubject.trim() || null,
            headers_text: emailHeaders.trim() || null,
            attachment_names: emailAttachments
              .split(",")
              .map((s) => s.trim())
              .filter(Boolean),
            language,
            allow_external_lookup: allowExternal,
          }),
        });
      } else {
        if (file) {
          const fd = new FormData();
          fd.append("file", file);
          fd.append("language", language);
          fd.append("allow_external_lookup", String(allowExternal));
          data = await apiRequest<ScanInvestigation>("/scan/image", {
            method: "POST",
            body: fd,
          });
        } else {
          data = await apiRequest<ScanInvestigation>("/scan/universal", {
            method: "POST",
            body: JSON.stringify({
              content: textInput.trim(),
              submitted_type: "universal",
              language,
              allow_external_lookup: allowExternal,
            }),
          });
        }
      }
      setResult(data);
      onScanCompleted?.(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Scan failed.");
    } finally {
      setLoading(false);
    }
  };

  const tabs = [
    { id: "universal", label: "Auto-Detect", icon: ScanSearch },
    { id: "url", label: "URL", icon: Globe },
    { id: "message", label: "Message", icon: MessageSquareWarning },
    { id: "email", label: "Email", icon: Mail },
    { id: "image", label: "Screenshot", icon: ImageIcon },
    { id: "qr", label: "QR / UPI", icon: QrCode },
  ] as const;

  return (
    <div className="space-y-6">
      <div className="scamnex-card rounded-2xl p-5 sm:p-6 space-y-5 shadow-scamnex-card">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
          <div>
            <h2 className="text-lg sm:text-xl font-bold flex items-center gap-2">
              <ShieldCheck className="w-5 h-5 text-[#16D9F5]" />
              What would you like to check?
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Submit suspicious URLs, SMS/WhatsApp texts (EN/Tamil/Tanglish/Hindi), emails, screenshots, or QR images.
            </p>
          </div>
          <div className="flex items-center gap-2">
            <select
              aria-label="Explanation language"
              value={language}
              onChange={(e) => setLanguage(e.target.value as LanguageCode)}
              className="text-xs rounded-lg border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-2.5 py-1.5"
            >
              <option value="en">Explain in English</option>
              <option value="ta">தமிழில் விளக்கம் (Tamil)</option>
              <option value="tanglish">Tanglish Explanation</option>
              <option value="hi">हिन्दी में व्याख्या (Hindi)</option>
            </select>
          </div>
        </div>

        {/* Modality Tabs */}
        <div className="flex flex-wrap gap-2">
          {tabs.map((t) => {
            const Icon = t.icon;
            const active = mode === t.id;
            return (
              <button
                key={t.id}
                type="button"
                onClick={() => {
                  setMode(t.id);
                  setError(null);
                }}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold border transition-colors ${
                  active
                    ? "bg-[#16D9F5] text-[#07111F] border-[#16D9F5]"
                    : "scamnex-elevated text-slate-700 dark:text-slate-300 hover:border-[#16D9F5]/60"
                }`}
              >
                <Icon className="w-3.5 h-3.5" />
                {t.label}
              </button>
            );
          })}
        </div>

        <form onSubmit={handleScan} className="space-y-4">
          {mode === "message" && (
            <div className="flex flex-wrap items-center gap-3 text-xs">
              <label className="font-semibold text-slate-600 dark:text-slate-300">Platform:</label>
              <select
                value={platform}
                onChange={(e) => setPlatform(e.target.value)}
                className="rounded-lg border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3 py-1.5"
              >
                <option value="whatsapp">WhatsApp</option>
                <option value="sms">SMS</option>
                <option value="telegram">Telegram</option>
                <option value="instagram">Instagram</option>
                <option value="facebook">Facebook</option>
                <option value="linkedin">LinkedIn</option>
              </select>
            </div>
          )}

          {mode === "email" && (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
              <input
                type="text"
                value={emailDisplayName}
                onChange={(e) => setEmailDisplayName(e.target.value)}
                placeholder="Sender Display Name (e.g. SBI Security)"
                className="rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3 py-2 text-xs"
              />
              <input
                type="text"
                value={emailSender}
                onChange={(e) => setEmailSender(e.target.value)}
                placeholder="Sender Email (e.g. alerts@gmail.com)"
                className="rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3 py-2 text-xs"
              />
              <input
                type="text"
                value={emailReplyTo}
                onChange={(e) => setEmailReplyTo(e.target.value)}
                placeholder="Reply-To Email (optional)"
                className="rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3 py-2 text-xs"
              />
              <input
                type="text"
                value={emailSubject}
                onChange={(e) => setEmailSubject(e.target.value)}
                placeholder="Subject Line"
                className="rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3 py-2 text-xs"
              />
            </div>
          )}

          {(mode === "universal" || mode === "url" || mode === "message" || mode === "email") && (
            <textarea
              rows={compact ? 3 : 4}
              value={textInput}
              onChange={(e) => setTextInput(e.target.value)}
              placeholder={
                mode === "url"
                  ? "Paste suspicious URL (e.g. http://sbi-kyc-verify-demo.xyz/pan)..."
                  : mode === "email"
                  ? "Paste full email text or raw RFC822 headers + body..."
                  : "Paste a suspicious URL, WhatsApp/SMS message, job offer, UPI request, or email..."
              }
              className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] p-3.5 text-sm placeholder:text-slate-400"
            />
          )}

          {mode === "email" && (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <textarea
                rows={2}
                value={emailHeaders}
                onChange={(e) => setEmailHeaders(e.target.value)}
                placeholder="Optional raw Authentication-Results / Received-SPF headers (never inferred without headers)"
                className="rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] p-2.5 text-xs font-mono"
              />
              <input
                type="text"
                value={emailAttachments}
                onChange={(e) => setEmailAttachments(e.target.value)}
                placeholder="Attachment filenames comma-separated (e.g. KYC_Form.apk, Invoice.pdf)"
                className="rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] p-2.5 text-xs"
              />
            </div>
          )}

          {(mode === "universal" || mode === "image" || mode === "qr") && (
            <div className="space-y-3">
              <label className="flex flex-col items-center justify-center border-2 border-dashed border-slate-300 dark:border-[#1A2E4B] rounded-xl p-4 cursor-pointer hover:border-[#16D9F5] transition-colors bg-slate-50 dark:bg-[#07111F]/60">
                <UploadCloud className="w-6 h-6 text-[#16D9F5] mb-1.5" />
                <span className="text-xs font-semibold">
                  {file ? `Selected: ${file.name} (${Math.round(file.size / 1024)} KB)` : "Upload Screenshot or QR Code Image (JPG, PNG, WEBP, max 8MB)"}
                </span>
                <input
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  className="hidden"
                  onChange={(e) => setFile(e.target.files?.[0] || null)}
                />
              </label>
              {mode === "qr" && (
                <input
                  type="text"
                  value={textInput}
                  onChange={(e) => setTextInput(e.target.value)}
                  placeholder="Or paste decoded QR payload / upi://pay URI directly..."
                  className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3.5 py-2.5 text-xs font-mono"
                />
              )}
            </div>
          )}

          {/* Quick Demo Sample Chips */}
          {mode !== "image" && mode !== "qr" && (
            <div className="flex flex-wrap items-center gap-1.5">
              <span className="text-[11px] font-semibold text-slate-500 mr-1">Test Cases:</span>
              {SAMPLE_TEST_CASES.map((sample) => (
                <button
                  key={sample.label}
                  type="button"
                  onClick={() => {
                    setMode("universal");
                    setFile(null);
                    setTextInput(sample.value);
                  }}
                  className="text-[11px] px-2.5 py-1 rounded-full scamnex-elevated hover:border-[#16D9F5] transition-colors"
                >
                  {sample.label}
                </button>
              ))}
            </div>
          )}

          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pt-1">
            <label className="inline-flex items-start gap-2 text-xs text-slate-600 dark:text-slate-300 cursor-pointer">
              <input
                type="checkbox"
                checked={allowExternal}
                onChange={(e) => setAllowExternal(e.target.checked)}
                className="mt-0.5 rounded border-slate-400"
              />
              <span>
                Consent to query configured external reputation APIs (Safe Browsing / VirusTotal / URLScan). Leave unchecked for private local analysis only.
              </span>
            </label>

            <button
              type="submit"
              disabled={loading}
              className="inline-flex items-center justify-center gap-2 px-6 py-2.5 rounded-xl text-sm font-bold bg-[#16D9F5] text-[#07111F] hover:bg-[#3ee3fa] transition-colors disabled:opacity-60 shrink-0"
            >
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  Analyzing...
                </>
              ) : (
                <>
                  <ScanSearch className="w-4 h-4" />
                  Analyze Threat
                </>
              )}
            </button>
          </div>
        </form>

        {error && (
          <div className="flex items-center gap-2 rounded-xl bg-[#FF5263]/15 border border-[#FF5263]/35 px-4 py-3 text-xs text-[#FF5263]">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}
      </div>

      {result && (
        <div className="space-y-4">
          {/* 10-step Pipeline Execution Summary */}
          <div className="scamnex-card rounded-2xl p-4">
            <p className="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-2.5">
              10-Step Verification Pipeline Completed
            </p>
            <div className="grid grid-cols-2 sm:grid-cols-5 gap-2">
              {result.pipeline_steps.map((ps) => (
                <div key={ps.step_number} className="scamnex-elevated rounded-lg p-2 text-[11px]">
                  <div className="flex items-center gap-1 font-semibold text-[#20C997]">
                    <CheckCircle2 className="w-3 h-3 shrink-0" />
                    <span className="truncate">
                      {ps.step_number}. {ps.name}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <InvestigationReportView investigation={result} />
        </div>
      )}
    </div>
  );
}
