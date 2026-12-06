"use client";

import React, { useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  Activity,
  Bell,
  BookOpen,
  Bookmark,
  ChevronRight,
  Clock,
  FileSearch,
  Globe,
  Image as ImageIcon,
  LayoutDashboard,
  LogOut,
  Mail,
  Menu,
  MessageSquareWarning,
  Network,
  PhoneCall,
  QrCode,
  ScanSearch,
  Settings,
  Shield,
  ShieldAlert,
  UserCheck,
  Users,
  Webhook,
  X,
} from "lucide-react";
import { ScamnexLogo } from "@/components/brand/ScamnexLogo";
import { ThemeAndLanguageControls } from "@/components/layout/ThemeAndLanguageControls";
import { useApp } from "@/context/AppContext";

const AUTH_LINKS = [
  { href: "/dashboard", label: "Overview", icon: LayoutDashboard },
  { href: "/scanner", label: "Universal Scanner", icon: ScanSearch },
  { href: "/scanner/url", label: "URL Scanner", icon: Globe },
  { href: "/scanner/message", label: "Message Scanner", icon: MessageSquareWarning },
  { href: "/scanner/email", label: "Email Analyzer", icon: Mail },
  { href: "/scanner/image", label: "Image & OCR", icon: ImageIcon },
  { href: "/scanner/qr", label: "QR & UPI Scanner", icon: QrCode },
  { href: "/intelligence", label: "Intelligence Explorer", icon: Network },
  { href: "/history", label: "Scan History", icon: Clock },
  { href: "/investigations", label: "Saved Investigations", icon: Bookmark },
  { href: "/awareness", label: "Awareness Center", icon: BookOpen },
  { href: "/profile", label: "Protection Profile", icon: UserCheck },
  { href: "/notifications", label: "Notifications", icon: Bell },
  { href: "/settings", label: "Settings", icon: Settings },
];

const ADMIN_LINKS = [
  { href: "/admin", label: "Admin Overview", icon: Shield },
  { href: "/admin/reports", label: "Report Moderation", icon: FileSearch },
  { href: "/admin/campaigns", label: "Scam Campaigns", icon: ShieldAlert },
  { href: "/admin/rules", label: "Detection Rules", icon: Activity },
  { href: "/admin/feedback", label: "False Positives", icon: MessageSquareWarning },
  { href: "/admin/integrations", label: "API Integrations", icon: Webhook },
  { href: "/admin/users", label: "User Management", icon: Users, adminOnly: true },
  { href: "/admin/audit-logs", label: "Audit Logs", icon: FileSearch, adminOnly: true },
];

export function CommandShell({
  children,
  title,
  subtitle,
}: {
  children: React.ReactNode;
  title?: string;
  subtitle?: string;
}) {
  const pathname = usePathname();
  const router = useRouter();
  const { user, logout } = useApp();
  const [mobileOpen, setMobileOpen] = useState(false);

  const isStaff = user && (user.role === "moderator" || user.role === "admin");

  const handleLogout = async () => {
    await logout();
    router.push("/");
  };

  const SidebarNav = ({ onNavigate }: { onNavigate?: () => void }) => (
    <div className="flex flex-col h-full justify-between py-4 px-3 space-y-6 overflow-y-auto">
      <div className="space-y-6">
        <div>
          <p className="px-3 text-[10px] font-bold uppercase tracking-widest text-slate-400 mb-2">
            Command Center
          </p>
          <nav className="space-y-1">
            {AUTH_LINKS.map((item) => {
              const Icon = item.icon;
              const active = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  onClick={onNavigate}
                  className={`flex items-center justify-between px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                    active
                      ? "bg-[#16D9F5]/15 text-[#16D9F5] border border-[#16D9F5]/30"
                      : "text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-[#102038]"
                  }`}
                >
                  <span className="flex items-center gap-2.5">
                    <Icon className="w-4 h-4 shrink-0" />
                    {item.label}
                  </span>
                  {active && <ChevronRight className="w-3.5 h-3.5" />}
                </Link>
              );
            })}
          </nav>
        </div>

        {isStaff && (
          <div>
            <p className="px-3 text-[10px] font-bold uppercase tracking-widest text-[#FFB84D] mb-2">
              Admin & Moderation
            </p>
            <nav className="space-y-1">
              {ADMIN_LINKS.filter((l) => !l.adminOnly || user?.role === "admin").map((item) => {
                const Icon = item.icon;
                const active = pathname === item.href;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={onNavigate}
                    className={`flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                      active
                        ? "bg-[#FFB84D]/15 text-[#FFB84D] border border-[#FFB84D]/35"
                        : "text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-[#102038]"
                    }`}
                  >
                    <Icon className="w-4 h-4 shrink-0" />
                    {item.label}
                  </Link>
                );
              })}
            </nav>
          </div>
        )}
      </div>

      <div className="space-y-3 pt-4 border-t border-slate-200 dark:border-[#1A2E4B]">
        <Link
          href="/emergency"
          onClick={onNavigate}
          className="flex items-center gap-2 px-3 py-2.5 rounded-xl bg-[#FF5263]/15 border border-[#FF5263]/35 text-[#FF5263] text-xs font-semibold hover:bg-[#FF5263]/25 transition-colors"
        >
          <PhoneCall className="w-4 h-4 shrink-0" />
          <span>Emergency Response (1930)</span>
        </Link>

        {user ? (
          <div className="px-3 py-2.5 rounded-xl scamnex-elevated flex items-center justify-between gap-2">
            <div className="min-w-0">
              <p className="text-xs font-semibold truncate">{user.full_name}</p>
              <p className="text-[11px] text-slate-500 dark:text-slate-400 uppercase font-mono">
                {user.role}
              </p>
            </div>
            <button
              type="button"
              onClick={handleLogout}
              title="Sign Out"
              className="p-1.5 rounded-lg text-slate-500 hover:text-[#FF5263] hover:bg-slate-200/50 dark:hover:bg-[#07111F]"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        ) : (
          <Link
            href="/auth/login"
            className="block text-center px-3 py-2 rounded-lg text-xs font-semibold bg-[#16D9F5] text-[#07111F]"
          >
            Sign In to Save History
          </Link>
        )}
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex flex-col">
      {/* Top Bar */}
      <header className="sticky top-0 z-40 h-16 border-b border-slate-200 dark:border-[#1A2E4B] bg-white/95 dark:bg-[#07111F]/95 backdrop-blur-md px-4 lg:px-6 flex items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={() => setMobileOpen(true)}
            aria-label="Open navigation drawer"
            className="lg:hidden p-2 rounded-lg border border-slate-200 dark:border-[#1A2E4B]"
          >
            <Menu className="w-5 h-5" />
          </button>
          <ScamnexLogo size="sm" href="/" />
        </div>

        <nav className="hidden md:flex items-center gap-5 text-sm font-medium">
          <Link href="/dashboard" className={pathname === "/dashboard" ? "text-[#16D9F5]" : "text-slate-600 dark:text-slate-300 hover:text-[#16D9F5]"}>
            Overview
          </Link>
          <Link href="/scanner" className={pathname.startsWith("/scanner") ? "text-[#16D9F5]" : "text-slate-600 dark:text-slate-300 hover:text-[#16D9F5]"}>
            Scanner
          </Link>
          <Link href="/intelligence" className={pathname === "/intelligence" ? "text-[#16D9F5]" : "text-slate-600 dark:text-slate-300 hover:text-[#16D9F5]"}>
            Intelligence
          </Link>
          <Link href="/awareness" className={pathname === "/awareness" ? "text-[#16D9F5]" : "text-slate-600 dark:text-slate-300 hover:text-[#16D9F5]"}>
            Education
          </Link>
          <Link href="/notifications" className={pathname === "/notifications" ? "text-[#16D9F5]" : "text-slate-600 dark:text-slate-300 hover:text-[#16D9F5]"}>
            Notifications
          </Link>
          <Link href="/profile" className={pathname === "/profile" ? "text-[#16D9F5]" : "text-slate-600 dark:text-slate-300 hover:text-[#16D9F5]"}>
            Profile
          </Link>
        </nav>

        <div className="flex items-center gap-2.5">
          <ThemeAndLanguageControls compact />
        </div>
      </header>

      <div className="flex flex-1">
        {/* Desktop Sidebar */}
        <aside className="hidden lg:block w-64 shrink-0 border-r border-slate-200 dark:border-[#1A2E4B] bg-white dark:bg-[#0B1728]">
          <div className="sticky top-16 h-[calc(100vh-4rem)]">
            <SidebarNav />
          </div>
        </aside>

        {/* Mobile Drawer */}
        {mobileOpen && (
          <div className="fixed inset-0 z-50 lg:hidden flex">
            <div className="w-72 bg-white dark:bg-[#0B1728] border-r border-slate-200 dark:border-[#1A2E4B] h-full flex flex-col">
              <div className="h-16 px-4 flex items-center justify-between border-b border-slate-200 dark:border-[#1A2E4B]">
                <ScamnexLogo size="sm" />
                <button
                  type="button"
                  onClick={() => setMobileOpen(false)}
                  aria-label="Close drawer"
                  className="p-2 rounded-lg"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>
              <div className="flex-1 overflow-y-auto">
                <SidebarNav onNavigate={() => setMobileOpen(false)} />
              </div>
            </div>
            <div className="flex-1 bg-black/50" onClick={() => setMobileOpen(false)} />
          </div>
        )}

        {/* Main Workspace */}
        <main className="flex-1 min-w-0 scamnex-grid-bg">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-6">
            {(title || subtitle) && (
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 pb-2 border-b border-slate-200 dark:border-[#1A2E4B]">
                <div>
                  {title && <h1 className="text-2xl font-bold tracking-tight">{title}</h1>}
                  {subtitle && <p className="text-sm text-slate-600 dark:text-slate-400 mt-0.5">{subtitle}</p>}
                </div>
              </div>
            )}
            {children}
          </div>
        </main>
      </div>
    </div>
  );
}
