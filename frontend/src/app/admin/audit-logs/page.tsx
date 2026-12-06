"use client";

import React, { useEffect, useState } from "react";
import { CommandShell } from "@/components/layout/CommandShell";
import { AdminGate } from "@/components/layout/AdminGate";
import { apiRequest } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { formatShortDate } from "@/lib/utils";

interface AuditRow {
  id: string;
  actor_role: string;
  action: string;
  target_type: string;
  target_id?: string;
  details: Record<string, unknown>;
  created_at: string;
}

export default function AdminAuditLogsPage() {
  const { user } = useApp();
  const [logs, setLogs] = useState<AuditRow[]>([]);

  useEffect(() => {
    if (user?.role === "admin") {
      apiRequest<AuditRow[]>("/admin/audit-logs").then(setLogs).catch(() => {});
    }
  }, [user]);

  return (
    <CommandShell title="Security Audit Logs" subtitle="Immutable log of logins, role changes, moderations, and rule updates (Administrator only).">
      <AdminGate adminOnly>
        <div className="scamnex-card rounded-2xl p-5 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 dark:border-[#1A2E4B] text-slate-500">
                <th className="py-2 pr-3">Timestamp</th>
                <th className="py-2 pr-3">Actor Role</th>
                <th className="py-2 pr-3">Action</th>
                <th className="py-2 pr-3">Target</th>
                <th className="py-2">Details</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-[#1A2E4B]">
              {logs.map((l) => (
                <tr key={l.id}>
                  <td className="py-2.5 pr-3 whitespace-nowrap text-slate-400">{formatShortDate(l.created_at)}</td>
                  <td className="py-2.5 pr-3 font-mono uppercase text-[#16D9F5]">{l.actor_role}</td>
                  <td className="py-2.5 pr-3 font-mono font-semibold">{l.action}</td>
                  <td className="py-2.5 pr-3 font-mono">{l.target_type}</td>
                  <td className="py-2.5 font-mono text-slate-400">{JSON.stringify(l.details)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </AdminGate>
    </CommandShell>
  );
}
