"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  Activity,
  ArrowUpRight,
  BookOpen,
  Bookmark,
  CheckCircle2,
  ShieldAlert,
  ShieldCheck,
} from "lucide-react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { CommandShell } from "@/components/layout/CommandShell";
import { UniversalScannerWidget } from "@/components/scanner/UniversalScannerWidget";
import { useApp } from "@/context/AppContext";
import { apiRequest } from "@/lib/api";
import { formatShortDate, getVerdictStyle } from "@/lib/utils";

interface DashboardData {
  user_name: string;
  role: string;
  awareness_score: number;
  stats: {
    total_completed_scans: number;
    threats_detected: number;
    saved_investigations: number;
    unread_notifications: number;
  };
  scan_activity_timeline: { date: string; scans: number; flagged: number }[];
  risk_distribution: { name: string; count: number; color: string }[];
  recent_investigations: {
    scan_id: string;
    detected_type: string;
    input_preview: string;
    verdict: string;
    risk_score: number;
    scam_category: string;
    created_at: string;
  }[];
  latest_intelligence: {
    id: string;
    title: string;
    scam_category: string;
    severity: string;
    verification_status: string;
    is_demo_data: boolean;
  }[];
  recommended_lessons: {
    slug: string;
    title_en: string;
    category: string;
    difficulty: string;
    estimated_minutes: number;
    completed: boolean;
  }[];
  protection_insights: string[];
}

export default function DashboardPage() {
  const { user, authLoading } = useApp();
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);

  const loadDashboard = useCallback(async () => {
    try {
      const d = await apiRequest<DashboardData>("/dashboard");
      setData(d);
    } catch {
      setData(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (!authLoading && user) {
      loadDashboard();
    } else if (!authLoading && !user) {
      setLoading(false);
    }
  }, [authLoading, user, loadDashboard]);

  return (
    <CommandShell
      title={user ? `Welcome back, ${user.full_name}` : "SCAMNEX Security Command Center"}
      subtitle="Analyze suspicious URLs, messages, emails, screenshots, and QR codes in one unified workspace."
    >
      {/* Prominent Universal Input Component */}
      <UniversalScannerWidget compact onScanCompleted={() => user && loadDashboard()} />

      {!user && !authLoading && (
        <div className="scamnex-card rounded-2xl p-6 flex flex-col sm:flex-row items-center justify-between gap-4 border border-[#16D9F5]/30">
          <div>
            <h2 className="text-base font-bold">Sign in to unlock personal dashboard telemetry & saved investigations</h2>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
              You can scan anonymously anytime, or sign in to keep persistent scan history, awareness scores, and community reports.
            </p>
          </div>
          <Link href="/auth/login" className="px-4 py-2.5 rounded-xl text-xs font-bold bg-[#16D9F5] text-[#07111F] shrink-0">
            Sign In / Demo Accounts
          </Link>
        </div>
      )}

      {user && loading && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="scamnex-card rounded-2xl p-6 h-28 animate-pulse" />
          ))}
        </div>
      )}

      {user && data && (
        <>
          {/* Stat Widgets */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="scamnex-card rounded-2xl p-5 space-y-1">
              <div className="flex items-center justify-between text-xs text-slate-500">
                <span>Total Completed Scans</span>
                <Activity className="w-4 h-4 text-[#16D9F5]" />
              </div>
              <p className="text-3xl font-extrabold font-mono">{data.stats.total_completed_scans}</p>
            </div>

            <div className="scamnex-card rounded-2xl p-5 space-y-1">
              <div className="flex items-center justify-between text-xs text-slate-500">
                <span>Threats Detected</span>
                <ShieldAlert className="w-4 h-4 text-[#FF5263]" />
              </div>
              <p className="text-3xl font-extrabold font-mono text-[#FF5263]">{data.stats.threats_detected}</p>
            </div>

            <div className="scamnex-card rounded-2xl p-5 space-y-1">
              <div className="flex items-center justify-between text-xs text-slate-500">
                <span>Saved Investigations</span>
                <Bookmark className="w-4 h-4 text-[#4F8CFF]" />
              </div>
              <p className="text-3xl font-extrabold font-mono">{data.stats.saved_investigations}</p>
            </div>

            <div className="scamnex-card rounded-2xl p-5 space-y-1">
              <div className="flex items-center justify-between text-xs text-slate-500">
                <span>Awareness Progress</span>
                <ShieldCheck className="w-4 h-4 text-[#20C997]" />
              </div>
              <p className="text-3xl font-extrabold font-mono text-[#20C997]">{data.awareness_score}%</p>
            </div>
          </div>

          {/* Charts: Scan Activity Timeline + Risk Distribution */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="scamnex-card rounded-2xl p-5 space-y-3">
              <h3 className="text-sm font-bold">Scan Activity Timeline (Last 7 Days)</h3>
              <div className="h-60 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={data.scan_activity_timeline}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1A2E4B" opacity={0.35} />
                    <XAxis dataKey="date" stroke="#94A3B8" fontSize={11} />
                    <YAxis allowDecimals={false} stroke="#94A3B8" fontSize={11} />
                    <Tooltip contentStyle={{ backgroundColor: "#0B1728", borderColor: "#1A2E4B", fontSize: 12 }} />
                    <Area type="monotone" dataKey="scans" stroke="#16D9F5" fill="#16D9F5" fillOpacity={0.2} name="Total Scans" />
                    <Area type="monotone" dataKey="flagged" stroke="#FF5263" fill="#FF5263" fillOpacity={0.2} name="Flagged Threats" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="scamnex-card rounded-2xl p-5 space-y-3">
              <h3 className="text-sm font-bold">Risk Distribution Across Your Scans</h3>
              <div className="h-60 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.risk_distribution}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1A2E4B" opacity={0.35} />
                    <XAxis dataKey="name" stroke="#94A3B8" fontSize={10} />
                    <YAxis allowDecimals={false} stroke="#94A3B8" fontSize={11} />
                    <Tooltip contentStyle={{ backgroundColor: "#0B1728", borderColor: "#1A2E4B", fontSize: 12 }} />
                    <Bar dataKey="count" radius={[6, 6, 0, 0]} name="Scans">
                      {data.risk_distribution.map((entry, idx) => (
                        <Cell key={idx} fill={entry.color} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          {/* Recent Investigations + Latest Intelligence */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="scamnex-card rounded-2xl p-5 space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-bold">Recent Investigations</h3>
                <Link href="/history" className="text-xs font-semibold text-[#16D9F5] hover:underline">
                  View All →
                </Link>
              </div>
              {data.recent_investigations.length === 0 ? (
                <p className="text-xs text-slate-500 py-4">
                  No personal scans recorded yet. Run your first check above!
                </p>
              ) : (
                <div className="space-y-2.5">
                  {data.recent_investigations.map((item) => {
                    const vs = getVerdictStyle(item.verdict);
                    return (
                      <Link
                        key={item.scan_id}
                        href={`/investigations/view?id=${item.scan_id}`}
                        className="block scamnex-elevated rounded-xl p-3 hover:border-[#16D9F5] transition-colors"
                      >
                        <div className="flex items-center justify-between gap-2">
                          <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${vs.badge}`}>
                            {item.verdict} ({item.risk_score})
                          </span>
                          <span className="text-[11px] font-mono text-slate-400">
                            {formatShortDate(item.created_at)}
                          </span>
                        </div>
                        <p className="text-xs font-semibold mt-1.5 truncate">{item.input_preview}</p>
                        <p className="text-[11px] text-slate-500 dark:text-slate-400">
                          {item.detected_type.toUpperCase()} • {item.scam_category}
                        </p>
                      </Link>
                    );
                  })}
                </div>
              )}
            </div>

            <div className="scamnex-card rounded-2xl p-5 space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-bold">Latest Intelligence Briefings</h3>
                <Link href="/intelligence" className="text-xs font-semibold text-[#16D9F5] hover:underline">
                  Explore Graph →
                </Link>
              </div>
              <div className="space-y-2.5">
                {data.latest_intelligence.map((ci) => (
                  <div key={ci.id} className="scamnex-elevated rounded-xl p-3 flex items-center justify-between gap-2">
                    <div>
                      <p className="text-xs font-bold">{ci.title}</p>
                      <p className="text-[11px] text-slate-500 dark:text-slate-400">{ci.scam_category}</p>
                    </div>
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-[#FFB84D]/15 text-[#FFB84D] shrink-0">
                      {ci.is_demo_data ? "DEMO" : ci.verification_status}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Recommended Lessons + Protection Insights */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="scamnex-card rounded-2xl p-5 space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-bold flex items-center gap-2">
                  <BookOpen className="w-4 h-4 text-[#4F8CFF]" />
                  Recommended Security Lessons
                </h3>
                <Link href="/awareness" className="text-xs font-semibold text-[#16D9F5] hover:underline">
                  Awareness Center →
                </Link>
              </div>
              <div className="space-y-2">
                {data.recommended_lessons.map((les) => (
                  <Link
                    key={les.slug}
                    href="/awareness"
                    className="scamnex-elevated rounded-xl p-3 flex items-center justify-between hover:border-[#16D9F5]"
                  >
                    <div>
                      <p className="text-xs font-bold">{les.title_en}</p>
                      <p className="text-[11px] text-slate-500 capitalize">
                        {les.difficulty} • {les.estimated_minutes} min
                      </p>
                    </div>
                    {les.completed ? (
                      <CheckCircle2 className="w-4 h-4 text-[#20C997]" />
                    ) : (
                      <ArrowUpRight className="w-4 h-4 text-[#16D9F5]" />
                    )}
                  </Link>
                ))}
              </div>
            </div>

            <div className="scamnex-card rounded-2xl p-5 space-y-3">
              <h3 className="text-sm font-bold">Protection Insights</h3>
              <ul className="space-y-2.5 text-xs text-slate-600 dark:text-slate-300">
                {data.protection_insights.map((ins, i) => (
                  <li key={i} className="scamnex-elevated rounded-xl p-3 flex items-start gap-2">
                    <ShieldCheck className="w-4 h-4 text-[#20C997] shrink-0 mt-0.5" />
                    <span>{ins}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </>
      )}
    </CommandShell>
  );
}
