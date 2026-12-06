"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { CommandShell } from "@/components/layout/CommandShell";
import { AdminGate } from "@/components/layout/AdminGate";
import { apiRequest } from "@/lib/api";
import { useApp } from "@/context/AppContext";

interface AdminOverview {
  stats: {
    total_users: number;
    total_scans: number;
    total_reports: number;
    pending_reports: number;
    false_positive_flags: number;
  };
  category_distribution: { category: string; count: number }[];
  verdict_distribution: { verdict: string; count: number }[];
  integrations_summary: Record<string, string>;
}

export default function AdminOverviewPage() {
  const { user } = useApp();
  const [data, setData] = useState<AdminOverview | null>(null);

  useEffect(() => {
    if (user && (user.role === "admin" || user.role === "moderator")) {
      apiRequest<AdminOverview>("/admin/overview").then(setData).catch(() => {});
    }
  }, [user]);

  return (
    <CommandShell title="Admin Command Center" subtitle="Platform telemetry, moderation queue health, and integration readiness.">
      <AdminGate>
        {data && (
          <div className="space-y-6">
            <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
              {[
                { label: "Total Users", val: data.stats.total_users, color: "text-[#16D9F5]" },
                { label: "Total Scans", val: data.stats.total_scans, color: "text-[#4F8CFF]" },
                { label: "Community Reports", val: data.stats.total_reports, color: "text-white" },
                { label: "Pending Moderation", val: data.stats.pending_reports, color: "text-[#FFB84D]" },
                { label: "False Positive Flags", val: data.stats.false_positive_flags, color: "text-[#FF5263]" },
              ].map((s) => (
                <div key={s.label} className="scamnex-card rounded-2xl p-4">
                  <p className="text-xs text-slate-500">{s.label}</p>
                  <p className={`text-2xl font-extrabold font-mono mt-1 ${s.color}`}>{s.val}</p>
                </div>
              ))}
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="scamnex-card rounded-2xl p-5 space-y-3">
                <h2 className="text-sm font-bold">Scam Category Distribution</h2>
                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data.category_distribution}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#1A2E4B" opacity={0.35} />
                      <XAxis dataKey="category" stroke="#94A3B8" fontSize={10} />
                      <YAxis allowDecimals={false} stroke="#94A3B8" fontSize={11} />
                      <Tooltip contentStyle={{ backgroundColor: "#0B1728", borderColor: "#1A2E4B", fontSize: 12 }} />
                      <Bar dataKey="count" fill="#16D9F5" radius={[6, 6, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="scamnex-card rounded-2xl p-5 space-y-4">
                <h2 className="text-sm font-bold">API Integration Health Summary</h2>
                <div className="space-y-2.5">
                  {Object.entries(data.integrations_summary).map(([k, v]) => (
                    <div key={k} className="scamnex-elevated rounded-xl px-4 py-3 flex items-center justify-between text-xs">
                      <span className="font-mono font-semibold uppercase">{k}</span>
                      <span
                        className={`px-2 py-0.5 rounded font-mono ${
                          v === "configured" ? "bg-[#20C997]/15 text-[#20C997]" : "bg-[#FFB84D]/15 text-[#FFB84D]"
                        }`}
                      >
                        {v}
                      </span>
                    </div>
                  ))}
                </div>
                <div className="flex flex-wrap gap-2 pt-2 text-xs">
                  <Link href="/admin/reports" className="px-3 py-2 rounded-lg bg-[#16D9F5] text-[#07111F] font-bold">
                    Moderate Reports ({data.stats.pending_reports})
                  </Link>
                  <Link href="/admin/integrations" className="px-3 py-2 rounded-lg scamnex-elevated font-semibold">
                    Inspect Integration Logs
                  </Link>
                </div>
              </div>
            </div>
          </div>
        )}
      </AdminGate>
    </CommandShell>
  );
}
