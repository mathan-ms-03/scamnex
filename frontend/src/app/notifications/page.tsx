"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Bell, Check } from "lucide-react";
import { CommandShell } from "@/components/layout/CommandShell";
import { useApp } from "@/context/AppContext";
import { apiRequest } from "@/lib/api";
import { formatShortDate } from "@/lib/utils";

interface Notif {
  id: string;
  title: string;
  message: string;
  notification_type: string;
  link_url?: string;
  is_read: boolean;
  created_at: string;
}

export default function NotificationsPage() {
  const { user, authLoading } = useApp();
  const [items, setItems] = useState<Notif[]>([]);

  useEffect(() => {
    if (!authLoading && user) {
      apiRequest<Notif[]>("/notifications").then(setItems).catch(() => {});
    }
  }, [authLoading, user]);

  const markRead = async (id: string) => {
    await apiRequest(`/notifications/${id}/read`, { method: "PATCH" });
    setItems((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)));
  };

  return (
    <CommandShell title="Notifications" subtitle="Security alerts, report moderation updates, and scan notices.">
      {!user && !authLoading ? (
        <div className="scamnex-card rounded-2xl p-6 text-sm space-y-3">
          <p>Sign in to view your notifications.</p>
          <Link href="/auth/login" className="inline-block px-4 py-2 rounded-lg bg-[#16D9F5] text-[#07111F] font-bold text-xs">
            Sign In
          </Link>
        </div>
      ) : items.length === 0 ? (
        <div className="scamnex-card rounded-2xl p-8 text-center text-sm text-slate-500">
          <Bell className="w-8 h-8 text-[#16D9F5] mx-auto mb-2" />
          No notifications right now.
        </div>
      ) : (
        <div className="space-y-3">
          {items.map((n) => (
            <div
              key={n.id}
              className={`scamnex-card rounded-2xl p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 ${
                !n.is_read ? "border-l-4 border-l-[#16D9F5]" : "opacity-80"
              }`}
            >
              <div className="space-y-1">
                <div className="flex items-center gap-2 text-[11px] text-slate-400">
                  <span className="uppercase font-mono text-[#16D9F5]">{n.notification_type}</span>
                  <span>• {formatShortDate(n.created_at)}</span>
                </div>
                <p className="text-sm font-bold">{n.title}</p>
                <p className="text-xs text-slate-600 dark:text-slate-300">{n.message}</p>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                {n.link_url && (
                  <Link href={n.link_url} className="px-3 py-1.5 rounded-lg text-xs font-semibold scamnex-elevated">
                    View
                  </Link>
                )}
                {!n.is_read && (
                  <button
                    type="button"
                    onClick={() => markRead(n.id)}
                    className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg text-xs font-semibold bg-[#20C997]/15 text-[#20C997]"
                  >
                    <Check className="w-3.5 h-3.5" /> Mark Read
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </CommandShell>
  );
}
