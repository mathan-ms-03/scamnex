"use client";

import React, { useEffect, useState } from "react";
import { CommandShell } from "@/components/layout/CommandShell";
import { AdminGate } from "@/components/layout/AdminGate";
import { apiRequest } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { formatShortDate } from "@/lib/utils";

interface ProviderInfo {
  name: string;
  provider_key: string;
  configured: boolean;
  mode: string;
  model?: string;
}

interface IntegrationLog {
  id: string;
  provider_name: string;
  endpoint_action: string;
  status: string;
  latency_ms?: number;
  http_status?: number;
  error_summary?: string;
  created_at: string;
}

export default function AdminIntegrationsPage() {
  const { user } = useApp();
  const [data, setData] = useState<{ providers: ProviderInfo[]; recent_logs: IntegrationLog[] } | null>(null);

  useEffect(() => {
    if (user && (user.role === "admin" || user.role === "moderator")) {
      apiRequest<{ providers: ProviderInfo[]; recent_logs: IntegrationLog[] }>("/admin/integrations")
        .then(setData)
        .catch(() => {});
    }
  }, [user]);

  return (
    <CommandShell title="API Integration Status" subtitle="Server-side external provider readiness and call telemetry (API keys are never exposed).">
      <AdminGate>
        {data && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              {data.providers.map((p) => (
                <div key={p.provider_key} className="scamnex-card rounded-2xl p-5 space-y-2">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-sm font-bold">{p.name}</span>
                    <span
                      className={`px-2 py-0.5 rounded font-mono text-[10px] ${
                        p.configured ? "bg-[#20C997]/15 text-[#20C997]" : "bg-[#FFB84D]/15 text-[#FFB84D]"
                      }`}
                    >
                      {p.configured ? "LIVE KEY" : "FALLBACK"}
                    </span>
                  </div>
                  <p className="text-xs font-mono text-slate-400">Mode: {p.mode}</p>
                  {p.model && <p className="text-xs font-mono text-[#16D9F5]">Model: {p.model}</p>}
                </div>
              ))}
            </div>

            <div className="scamnex-card rounded-2xl p-5 space-y-3 overflow-x-auto">
              <h2 className="text-sm font-bold">Recent External Integration Logs</h2>
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 dark:border-[#1A2E4B] text-slate-500">
                    <th className="py-2 pr-3">Provider</th>
                    <th className="py-2 pr-3">Action</th>
                    <th className="py-2 pr-3">Status</th>
                    <th className="py-2 pr-3">Latency</th>
                    <th className="py-2 pr-3">Detail</th>
                    <th className="py-2">Time</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200 dark:divide-[#1A2E4B]">
                  {data.recent_logs.map((l) => (
                    <tr key={l.id}>
                      <td className="py-2.5 pr-3 font-mono font-semibold">{l.provider_name}</td>
                      <td className="py-2.5 pr-3 font-mono">{l.endpoint_action}</td>
                      <td className="py-2.5 pr-3 font-mono">{l.status}</td>
                      <td className="py-2.5 pr-3 font-mono">{l.latency_ms != null ? `${l.latency_ms} ms` : "—"}</td>
                      <td className="py-2.5 pr-3 text-slate-400">{l.error_summary || "OK"}</td>
                      <td className="py-2.5 text-slate-400">{formatShortDate(l.created_at)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </AdminGate>
    </CommandShell>
  );
}
