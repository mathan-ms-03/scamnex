"use client";

import React, { useCallback, useEffect, useState } from "react";
import { CommandShell } from "@/components/layout/CommandShell";
import { AdminGate } from "@/components/layout/AdminGate";
import { apiRequest } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { formatShortDate } from "@/lib/utils";

interface AdminUser {
  id: string;
  email: string;
  full_name: string;
  role: "user" | "moderator" | "admin";
  is_active: boolean;
  created_at: string;
}

export default function AdminUsersPage() {
  const { user } = useApp();
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [msg, setMsg] = useState<string | null>(null);

  const load = useCallback(() => {
    apiRequest<AdminUser[]>("/admin/users").then(setUsers).catch(() => {});
  }, []);

  useEffect(() => {
    if (user?.role === "admin") load();
  }, [user, load]);

  const updateUser = async (id: string, patch: { role?: string; is_active?: boolean }) => {
    setMsg(null);
    try {
      await apiRequest(`/admin/users/${id}`, {
        method: "PATCH",
        body: JSON.stringify(patch),
      });
      setMsg("User updated and recorded in audit log.");
      load();
    } catch (e) {
      setMsg(e instanceof Error ? e.message : "Update failed.");
    }
  };

  return (
    <CommandShell title="User & Role Management" subtitle="Assign Citizen, Moderator, or Administrator roles (Administrator only).">
      <AdminGate adminOnly>
        {msg && <div className="scamnex-card rounded-xl p-3 text-xs text-[#16D9F5]">{msg}</div>}
        <div className="scamnex-card rounded-2xl p-5 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 dark:border-[#1A2E4B] text-slate-500">
                <th className="py-2 pr-3">Name</th>
                <th className="py-2 pr-3">Email</th>
                <th className="py-2 pr-3">Role</th>
                <th className="py-2 pr-3">Status</th>
                <th className="py-2">Joined</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-[#1A2E4B]">
              {users.map((u) => (
                <tr key={u.id}>
                  <td className="py-3 pr-3 font-semibold">{u.full_name}</td>
                  <td className="py-3 pr-3 font-mono">{u.email}</td>
                  <td className="py-3 pr-3">
                    <select
                      value={u.role}
                      onChange={(e) => updateUser(u.id, { role: e.target.value })}
                      className="rounded-lg border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-2 py-1"
                    >
                      <option value="user">user</option>
                      <option value="moderator">moderator</option>
                      <option value="admin">admin</option>
                    </select>
                  </td>
                  <td className="py-3 pr-3">
                    <button
                      type="button"
                      onClick={() => updateUser(u.id, { is_active: !u.is_active })}
                      className={`px-2.5 py-1 rounded font-mono text-[10px] ${
                        u.is_active ? "bg-[#20C997]/15 text-[#20C997]" : "bg-[#FF5263]/15 text-[#FF5263]"
                      }`}
                    >
                      {u.is_active ? "ACTIVE" : "DISABLED"}
                    </button>
                  </td>
                  <td className="py-3 text-slate-400">{formatShortDate(u.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </AdminGate>
    </CommandShell>
  );
}
