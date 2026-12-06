"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { Award, CheckSquare, ShieldCheck } from "lucide-react";
import { CommandShell } from "@/components/layout/CommandShell";
import { useApp } from "@/context/AppContext";
import { apiRequest } from "@/lib/api";

const CHECKLIST_LABELS: Record<string, string> = {
  upi_pin_never_for_receive: "Understand that UPI PIN is never required to receive funds or refunds",
  enabled_2fa_email_banking: "Enabled Two-Factor Authentication on primary email & WhatsApp",
  never_install_remote_apps: "Disabled unknown APK installs & avoid AnyDesk/TeamViewer on support calls",
  verify_domains_before_login: "Verify full root domains before entering passwords or banking credentials",
  saved_1930_helpline: "Saved India Cybercrime Helpline 1930 and bank fraud desk numbers",
  family_scam_briefing_done: "Briefed family elders on 'digital arrest' and emergency transfer verification",
};

interface ProfilePayload {
  user: { full_name: string; email: string; role: string };
  safety_checklist: Record<string, boolean>;
  awareness_score: number;
  awareness_disclaimer: string;
  stats: {
    total_scans: number;
    saved_investigations: number;
    completed_modules: number;
    frequent_scam_categories: { category: string; count: number }[];
  };
}

export default function PersonalProfilePage() {
  const { user, authLoading, refreshUser } = useApp();
  const [profile, setProfile] = useState<ProfilePayload | null>(null);
  const [saving, setSaving] = useState(false);

  const load = useCallback(() => {
    apiRequest<ProfilePayload>("/profile").then(setProfile).catch(() => {});
  }, []);

  useEffect(() => {
    if (!authLoading && user) load();
  }, [authLoading, user, load]);

  const toggleChecklist = async (key: string) => {
    if (!profile) return;
    setSaving(true);
    const updated = { ...profile.safety_checklist, [key]: !profile.safety_checklist[key] };
    try {
      const res = await apiRequest<{ awareness_score: number }>("/profile", {
        method: "PATCH",
        body: JSON.stringify({ safety_checklist: updated }),
      });
      setProfile({ ...profile, safety_checklist: updated, awareness_score: res.awareness_score });
      refreshUser();
    } finally {
      setSaving(false);
    }
  };

  return (
    <CommandShell title="Personal Protection Profile" subtitle="Your safety checklist, educational progress score, and frequent scam exposure.">
      {!user && !authLoading ? (
        <div className="scamnex-card rounded-2xl p-6 text-sm space-y-3">
          <p>Sign in to view your Personal Protection Profile.</p>
          <Link href="/auth/login" className="inline-block px-4 py-2 rounded-lg bg-[#16D9F5] text-[#07111F] font-bold text-xs">
            Sign In
          </Link>
        </div>
      ) : (
        profile && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <div className="scamnex-card rounded-2xl p-5 md:col-span-2 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold uppercase text-[#20C997] flex items-center gap-1.5">
                    <Award className="w-4 h-4" /> Digital Safety Awareness Score
                  </span>
                  <span className="text-2xl font-extrabold font-mono text-[#20C997]">
                    {profile.awareness_score}/100
                  </span>
                </div>
                <div className="h-2 rounded-full bg-slate-200 dark:bg-[#102038] overflow-hidden">
                  <div className="h-full bg-[#20C997]" style={{ width: `${profile.awareness_score}%` }} />
                </div>
                <p className="text-[11px] text-slate-500 dark:text-slate-400">
                  {profile.awareness_disclaimer}
                </p>
              </div>
              <div className="scamnex-card rounded-2xl p-5">
                <p className="text-xs text-slate-500">Total Scans</p>
                <p className="text-3xl font-extrabold font-mono mt-1">{profile.stats.total_scans}</p>
              </div>
              <div className="scamnex-card rounded-2xl p-5">
                <p className="text-xs text-slate-500">Lessons Completed</p>
                <p className="text-3xl font-extrabold font-mono text-[#4F8CFF] mt-1">
                  {profile.stats.completed_modules}
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="scamnex-card rounded-2xl p-6 space-y-4">
                <h2 className="text-base font-bold flex items-center gap-2">
                  <CheckSquare className="w-4 h-4 text-[#16D9F5]" />
                  Personal Digital Safety Checklist
                </h2>
                <div className="space-y-2.5">
                  {Object.entries(CHECKLIST_LABELS).map(([key, label]) => {
                    const checked = Boolean(profile.safety_checklist?.[key]);
                    return (
                      <label
                        key={key}
                        className="scamnex-elevated rounded-xl p-3 flex items-start gap-3 cursor-pointer"
                      >
                        <input
                          type="checkbox"
                          disabled={saving}
                          checked={checked}
                          onChange={() => toggleChecklist(key)}
                          className="mt-0.5"
                        />
                        <span className={`text-xs leading-relaxed ${checked ? "line-through text-slate-400" : ""}`}>
                          {label}
                        </span>
                      </label>
                    );
                  })}
                </div>
              </div>

              <div className="space-y-6">
                <div className="scamnex-card rounded-2xl p-6 space-y-3">
                  <h2 className="text-base font-bold">Frequently Encountered Scam Categories</h2>
                  {profile.stats.frequent_scam_categories.length === 0 ? (
                    <p className="text-xs text-slate-500">No flagged scam categories in your scan history yet.</p>
                  ) : (
                    <div className="space-y-2">
                      {profile.stats.frequent_scam_categories.map((c) => (
                        <div key={c.category} className="scamnex-elevated rounded-xl px-4 py-2.5 flex items-center justify-between text-xs">
                          <span className="font-semibold">{c.category}</span>
                          <span className="font-mono text-[#FFB84D] font-bold">{c.count} scan(s)</span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>

                <div className="scamnex-card rounded-2xl p-6 space-y-3">
                  <h2 className="text-base font-bold flex items-center gap-2">
                    <ShieldCheck className="w-4 h-4 text-[#20C997]" />
                    Quick Links
                  </h2>
                  <div className="flex flex-wrap gap-2 text-xs">
                    <Link href="/history" className="px-3 py-2 rounded-lg scamnex-elevated hover:border-[#16D9F5]">
                      Scan History
                    </Link>
                    <Link href="/investigations" className="px-3 py-2 rounded-lg scamnex-elevated hover:border-[#16D9F5]">
                      Saved Investigations ({profile.stats.saved_investigations})
                    </Link>
                    <Link href="/settings" className="px-3 py-2 rounded-lg scamnex-elevated hover:border-[#16D9F5]">
                      Privacy & Retention Settings
                    </Link>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )
      )}
    </CommandShell>
  );
}
