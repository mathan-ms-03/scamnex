"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Save, Trash2 } from "lucide-react";
import { CommandShell } from "@/components/layout/CommandShell";
import { useApp } from "@/context/AppContext";
import { apiRequest } from "@/lib/api";
import { LanguageCode } from "@/types/scamnex";

export default function SettingsPage() {
  const { user, authLoading, theme, setTheme, language, setLanguage, refreshUser } = useApp();
  const [allowExternal, setAllowExternal] = useState(false);
  const [storeScanContent, setStoreScanContent] = useState(true);
  const [retentionDays, setRetentionDays] = useState(30);
  const [msg, setMsg] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (user?.profile) {
      setAllowExternal(user.profile.allow_external_lookup);
      setStoreScanContent(user.profile.store_scan_content);
      setRetentionDays(user.profile.retention_days);
    }
  }, [user]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setMsg(null);
    try {
      await apiRequest("/profile", {
        method: "PATCH",
        body: JSON.stringify({
          preferred_language: language,
          theme_preference: theme,
          allow_external_lookup: allowExternal,
          store_scan_content: storeScanContent,
          retention_days: retentionDays,
        }),
      });
      await refreshUser();
      setMsg("Preferences and privacy controls saved.");
    } catch (err) {
      setMsg(err instanceof Error ? err.message : "Save failed.");
    } finally {
      setSaving(false);
    }
  };

  const handlePurgeAll = async () => {
    const res = await apiRequest<{ purged_scans: number }>("/profile/purge-expired?delete_all_my_scans=true", {
      method: "POST",
    });
    setMsg(`Purged ${res.purged_scans} stored scan record(s) from your account.`);
  };

  return (
    <CommandShell title="Settings & Privacy Controls" subtitle="Manage appearance, multilingual preferences, external API consent, and scan data retention.">
      {!user && !authLoading ? (
        <div className="scamnex-card rounded-2xl p-6 text-sm space-y-3">
          <p>Sign in to manage persistent account privacy and retention settings.</p>
          <Link href="/auth/login" className="inline-block px-4 py-2 rounded-lg bg-[#16D9F5] text-[#07111F] font-bold text-xs">
            Sign In
          </Link>
        </div>
      ) : (
        <div className="max-w-2xl space-y-6">
          <form onSubmit={handleSave} className="scamnex-card rounded-2xl p-6 space-y-5">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold mb-1.5">Theme Mode</label>
                <select
                  value={theme}
                  onChange={(e) => setTheme(e.target.value as "dark" | "light")}
                  className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3 py-2 text-sm"
                >
                  <option value="dark">Dark Command Center (Default)</option>
                  <option value="light">Light Clean Surface</option>
                </select>
              </div>
              <div>
                <label className="block text-xs font-semibold mb-1.5">Default Explanation Language</label>
                <select
                  value={language}
                  onChange={(e) => setLanguage(e.target.value as LanguageCode)}
                  className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3 py-2 text-sm"
                >
                  <option value="en">English</option>
                  <option value="ta">தமிழ் (Tamil)</option>
                  <option value="tanglish">Tanglish</option>
                  <option value="hi">हिन्दी (Hindi)</option>
                </select>
              </div>
            </div>

            <div className="space-y-3 pt-2 border-t border-slate-200 dark:border-[#1A2E4B]">
              <h2 className="text-sm font-bold">Data Minimization & Consent</h2>
              <label className="scamnex-elevated rounded-xl p-3.5 flex items-start gap-3 text-xs cursor-pointer">
                <input
                  type="checkbox"
                  checked={allowExternal}
                  onChange={(e) => setAllowExternal(e.target.checked)}
                  className="mt-0.5"
                />
                <span>
                  Allow external reputation API queries by default (Safe Browsing, VirusTotal, URLScan). Keep unchecked to require explicit per-scan opt-in.
                </span>
              </label>

              <label className="scamnex-elevated rounded-xl p-3.5 flex items-start gap-3 text-xs cursor-pointer">
                <input
                  type="checkbox"
                  checked={storeScanContent}
                  onChange={(e) => setStoreScanContent(e.target.checked)}
                  className="mt-0.5"
                />
                <span>
                  Store masked scan previews in personal history (disable to store verdicts without raw message bodies).
                </span>
              </label>

              <div>
                <label className="block text-xs font-semibold mb-1.5">
                  Auto-Retention Window (days): <span className="font-mono text-[#16D9F5]">{retentionDays}</span>
                </label>
                <input
                  type="range"
                  min={1}
                  max={365}
                  value={retentionDays}
                  onChange={(e) => setRetentionDays(Number(e.target.value))}
                  className="w-full"
                />
              </div>
            </div>

            {msg && (
              <div className="text-xs px-3 py-2 rounded-lg bg-[#20C997]/15 text-[#20C997] border border-[#20C997]/35">
                {msg}
              </div>
            )}

            <button
              type="submit"
              disabled={saving}
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl font-bold text-sm bg-[#16D9F5] text-[#07111F]"
            >
              <Save className="w-4 h-4" />
              {saving ? "Saving..." : "Save Settings"}
            </button>
          </form>

          <div className="scamnex-card rounded-2xl p-6 border border-[#FF5263]/35 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h3 className="text-sm font-bold text-[#FF5263]">Clear Personal Scan History</h3>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Permanently remove all stored scan investigations associated with your account.
              </p>
            </div>
            <button
              type="button"
              onClick={handlePurgeAll}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-bold bg-[#FF5263]/15 text-[#FF5263] border border-[#FF5263]/35 hover:bg-[#FF5263]/25 shrink-0"
            >
              <Trash2 className="w-3.5 h-3.5" />
              Purge All Scans
            </button>
          </div>
        </div>
      )}
    </CommandShell>
  );
}
