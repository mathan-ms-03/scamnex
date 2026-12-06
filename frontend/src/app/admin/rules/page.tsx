"use client";

import React, { useCallback, useEffect, useState } from "react";
import { CommandShell } from "@/components/layout/CommandShell";
import { AdminGate } from "@/components/layout/AdminGate";
import { apiRequest } from "@/lib/api";
import { useApp } from "@/context/AppContext";

interface DetectionRule {
  id: string;
  code: string;
  name: string;
  category: string;
  severity: string;
  weight: number;
  pattern_summary: string;
  is_enabled: boolean;
}

export default function AdminRulesPage() {
  const { user } = useApp();
  const [rules, setRules] = useState<DetectionRule[]>([]);
  const [msg, setMsg] = useState<string | null>(null);

  const load = useCallback(() => {
    apiRequest<DetectionRule[]>("/admin/rules").then(setRules).catch(() => {});
  }, []);

  useEffect(() => {
    if (user && (user.role === "admin" || user.role === "moderator")) load();
  }, [user, load]);

  const toggleRule = async (r: DetectionRule) => {
    setMsg(null);
    try {
      await apiRequest(`/admin/rules/${r.id}`, {
        method: "PATCH",
        body: JSON.stringify({ is_enabled: !r.is_enabled }),
      });
      setMsg(`Rule ${r.code} updated.`);
      load();
    } catch (e) {
      setMsg(e instanceof Error ? e.message : "Only Administrators can modify rules.");
    }
  };

  return (
    <CommandShell title="Detection Rule Management" subtitle="Inspect and configure independent deterministic rule weights and active status.">
      <AdminGate>
        {msg && <div className="scamnex-card rounded-xl p-3 text-xs text-[#16D9F5]">{msg}</div>}
        <div className="space-y-3">
          {rules.map((r) => (
            <div key={r.id} className="scamnex-card rounded-2xl p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-mono font-bold text-[#16D9F5]">{r.code}</span>
                  <span className="text-[10px] font-mono uppercase px-2 py-0.5 rounded bg-[#FFB84D]/15 text-[#FFB84D]">
                    {r.severity} (weight {r.weight})
                  </span>
                </div>
                <p className="text-sm font-bold">{r.name}</p>
                <p className="text-xs text-slate-600 dark:text-slate-300">{r.pattern_summary}</p>
              </div>
              {user?.role === "admin" && (
                <button
                  type="button"
                  onClick={() => toggleRule(r)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-bold shrink-0 ${
                    r.is_enabled ? "bg-[#20C997]/15 text-[#20C997]" : "bg-slate-500/20 text-slate-400"
                  }`}
                >
                  {r.is_enabled ? "ENABLED" : "DISABLED"}
                </button>
              )}
            </div>
          ))}
        </div>
      </AdminGate>
    </CommandShell>
  );
}
