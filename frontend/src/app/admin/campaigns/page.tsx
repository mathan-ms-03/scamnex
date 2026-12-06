"use client";

import React, { useCallback, useEffect, useState } from "react";
import { CommandShell } from "@/components/layout/CommandShell";
import { AdminGate } from "@/components/layout/AdminGate";
import { apiRequest } from "@/lib/api";
import { useApp } from "@/context/AppContext";

interface Campaign {
  id: string;
  title: string;
  scam_category: string;
  impersonated_brand?: string;
  description: string;
  verification_status: string;
  severity: string;
  is_demo_data: boolean;
}

export default function AdminCampaignsPage() {
  const { user } = useApp();
  const [list, setList] = useState<Campaign[]>([]);
  const [title, setTitle] = useState("");
  const [category, setCategory] = useState("UPI payment scams");
  const [brand, setBrand] = useState("");
  const [description, setDescription] = useState("");
  const [status, setStatus] = useState("independently_verified");

  const load = useCallback(() => {
    apiRequest<Campaign[]>("/admin/campaigns").then(setList).catch(() => {});
  }, []);

  useEffect(() => {
    if (user && (user.role === "admin" || user.role === "moderator")) load();
  }, [user, load]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest("/admin/campaigns", {
      method: "POST",
      body: JSON.stringify({
        title,
        scam_category: category,
        impersonated_brand: brand || null,
        description,
        verification_status: status,
        severity: "high",
      }),
    });
    setTitle("");
    setBrand("");
    setDescription("");
    load();
  };

  return (
    <CommandShell title="Scam Campaign Management" subtitle="Track verified fraud campaigns and labeled demonstration patterns.">
      <AdminGate>
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <form onSubmit={handleCreate} className="lg:col-span-5 scamnex-card rounded-2xl p-5 space-y-3 h-fit">
            <h2 className="text-base font-bold">Add Scam Campaign</h2>
            <input
              required
              minLength={4}
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Campaign Title"
              className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3 py-2 text-xs"
            />
            <input
              required
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              placeholder="Scam Category"
              className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3 py-2 text-xs"
            />
            <input
              value={brand}
              onChange={(e) => setBrand(e.target.value)}
              placeholder="Impersonated Brand (optional)"
              className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3 py-2 text-xs"
            />
            <select
              value={status}
              onChange={(e) => setStatus(e.target.value)}
              className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] px-3 py-2 text-xs"
            >
              <option value="independently_verified">Independently Verified</option>
              <option value="confirmed_authoritative">Confirmed Authoritative</option>
              <option value="demonstration">Demonstration Pattern</option>
            </select>
            <textarea
              required
              minLength={10}
              rows={3}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Campaign mechanics & description"
              className="w-full rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] p-3 text-xs"
            />
            <button type="submit" className="px-4 py-2 rounded-xl font-bold text-xs bg-[#16D9F5] text-[#07111F]">
              Create Campaign
            </button>
          </form>

          <div className="lg:col-span-7 space-y-3">
            {list.map((c) => (
              <div key={c.id} className="scamnex-card rounded-2xl p-4 space-y-1.5">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-sm font-bold">{c.title}</span>
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-[#FFB84D]/15 text-[#FFB84D]">
                    {c.verification_status}
                  </span>
                </div>
                <p className="text-xs text-slate-600 dark:text-slate-300">{c.description}</p>
                <p className="text-[11px] font-mono text-[#16D9F5]">{c.scam_category}</p>
              </div>
            ))}
          </div>
        </div>
      </AdminGate>
    </CommandShell>
  );
}
