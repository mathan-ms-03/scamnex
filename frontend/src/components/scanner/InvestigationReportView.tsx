"use client";

import React, { useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  Bookmark,
  BookOpen,
  CheckCircle2,
  Clock,
  ExternalLink,
  Flag,
  Info,
  Layers,
  ShieldAlert,
  ShieldCheck,
} from "lucide-react";
import { apiRequest } from "@/lib/api";
import { formatShortDate, getSeverityStyle, getVerdictStyle } from "@/lib/utils";
import { ScanInvestigation } from "@/types/scamnex";
import { useApp } from "@/context/AppContext";

export function InvestigationReportView({
  investigation,
  onUpdated,
}: {
  investigation: ScanInvestigation;
  onUpdated?: () => void;
}) {
  const { user } = useApp();
  const [saving, setSaving] = useState(false);
  const [savedFlag, setSavedFlag] = useState(investigation.is_saved);
  const [notes, setNotes] = useState("");
  const [showSaveBox, setShowSaveBox] = useState(false);
  const [fpOpen, setFpOpen] = useState(false);
  const [fpReason, setFpReason] = useState("");
  const [fpDone, setFpDone] = useState(investigation.is_false_positive_flagged);
  const [actionMsg, setActionMsg] = useState<string | null>(null);

  const vStyle = getVerdictStyle(investigation.verdict);
  const meta = investigation.extracted_metadata || {};
  const limitations = Array.isArray(meta.limitations) ? (meta.limitations as string[]) : [];
  const upiDetails = Array.isArray(meta.upi_details)
    ? (meta.upi_details as Array<Record<string, string>>)
    : [];
  const authResults = (meta.auth_results as Record<string, string> | undefined) || undefined;

  const handleSave = async () => {
    setSaving(true);
    setActionMsg(null);
    try {
      await apiRequest(`/scans/${investigation.scan_id}/save`, {
        method: "POST",
        body: JSON.stringify({
          custom_title: `${investigation.detected_type.toUpperCase()} — ${investigation.scam_category}`,
          analyst_notes: notes,
          tags: [investigation.detected_type, investigation.verdict],
        }),
      });
      setSavedFlag(true);
      setShowSaveBox(false);
      setActionMsg("Investigation saved to your workspace.");
      onUpdated?.();
    } catch (e) {
      setActionMsg(e instanceof Error ? e.message : "Could not save investigation.");
    } finally {
      setSaving(false);
    }
  };

  const handleFlagFp = async () => {
    if (fpReason.trim().length < 5) return;
    setSaving(true);
    try {
      await apiRequest(`/scans/${investigation.scan_id}/feedback`, {
        method: "POST",
        body: JSON.stringify({ reason: fpReason.trim() }),
      });
      setFpDone(true);
      setFpOpen(false);
      setActionMsg("False-positive feedback submitted for moderator review.");
      onUpdated?.();
    } catch (e) {
      setActionMsg(e instanceof Error ? e.message : "Failed to submit feedback.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Verdict & Score Header */}
      <div className="scamnex-card rounded-2xl p-6 space-y-5">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
          <div className="space-y-2">
            <div className="flex flex-wrap items-center gap-2.5">
              <span className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold ${vStyle.badge}`}>
                {investigation.verdict === "No Known Threat Detected" ? (
                  <ShieldCheck className="w-3.5 h-3.5" />
                ) : (
                  <ShieldAlert className="w-3.5 h-3.5" />
                )}
                {investigation.verdict}
              </span>
              <span className="px-2.5 py-1 rounded-full text-xs font-mono bg-slate-100 dark:bg-[#102038] text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-[#1A2E4B]">
                Confidence: {investigation.confidence_level}
              </span>
              <span className="px-2.5 py-1 rounded-full text-xs font-mono bg-slate-100 dark:bg-[#102038] text-slate-600 dark:text-slate-400">
                Type: {investigation.detected_type}
              </span>
            </div>
            <h2 className="text-xl font-bold">{investigation.scam_category}</h2>
            <p className="text-xs font-mono text-slate-500 dark:text-slate-400 break-all">
              Input Preview: {investigation.input_preview}
            </p>
          </div>

          <div className="flex items-center gap-5 shrink-0">
            <div className="text-right">
              <p className="text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400 font-semibold">
                Explainable Risk Score
              </p>
              <p className="text-4xl font-extrabold font-mono" style={{ color: vStyle.accent }}>
                {investigation.risk_score}
                <span className="text-base text-slate-400 font-normal">/100</span>
              </p>
              <p className="text-[11px] text-slate-500 dark:text-slate-400">
                Mode: {investigation.analysis_mode.replace(/_/g, " ")}
              </p>
            </div>
          </div>
        </div>

        {/* Score Meter */}
        <div className="space-y-1.5">
          <div className="h-2.5 w-full rounded-full bg-slate-200 dark:bg-[#102038] overflow-hidden">
            <div
              className={`h-full rounded-full transition-all duration-500 ${vStyle.bar}`}
              style={{ width: `${Math.max(4, investigation.risk_score)}%` }}
            />
          </div>
          <div className="flex justify-between text-[11px] text-slate-500 dark:text-slate-400">
            <span>0 — No Known Indicators</span>
            <span>35 — Suspicious</span>
            <span>65+ — High Risk</span>
          </div>
        </div>

        {/* Simple Language Summary + Localized Explanation */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <div className="scamnex-elevated rounded-xl p-4 space-y-1.5">
            <p className="text-xs font-bold uppercase tracking-wider text-[#16D9F5]">
              Plain-Language Assessment
            </p>
            <p className="text-sm leading-relaxed text-slate-800 dark:text-slate-200">
              {investigation.summary_explanation}
            </p>
          </div>

          {investigation.localized_explanation && (
            <div className="scamnex-elevated rounded-xl p-4 space-y-1.5">
              <p className="text-xs font-bold uppercase tracking-wider text-[#4F8CFF]">
                Selected Language Explanation
              </p>
              <p className="text-sm leading-relaxed text-slate-800 dark:text-slate-200">
                {investigation.localized_explanation}
              </p>
            </div>
          )}
        </div>

        {/* Action Toolbar */}
        <div className="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-slate-200 dark:border-[#1A2E4B]">
          <div className="flex items-center gap-2 text-xs text-slate-500 dark:text-slate-400">
            <Clock className="w-3.5 h-3.5" />
            <span>Analyzed {formatShortDate(investigation.created_at)}</span>
            <span className="font-mono">• ID: {investigation.scan_id.slice(0, 8)}</span>
          </div>

          {user && (
            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                onClick={() => setShowSaveBox((p) => !p)}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold border transition-colors ${
                  savedFlag
                    ? "bg-[#20C997]/15 text-[#20C997] border-[#20C997]/35"
                    : "border-slate-300 dark:border-[#1A2E4B] hover:border-[#16D9F5]"
                }`}
              >
                <Bookmark className="w-3.5 h-3.5" />
                {savedFlag ? "Saved Investigation" : "Save Investigation"}
              </button>

              <button
                type="button"
                onClick={() => setFpOpen((p) => !p)}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold border transition-colors ${
                  fpDone
                    ? "bg-[#FFB84D]/15 text-[#FFB84D] border-[#FFB84D]/35"
                    : "border-slate-300 dark:border-[#1A2E4B] hover:border-[#FFB84D]"
                }`}
              >
                <Flag className="w-3.5 h-3.5" />
                {fpDone ? "False Positive Flagged" : "Report False Positive"}
              </button>
            </div>
          )}
        </div>

        {actionMsg && (
          <div className="text-xs px-3 py-2 rounded-lg bg-[#16D9F5]/10 text-[#16D9F5] border border-[#16D9F5]/30">
            {actionMsg}
          </div>
        )}

        {showSaveBox && (
          <div className="scamnex-elevated rounded-xl p-4 space-y-3">
            <label className="block text-xs font-semibold">Analyst Notes (optional)</label>
            <textarea
              rows={2}
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="Add investigation context or source reminder..."
              className="w-full rounded-lg border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] p-2.5 text-sm"
            />
            <button
              type="button"
              disabled={saving}
              onClick={handleSave}
              className="px-4 py-2 rounded-lg text-xs font-semibold bg-[#16D9F5] text-[#07111F] disabled:opacity-50"
            >
              {saving ? "Saving..." : "Confirm Save"}
            </button>
          </div>
        )}

        {fpOpen && (
          <div className="scamnex-elevated rounded-xl p-4 space-y-3">
            <label className="block text-xs font-semibold">Why do you believe this classification is inaccurate?</label>
            <textarea
              rows={2}
              value={fpReason}
              onChange={(e) => setFpReason(e.target.value)}
              placeholder="Explain why this domain or message is legitimate..."
              className="w-full rounded-lg border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] p-2.5 text-sm"
            />
            <button
              type="button"
              disabled={saving || fpReason.trim().length < 5}
              onClick={handleFlagFp}
              className="px-4 py-2 rounded-lg text-xs font-semibold bg-[#FFB84D] text-[#07111F] disabled:opacity-50"
            >
              Submit Feedback
            </button>
          </div>
        )}
      </div>

      {/* UPI / Email Auth / Image Forensics Modality Highlights */}
      {upiDetails.length > 0 && (
        <div className="scamnex-card rounded-2xl p-5 border-l-4 border-l-[#FF5263] space-y-3">
          <h3 className="text-sm font-bold flex items-center gap-2 text-[#FF5263]">
            <AlertTriangle className="w-4 h-4" />
            Extracted UPI Payment URI Warning
          </h3>
          {upiDetails.map((u, idx) => (
            <div key={idx} className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs scamnex-elevated rounded-xl p-3">
              <div><span className="text-slate-400 block">Payee VPA</span><span className="font-mono font-semibold">{u.payee_vpa || "—"}</span></div>
              <div><span className="text-slate-400 block">Payee Name</span><span className="font-semibold">{u.payee_name || "—"}</span></div>
              <div><span className="text-slate-400 block">Preset Amount</span><span className="font-mono font-semibold">{u.amount ? `${u.currency || "INR"} ${u.amount}` : "Open"}</span></div>
              <div><span className="text-slate-400 block">Action</span><span className="font-mono">{u.action}</span></div>
            </div>
          ))}
          <p className="text-xs text-slate-600 dark:text-slate-300">
            RBI Reminder: Scanning a QR code or entering your UPI PIN ONLY sends money OUT. Never scan a QR code or enter your PIN to receive money or refunds.
          </p>
        </div>
      )}

      {authResults && (
        <div className="scamnex-card rounded-2xl p-5 space-y-3">
          <h3 className="text-sm font-bold">Email Authentication Inspection</h3>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
            {Object.entries(authResults).map(([k, v]) => (
              <div key={k} className="scamnex-elevated rounded-xl p-3">
                <span className="text-slate-400 block font-mono uppercase">{k}</span>
                <span className="font-semibold">{String(v)}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {limitations.length > 0 && (
        <div className="scamnex-card rounded-2xl p-5 border-l-4 border-l-[#FFB84D] space-y-2">
          <h3 className="text-sm font-bold flex items-center gap-2 text-[#FFB84D]">
            <Info className="w-4 h-4" />
            What Can & Cannot Be Established From This Screenshot
          </h3>
          <ul className="list-disc pl-5 text-xs text-slate-600 dark:text-slate-300 space-y-1">
            {limitations.map((lim, i) => (
              <li key={i}>{lim}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Evidence Breakdown + Attack Storyboard */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="scamnex-card rounded-2xl p-6 space-y-4">
          <h3 className="text-base font-bold flex items-center gap-2">
            <Layers className="w-4 h-4 text-[#16D9F5]" />
            Evidence Breakdown ({investigation.evidence.length})
          </h3>
          {investigation.evidence.length === 0 ? (
            <div className="scamnex-elevated rounded-xl p-4 text-sm text-slate-500 dark:text-slate-400">
              No suspicious indicators triggered across the executed checks. Continue applying verification hygiene before sharing credentials or funds.
            </div>
          ) : (
            <div className="space-y-3">
              {investigation.evidence.map((ev, idx) => (
                <div key={idx} className="scamnex-elevated rounded-xl p-4 space-y-1.5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-sm font-semibold">{ev.title}</span>
                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase border ${getSeverityStyle(ev.severity)}`}>
                      {ev.severity}
                    </span>
                  </div>
                  {ev.observed_value && (
                    <p className="text-xs font-mono text-[#16D9F5] break-all">
                      Observed: {ev.observed_value}
                    </p>
                  )}
                  <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
                    <strong>Why it matters:</strong> {ev.why_it_matters}
                  </p>
                  <p className="text-[10px] font-mono text-slate-400">
                    Engine: {ev.source_engine} • Code: {ev.indicator_code}
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="space-y-6">
          {/* Attack Storyboard */}
          <div className="scamnex-card rounded-2xl p-6 space-y-4">
            <h3 className="text-base font-bold">Attack Storyboard</h3>
            {investigation.attack_storyboard.length === 0 ? (
              <p className="text-sm text-slate-500 dark:text-slate-400">
                No multi-stage manipulation chain inferred from the submitted evidence.
              </p>
            ) : (
              <div className="space-y-3">
                {investigation.attack_storyboard.map((st) => (
                  <div key={st.step} className="flex gap-3">
                    <div className="w-7 h-7 rounded-full bg-[#16D9F5]/15 border border-[#16D9F5]/40 text-[#16D9F5] flex items-center justify-center text-xs font-bold shrink-0">
                      {st.step}
                    </div>
                    <div className="scamnex-elevated rounded-xl p-3 flex-1">
                      <p className="text-xs font-bold uppercase tracking-wider text-[#4F8CFF]">
                        {st.stage}
                      </p>
                      <p className="text-xs text-slate-700 dark:text-slate-300 mt-1">
                        {st.description}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Recommended Next Actions */}
          <div className="scamnex-card rounded-2xl p-6 space-y-3">
            <h3 className="text-base font-bold flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-[#20C997]" />
              Recommended Next Actions
            </h3>
            <ul className="space-y-2 text-sm text-slate-700 dark:text-slate-300">
              {investigation.recommended_actions.map((act, i) => (
                <li key={i} className="flex items-start gap-2">
                  <span className="text-[#20C997] font-bold">•</span>
                  <span>{act}</span>
                </li>
              ))}
            </ul>
            <div className="pt-2 flex flex-wrap gap-2">
              <Link
                href="/emergency"
                className="text-xs font-semibold text-[#FF5263] hover:underline"
              >
                Already interacted or lost money? Open Emergency Assistant →
              </Link>
            </div>
          </div>
        </div>
      </div>

      {/* Source Transparency & Safety Education */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 scamnex-card rounded-2xl p-6 space-y-3">
          <h3 className="text-base font-bold">Source Transparency & Pipeline Audit</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 dark:border-[#1A2E4B] text-slate-500">
                  <th className="py-2 pr-3">Engine / Source</th>
                  <th className="py-2 pr-3">Status</th>
                  <th className="py-2">Detail</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-[#1A2E4B]">
                {investigation.source_transparency.map((src, idx) => (
                  <tr key={idx}>
                    <td className="py-2.5 pr-3 font-semibold whitespace-nowrap">{src.source}</td>
                    <td className="py-2.5 pr-3">
                      <span
                        className={`px-2 py-0.5 rounded font-mono text-[10px] ${
                          src.status === "executed"
                            ? "bg-[#20C997]/15 text-[#20C997]"
                            : src.status === "blocked_ssrf"
                            ? "bg-[#FF5263]/15 text-[#FF5263]"
                            : "bg-slate-200 dark:bg-[#102038] text-slate-500"
                        }`}
                      >
                        {src.status}
                      </span>
                    </td>
                    <td className="py-2.5 text-slate-600 dark:text-slate-300">{src.detail}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="scamnex-card rounded-2xl p-6 space-y-3">
          <h3 className="text-base font-bold flex items-center gap-2">
            <BookOpen className="w-4 h-4 text-[#4F8CFF]" />
            Relevant Safety Education
          </h3>
          <p className="text-sm font-semibold">{investigation.safety_education?.title}</p>
          <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
            {investigation.safety_education?.key_tip}
          </p>
          <div className="space-y-1.5 pt-1">
            {investigation.safety_education?.official_resources?.map((res, i) => (
              <a
                key={i}
                href={res.url}
                target="_blank"
                rel="noreferrer"
                className="flex items-center justify-between text-xs px-3 py-2 rounded-lg scamnex-elevated hover:border-[#16D9F5] transition-colors"
              >
                <span>{res.name}</span>
                <ExternalLink className="w-3.5 h-3.5 text-[#16D9F5]" />
              </a>
            ))}
          </div>
          <Link href="/awareness" className="inline-block text-xs font-semibold text-[#16D9F5] hover:underline pt-1">
            Explore Interactive Lessons →
          </Link>
        </div>
      </div>
    </div>
  );
}
