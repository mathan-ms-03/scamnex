"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, Trash2 } from "lucide-react";
import { CommandShell } from "@/components/layout/CommandShell";
import { useApp } from "@/context/AppContext";
import { apiRequest } from "@/lib/api";
import { formatShortDate, getVerdictStyle } from "@/lib/utils";
import { ScanInvestigation } from "@/types/scamnex";

export default function ScanHistoryPage() {
  const { user, authLoading } = useApp();
  const [scans, setScans] = useState<ScanInvestigation[]>([]);
  const [verdictFilter, setVerdictFilter] = useState("");
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const qs = verdictFilter ? `?verdict=${encodeURIComponent(verdictFilter)}` : "";
      const list = await apiRequest<ScanInvestigation[]>(`/scans${qs}`);
      setScans(list);
    } catch {
      setScans([]);
    } finally {
      setLoading(false);
    }
  }, [verdictFilter]);

  useEffect(() => {
    if (!authLoading && user) load();
    else if (!authLoading) setLoading(false);
  }, [authLoading, user, load]);

  const handleDelete = async (id: string) => {
    await apiRequest(`/scans/${id}`, { method: "DELETE" });
    setScans((prev) => prev.filter((s) => s.scan_id !== id));
  };

  return (
    <CommandShell title="Scan History" subtitle="Review, open, or delete your past security investigations.">
      {!user && !authLoading ? (
        <div className="scamnex-card rounded-2xl p-6 text-sm space-y-3">
          <p>Sign in to view and manage your private scan history.</p>
          <Link href="/auth/login" className="inline-block px-4 py-2 rounded-lg bg-[#16D9F5] text-[#07111F] font-bold text-xs">
            Sign In
          </Link>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <select
              value={verdictFilter}
              onChange={(e) => setVerdictFilter(e.target.value)}
              className="rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#0B1728] px-3 py-2 text-xs font-semibold"
            >
              <option value="">All Verdicts</option>
              <option value="High Risk">High Risk</option>
              <option value="Suspicious">Suspicious</option>
              <option value="Needs Verification">Needs Verification</option>
              <option value="No Known Threat Detected">No Known Threat Detected</option>
            </select>
            <Link href="/scanner" className="px-4 py-2 rounded-xl text-xs font-bold bg-[#16D9F5] text-[#07111F]">
              + New Scan
            </Link>
          </div>

          {loading ? (
            <div className="scamnex-card rounded-2xl p-8 text-center text-sm text-slate-500">Loading scans...</div>
          ) : scans.length === 0 ? (
            <div className="scamnex-card rounded-2xl p-8 text-center text-sm text-slate-500">
              No scan records found for this filter.
            </div>
          ) : (
            <div className="space-y-3">
              {scans.map((s) => {
                const vs = getVerdictStyle(s.verdict);
                return (
                  <div key={s.scan_id} className="scamnex-card rounded-2xl p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                    <div className="min-w-0 space-y-1">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className={`text-[10px] font-bold px-2.5 py-0.5 rounded-full ${vs.badge}`}>
                          {s.verdict} ({s.risk_score}/100)
                        </span>
                        <span className="text-[11px] font-mono text-slate-400">
                          {s.detected_type.toUpperCase()} • Confidence: {s.confidence_level}
                        </span>
                        <span className="text-[11px] text-slate-400">{formatShortDate(s.created_at)}</span>
                      </div>
                      <p className="text-sm font-bold truncate">{s.scam_category}</p>
                      <p className="text-xs font-mono text-slate-500 dark:text-slate-400 truncate">{s.input_preview}</p>
                    </div>

                    <div className="flex items-center gap-2 shrink-0">
                      <Link
                        href={`/investigations/view?id=${s.scan_id}`}
                        className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold scamnex-elevated hover:border-[#16D9F5]"
                      >
                        Inspect <ArrowRight className="w-3.5 h-3.5" />
                      </Link>
                      <button
                        type="button"
                        onClick={() => handleDelete(s.scan_id)}
                        title="Delete scan"
                        className="p-2 rounded-lg text-slate-400 hover:text-[#FF5263] scamnex-elevated"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}
    </CommandShell>
  );
}
