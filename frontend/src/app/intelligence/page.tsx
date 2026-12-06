"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { AlertCircle, CheckCircle2, Flag, Network, Send } from "lucide-react";
import { CommandShell } from "@/components/layout/CommandShell";
import { RelationshipGraphCanvas } from "@/components/intelligence/RelationshipGraphCanvas";
import { IndiaScamExplorer } from "@/components/intelligence/IndiaScamExplorer";
import { useApp } from "@/context/AppContext";
import { apiRequest } from "@/lib/api";
import { RelationshipGraphData } from "@/types/scamnex";

interface CommunityFeedItem {
  id: string;
  threat_category: string;
  indicator_type: string;
  masked_identifier: string;
  observed_date: string;
  duplicate_count: number;
  verification_status: string;
}

export default function IntelligenceExplorerPage() {
  const { user } = useApp();
  const [tab, setTab] = useState<"graph" | "india" | "report">("graph");
  const [graph, setGraph] = useState<RelationshipGraphData | null>(null);
  const [feed, setFeed] = useState<CommunityFeedItem[]>([]);

  // Community Report Form
  const [category, setCategory] = useState("UPI payment scams");
  const [indType, setIndType] = useState("url");
  const [identifier, setIdentifier] = useState("");
  const [observedDate, setObservedDate] = useState(new Date().toISOString().slice(0, 10));
  const [description, setDescription] = useState("");
  const [evidence, setEvidence] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [reportMsg, setReportMsg] = useState<string | null>(null);
  const [reportErr, setReportErr] = useState<string | null>(null);

  const loadIntel = useCallback(() => {
    apiRequest<RelationshipGraphData>("/intelligence/graph").then(setGraph).catch(() => {});
    apiRequest<{ community_feed: CommunityFeedItem[] }>("/threats")
      .then((d) => setFeed(d.community_feed))
      .catch(() => {});
  }, []);

  useEffect(() => {
    loadIntel();
  }, [loadIntel]);

  const handleReportSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    setReportMsg(null);
    setReportErr(null);
    try {
      const res = await apiRequest<{ masked_identifier: string; verification_status: string; duplicate_count: number }>(
        "/reports",
        {
          method: "POST",
          body: JSON.stringify({
            threat_category: category,
            indicator_type: indType,
            submitted_identifier: identifier,
            description,
            supporting_evidence: evidence || null,
            observed_date: observedDate,
          }),
        }
      );
      setReportMsg(
        `Report logged as '${res.verification_status}' (${res.masked_identifier}, duplicate count: ${res.duplicate_count}). Reporter identity remains private.`
      );
      setIdentifier("");
      setDescription("");
      setEvidence("");
      loadIntel();
    } catch (err) {
      setReportErr(err instanceof Error ? err.message : "Could not submit report.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <CommandShell
      title="Scam Intelligence Explorer"
      subtitle="Relationship graph visualization, India 15-category scam playbooks, RBI UPI safety assistant, and anonymized community reporting."
    >
      <div className="flex flex-wrap gap-2">
        {[
          { id: "graph", label: "Relationship Graph & Feed", icon: Network },
          { id: "india", label: "India Intelligence & UPI Assistant", icon: AlertCircle },
          { id: "report", label: "Report Suspicious Indicator", icon: Flag },
        ].map((t) => {
          const Icon = t.icon;
          return (
            <button
              key={t.id}
              type="button"
              onClick={() => setTab(t.id as "graph" | "india" | "report")}
              className={`inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold border transition-colors ${
                tab === t.id
                  ? "bg-[#16D9F5] text-[#07111F] border-[#16D9F5]"
                  : "scamnex-card hover:border-[#16D9F5]"
              }`}
            >
              <Icon className="w-4 h-4" />
              {t.label}
            </button>
          );
        })}
      </div>

      {tab === "graph" && (
        <div className="space-y-6">
          {graph && <RelationshipGraphCanvas graph={graph} />}

          <div className="scamnex-card rounded-2xl p-6 space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div>
                <h3 className="text-base font-bold">Anonymized Community Threat Reports</h3>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Private phone numbers and emails are automatically masked; reporter identities are never published.
                </p>
              </div>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 dark:border-[#1A2E4B] text-slate-500">
                    <th className="py-2 pr-3">Masked Indicator</th>
                    <th className="py-2 pr-3">Category</th>
                    <th className="py-2 pr-3">Type</th>
                    <th className="py-2 pr-3">Observed</th>
                    <th className="py-2 pr-3">Reports</th>
                    <th className="py-2">Verification Tier</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200 dark:divide-[#1A2E4B]">
                  {feed.map((r) => (
                    <tr key={r.id}>
                      <td className="py-2.5 pr-3 font-mono font-semibold">{r.masked_identifier}</td>
                      <td className="py-2.5 pr-3">{r.threat_category}</td>
                      <td className="py-2.5 pr-3 font-mono">{r.indicator_type}</td>
                      <td className="py-2.5 pr-3">{r.observed_date}</td>
                      <td className="py-2.5 pr-3 font-mono">{r.duplicate_count}</td>
                      <td className="py-2.5">
                        <span
                          className={`px-2 py-0.5 rounded font-mono text-[10px] ${
                            r.verification_status === "independently_verified" || r.verification_status === "confirmed_authoritative"
                              ? "bg-[#20C997]/15 text-[#20C997]"
                              : r.verification_status === "under_review"
                              ? "bg-[#FFB84D]/15 text-[#FFB84D]"
                              : "bg-slate-200 dark:bg-[#102038] text-slate-500"
                          }`}
                        >
                          {r.verification_status}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {tab === "india" && <IndiaScamExplorer />}

      {tab === "report" && (
        <div className="max-w-2xl scamnex-card rounded-2xl p-6 space-y-5">
          <div>
            <h2 className="text-lg font-bold">Submit Community Threat Report</h2>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
              Reports start as &ldquo;user_reported&rdquo; until reviewed by moderators. Private phone numbers and email addresses are masked automatically.
            </p>
          </div>

          {!user ? (
            <div className="scamnex-elevated rounded-xl p-5 space-y-3 text-sm">
              <p>Please sign in to submit a moderated community threat report.</p>
              <Link href="/auth/login" className="inline-block px-4 py-2 rounded-lg font-bold text-xs bg-[#16D9F5] text-[#07111F]">
                Sign In to Report
              </Link>
            </div>
          ) : (
            <form onSubmit={handleReportSubmit} className="space-y-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold mb-1.5">Threat Category</label>
                  <select
                    value={category}
                    onChange={(e) => setCategory(e.target.value)}
                    className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3 py-2 text-sm"
                  >
                    <option>UPI payment scams</option>
                    <option>Fake KYC updates</option>
                    <option>Bank impersonation</option>
                    <option>Courier and delivery scams</option>
                    <option>Fake work-from-home offers</option>
                    <option>Job and recruitment scams</option>
                    <option>QR payment deception</option>
                    <option>Phishing and account takeover attempts</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold mb-1.5">Indicator Type</label>
                  <select
                    value={indType}
                    onChange={(e) => setIndType(e.target.value)}
                    className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3 py-2 text-sm"
                  >
                    <option value="url">URL</option>
                    <option value="domain">Domain</option>
                    <option value="upi_handle">UPI Handle (masked)</option>
                    <option value="phone_masked">Phone Number (masked)</option>
                    <option value="email_domain">Email Address / Domain</option>
                    <option value="message_pattern">Message Pattern</option>
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold mb-1.5">Suspicious URL or Identifier</label>
                  <input
                    required
                    value={identifier}
                    onChange={(e) => setIdentifier(e.target.value)}
                    placeholder="e.g. https://lookalike-site.xyz"
                    className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3 py-2 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold mb-1.5">Date Observed</label>
                  <input
                    required
                    type="date"
                    value={observedDate}
                    onChange={(e) => setObservedDate(e.target.value)}
                    className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3 py-2 text-sm"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold mb-1.5">Description (Do not include your OTP, PIN, or personal bank details)</label>
                <textarea
                  required
                  minLength={10}
                  rows={3}
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] p-3 text-sm"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold mb-1.5">Supporting Context (optional)</label>
                <input
                  value={evidence}
                  onChange={(e) => setEvidence(e.target.value)}
                  placeholder="Platform received on (SMS/WhatsApp), redacted snippet..."
                  className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3 py-2 text-sm"
                />
              </div>

              {reportMsg && (
                <div className="text-xs text-[#20C997] bg-[#20C997]/15 border border-[#20C997]/35 rounded-xl p-3 flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 shrink-0" />
                  <span>{reportMsg}</span>
                </div>
              )}
              {reportErr && <div className="text-xs text-[#FF5263]">{reportErr}</div>}

              <button
                type="submit"
                disabled={submitting}
                className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl font-bold text-sm bg-[#16D9F5] text-[#07111F]"
              >
                <Send className="w-4 h-4" />
                {submitting ? "Submitting..." : "Submit Report"}
              </button>
            </form>
          )}
        </div>
      )}
    </CommandShell>
  );
}
