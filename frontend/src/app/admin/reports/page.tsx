"use client";

import React, { useCallback, useEffect, useState } from "react";
import { CommandShell } from "@/components/layout/CommandShell";
import { AdminGate } from "@/components/layout/AdminGate";
import { apiRequest } from "@/lib/api";
import { useApp } from "@/context/AppContext";

interface AdminReport {
  id: string;
  threat_category: string;
  indicator_type: string;
  masked_identifier: string;
  description: string;
  observed_date: string;
  duplicate_count: number;
  verification_status: string;
  moderator_notes?: string;
}

export default function AdminReportsPage() {
  const { user } = useApp();
  const [reports, setReports] = useState<AdminReport[]>([]);
  const [notesMap, setNotesMap] = useState<Record<string, string>>({});
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  const load = useCallback(() => {
    apiRequest<AdminReport[]>("/admin/reports").then(setReports).catch(() => {});
  }, []);

  useEffect(() => {
    if (user && (user.role === "admin" || user.role === "moderator")) load();
  }, [user, load]);

  const moderate = async (id: string, verification_status: string) => {
    setStatusMsg(null);
    try {
      await apiRequest(`/admin/reports/${id}`, {
        method: "PATCH",
        body: JSON.stringify({
          verification_status,
          moderator_notes: notesMap[id]?.trim() || `Updated status to ${verification_status}`,
        }),
      });
      setStatusMsg(`Report updated to ${verification_status}.`);
      load();
    } catch (e) {
      setStatusMsg(e instanceof Error ? e.message : "Moderation update failed.");
    }
  };

  return (
    <CommandShell title="Community Report Moderation" subtitle="Review user submissions, inspect duplicate counts, and update verification tiers.">
      <AdminGate>
        {statusMsg && <div className="scamnex-card rounded-xl p-3 text-xs text-[#20C997]">{statusMsg}</div>}
        <div className="space-y-4">
          {reports.map((r) => (
            <div key={r.id} className="scamnex-card rounded-2xl p-5 space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <span className="text-sm font-mono font-bold text-[#16D9F5]">{r.masked_identifier}</span>
                  <span className="ml-2 text-xs text-slate-400">({r.threat_category} • {r.duplicate_count} report(s))</span>
                </div>
                <span className="px-2.5 py-0.5 rounded font-mono text-[10px] bg-[#FFB84D]/15 text-[#FFB84D]">
                  {r.verification_status}
                </span>
              </div>
              <p className="text-xs text-slate-600 dark:text-slate-300">{r.description}</p>
              <div className="flex flex-col sm:flex-row gap-2 pt-1">
                <input
                  type="text"
                  value={notesMap[r.id] ?? r.moderator_notes ?? ""}
                  onChange={(e) => setNotesMap((p) => ({ ...p, [r.id]: e.target.value }))}
                  placeholder="Moderator review rationale..."
                  className="flex-1 rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3 py-2 text-xs"
                />
                <div className="flex flex-wrap gap-1.5 text-[11px]">
                  {[
                    { s: "under_review", label: "Under Review" },
                    { s: "independently_verified", label: "Verify" },
                    { s: "confirmed_authoritative", label: "Authoritative" },
                    { s: "false_positive", label: "False Positive" },
                    { s: "rejected", label: "Reject" },
                  ].map((btn) => (
                    <button
                      key={btn.s}
                      type="button"
                      onClick={() => moderate(r.id, btn.s)}
                      className="px-3 py-1.5 rounded-lg font-semibold scamnex-elevated hover:border-[#16D9F5]"
                    >
                      {btn.label}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          ))}
        </div>
      </AdminGate>
    </CommandShell>
  );
}
