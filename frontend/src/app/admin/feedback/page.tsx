"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { CommandShell } from "@/components/layout/CommandShell";
import { AdminGate } from "@/components/layout/AdminGate";
import { apiRequest } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { formatShortDate } from "@/lib/utils";

interface FpItem {
  investigation_id: string;
  scan_id: string;
  detected_type: string;
  input_preview: string;
  verdict: string;
  risk_score: number;
  false_positive_reason: string;
  flagged_at: string;
}

export default function AdminFeedbackPage() {
  const { user } = useApp();
  const [items, setItems] = useState<FpItem[]>([]);

  useEffect(() => {
    if (user && (user.role === "admin" || user.role === "moderator")) {
      apiRequest<FpItem[]>("/admin/feedback").then(setItems).catch(() => {});
    }
  }, [user]);

  return (
    <CommandShell title="Feedback & False-Positive Management" subtitle="Review user-disputed verdicts to refine heuristics and prevent over-blocking.">
      <AdminGate>
        {items.length === 0 ? (
          <div className="scamnex-card rounded-2xl p-8 text-center text-sm text-slate-500">
            No false-positive disputes currently flagged.
          </div>
        ) : (
          <div className="space-y-3">
            {items.map((fp) => (
              <div key={fp.investigation_id} className="scamnex-card rounded-2xl p-5 space-y-2">
                <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                  <span className="font-bold text-[#FFB84D]">
                    {fp.verdict} ({fp.risk_score}/100) • {fp.detected_type}
                  </span>
                  <span className="text-slate-400">{formatShortDate(fp.flagged_at)}</span>
                </div>
                <p className="text-xs font-mono text-slate-400 truncate">{fp.input_preview}</p>
                <p className="text-sm text-slate-700 dark:text-slate-200">
                  <strong>User Reason:</strong> {fp.false_positive_reason}
                </p>
                <Link href={`/investigations/view?id=${fp.scan_id}`} className="inline-block text-xs font-bold text-[#16D9F5] hover:underline">
                  Inspect Investigation →
                </Link>
              </div>
            ))}
          </div>
        )}
      </AdminGate>
    </CommandShell>
  );
}
