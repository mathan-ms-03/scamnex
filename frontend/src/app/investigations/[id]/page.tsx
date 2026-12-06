"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { CommandShell } from "@/components/layout/CommandShell";
import { InvestigationReportView } from "@/components/scanner/InvestigationReportView";
import { apiRequest } from "@/lib/api";
import { ScanInvestigation } from "@/types/scamnex";

export default function InvestigationDetailPage() {
  const params = useParams<{ id: string }>();
  const [inv, setInv] = useState<ScanInvestigation | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const load = useCallback(() => {
    if (!params?.id) return;
    setLoading(true);
    apiRequest<ScanInvestigation>(`/scans/${params.id}`)
      .then(setInv)
      .catch((e) => setError(e instanceof Error ? e.message : "Could not load investigation."))
      .finally(() => setLoading(false));
  }, [params?.id]);

  useEffect(() => {
    load();
  }, [load]);

  return (
    <CommandShell title="Explainable AI Investigation" subtitle="Full evidence breakdown, attack storyboard, and source transparency.">
      <div>
        <Link href="/history" className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#16D9F5] hover:underline">
          <ArrowLeft className="w-3.5 h-3.5" /> Back to Scan History
        </Link>
      </div>
      {loading && <div className="scamnex-card rounded-2xl p-8 text-center text-sm">Loading investigation...</div>}
      {error && <div className="scamnex-card rounded-2xl p-6 text-sm text-[#FF5263]">{error}</div>}
      {inv && <InvestigationReportView investigation={inv} onUpdated={load} />}
    </CommandShell>
  );
}
