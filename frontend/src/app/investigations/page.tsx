"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, Bookmark } from "lucide-react";
import { CommandShell } from "@/components/layout/CommandShell";
import { useApp } from "@/context/AppContext";
import { apiRequest } from "@/lib/api";
import { formatShortDate, getVerdictStyle } from "@/lib/utils";

interface SavedItem {
  saved_id: string;
  scan_id: string;
  custom_title: string;
  analyst_notes?: string;
  verdict: string;
  risk_score: number;
  confidence_level: string;
  scam_category: string;
  detected_type: string;
  input_preview: string;
  created_at: string;
}

export default function SavedInvestigationsPage() {
  const { user, authLoading } = useApp();
  const [items, setItems] = useState<SavedItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!authLoading && user) {
      apiRequest<SavedItem[]>("/investigations")
        .then(setItems)
        .catch(() => setItems([]))
        .finally(() => setLoading(false));
    } else if (!authLoading) {
      setLoading(false);
    }
  }, [authLoading, user]);

  return (
    <CommandShell title="Saved Investigations" subtitle="Bookmarked threat investigations and analyst notes.">
      {!user && !authLoading ? (
        <div className="scamnex-card rounded-2xl p-6 text-sm space-y-3">
          <p>Sign in to view your saved investigations.</p>
          <Link href="/auth/login" className="inline-block px-4 py-2 rounded-lg bg-[#16D9F5] text-[#07111F] font-bold text-xs">
            Sign In
          </Link>
        </div>
      ) : loading ? (
        <div className="scamnex-card rounded-2xl p-8 text-center text-sm text-slate-500">Loading saved investigations...</div>
      ) : items.length === 0 ? (
        <div className="scamnex-card rounded-2xl p-8 text-center space-y-2">
          <Bookmark className="w-8 h-8 text-[#16D9F5] mx-auto" />
          <p className="text-sm font-semibold">No saved investigations yet</p>
          <p className="text-xs text-slate-500">Run a scan and click &ldquo;Save Investigation&rdquo; on any report to pin it here.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {items.map((item) => {
            const vs = getVerdictStyle(item.verdict);
            return (
              <div key={item.saved_id} className="scamnex-card rounded-2xl p-5 space-y-3">
                <div className="flex items-center justify-between gap-2">
                  <span className={`text-[10px] font-bold px-2.5 py-0.5 rounded-full ${vs.badge}`}>
                    {item.verdict} ({item.risk_score}/100)
                  </span>
                  <span className="text-[11px] text-slate-400">{formatShortDate(item.created_at)}</span>
                </div>
                <h3 className="text-base font-bold">{item.custom_title}</h3>
                <p className="text-xs font-mono text-slate-500 truncate">{item.input_preview}</p>
                {item.analyst_notes && (
                  <p className="text-xs scamnex-elevated rounded-xl p-3 text-slate-600 dark:text-slate-300">
                    Notes: {item.analyst_notes}
                  </p>
                )}
                <Link
                  href={`/investigations/view?id=${item.scan_id}`}
                  className="inline-flex items-center gap-1.5 text-xs font-bold text-[#16D9F5] hover:underline"
                >
                  Open Full Investigation <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>
            );
          })}
        </div>
      )}
    </CommandShell>
  );
}
