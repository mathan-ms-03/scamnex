"use client";

import React, { useEffect, useState } from "react";
import { AlertTriangle, CheckCircle2, ExternalLink, Search, ShieldCheck, Smartphone } from "lucide-react";
import { apiRequest } from "@/lib/api";
import { useApp } from "@/context/AppContext";
import { IndiaScamCategory } from "@/types/scamnex";

interface UpiAssistantData {
  title: string;
  source_attribution: string;
  golden_rules: { rule: string; detail: string }[];
  interactive_checks: { scenario: string; assessment: string; guidance: string }[];
}

export function IndiaScamExplorer() {
  const { language } = useApp();
  const [categories, setCategories] = useState<IndiaScamCategory[]>([]);
  const [upiData, setUpiData] = useState<UpiAssistantData | null>(null);
  const [selected, setSelected] = useState<IndiaScamCategory | null>(null);
  const [search, setSearch] = useState("");
  const [activeScenario, setActiveScenario] = useState<number>(0);

  useEffect(() => {
    apiRequest<{ categories: IndiaScamCategory[] }>("/intelligence/india")
      .then((d) => {
        setCategories(d.categories);
        setSelected(d.categories[0] || null);
      })
      .catch(() => {});
    apiRequest<UpiAssistantData>("/intelligence/upi-assistant")
      .then((u) => setUpiData(u))
      .catch(() => {});
  }, []);

  const filtered = categories.filter(
    (c) =>
      c.title.toLowerCase().includes(search.toLowerCase()) ||
      c.description.toLowerCase().includes(search.toLowerCase()) ||
      c.title_ta.includes(search)
  );

  const isTamil = language === "ta";

  return (
    <div className="space-y-8">
      {/* Dedicated RBI-Grounded UPI Safety Assistant */}
      {upiData && (
        <div className="scamnex-card rounded-2xl p-6 space-y-5 border border-[#16D9F5]/30">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
            <div>
              <span className="text-[11px] font-bold uppercase tracking-widest text-[#16D9F5]">
                Dedicated Payment Safety Module
              </span>
              <h2 className="text-xl font-bold flex items-center gap-2 mt-0.5">
                <Smartphone className="w-5 h-5 text-[#16D9F5]" />
                {upiData.title}
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
                {upiData.source_attribution}
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-5 gap-3">
            {upiData.golden_rules.map((gr, i) => (
              <div key={i} className="scamnex-elevated rounded-xl p-3.5 space-y-1.5">
                <p className="text-xs font-bold text-[#20C997] flex items-center gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 shrink-0" />
                  <span>{gr.rule}</span>
                </p>
                <p className="text-[11px] text-slate-600 dark:text-slate-300 leading-relaxed">
                  {gr.detail}
                </p>
              </div>
            ))}
          </div>

          <div className="scamnex-elevated rounded-xl p-4 space-y-3">
            <p className="text-xs font-bold uppercase tracking-wider text-[#FFB84D]">
              Interactive UPI Scenario Check — Tap a Situation:
            </p>
            <div className="flex flex-wrap gap-2">
              {upiData.interactive_checks.map((ic, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => setActiveScenario(idx)}
                  className={`text-xs px-3 py-2 rounded-lg border text-left transition-colors ${
                    activeScenario === idx
                      ? "bg-[#16D9F5]/15 border-[#16D9F5] text-slate-900 dark:text-white font-semibold"
                      : "border-slate-300 dark:border-[#1A2E4B] text-slate-600 dark:text-slate-300"
                  }`}
                >
                  {ic.scenario}
                </button>
              ))}
            </div>
            {upiData.interactive_checks[activeScenario] && (
              <div className="p-3.5 rounded-xl bg-white dark:bg-[#07111F] border border-[#FF5263]/35 space-y-1">
                <p className="text-xs font-bold text-[#FF5263] flex items-center gap-1.5">
                  <AlertTriangle className="w-4 h-4" />
                  {upiData.interactive_checks[activeScenario].assessment}
                </p>
                <p className="text-xs text-slate-700 dark:text-slate-300">
                  {upiData.interactive_checks[activeScenario].guidance}
                </p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* 15 India Scam Categories */}
      <div className="space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-bold">
              India Digital Scam Intelligence ({categories.length} Categories)
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Select any category for warning signs, labeled example scenarios, detection indicators, and official resources.
            </p>
          </div>
          <div className="relative w-full sm:w-72">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search UPI, KYC, courier, QR..."
              className="w-full pl-9 pr-3 py-2 text-xs rounded-xl border border-slate-300 dark:border-[#1A2E4B] bg-white dark:bg-[#0B1728]"
            />
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div className="lg:col-span-5 space-y-2 max-h-[600px] overflow-y-auto pr-1">
            {filtered.map((cat) => {
              const active = selected?.id === cat.id;
              return (
                <button
                  key={cat.id}
                  type="button"
                  onClick={() => setSelected(cat)}
                  className={`w-full text-left p-3.5 rounded-xl border transition-colors ${
                    active
                      ? "bg-[#16D9F5]/10 border-[#16D9F5]"
                      : "scamnex-card hover:border-[#4F8CFF]"
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-sm font-bold">
                      {isTamil ? cat.title_ta : cat.title}
                    </span>
                    <span
                      className={`text-[10px] font-mono uppercase px-2 py-0.5 rounded ${
                        cat.severity === "critical"
                          ? "bg-[#FF5263]/15 text-[#FF5263]"
                          : cat.severity === "high"
                          ? "bg-[#FFB84D]/15 text-[#FFB84D]"
                          : "bg-[#4F8CFF]/15 text-[#4F8CFF]"
                      }`}
                    >
                      {cat.severity}
                    </span>
                  </div>
                  <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 line-clamp-2">
                    {isTamil ? cat.description_ta : cat.description}
                  </p>
                </button>
              );
            })}
          </div>

          <div className="lg:col-span-7">
            {selected && (
              <div className="scamnex-card rounded-2xl p-6 space-y-5">
                <div className="space-y-1">
                  <span className="text-[11px] font-mono uppercase text-[#16D9F5]">
                    Category Playbook • {selected.severity.toUpperCase()}
                  </span>
                  <h3 className="text-2xl font-bold">
                    {isTamil ? selected.title_ta : selected.title}
                  </h3>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    {isTamil ? selected.title : selected.title_ta}
                  </p>
                </div>

                <p className="text-sm text-slate-700 dark:text-slate-200 leading-relaxed">
                  {isTamil ? selected.description_ta : selected.description}
                </p>

                <div className="scamnex-elevated rounded-xl p-4 space-y-1">
                  <p className="text-xs font-bold uppercase text-[#FFB84D]">
                    Example Scenario (Labeled)
                  </p>
                  <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
                    {selected.example_scenario}
                  </p>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <h4 className="text-xs font-bold uppercase tracking-wider text-[#FF5263]">
                      Common Warning Signs
                    </h4>
                    <ul className="space-y-1.5 text-xs text-slate-700 dark:text-slate-300">
                      {selected.warning_signs.map((w, i) => (
                        <li key={i} className="flex gap-1.5">
                          <span className="text-[#FF5263]">•</span>
                          <span>{w}</span>
                        </li>
                      ))}
                    </ul>
                  </div>

                  <div className="space-y-2">
                    <h4 className="text-xs font-bold uppercase tracking-wider text-[#20C997]">
                      Prevention Tips
                    </h4>
                    <ul className="space-y-1.5 text-xs text-slate-700 dark:text-slate-300">
                      {selected.prevention_tips.map((p, i) => (
                        <li key={i} className="flex gap-1.5">
                          <ShieldCheck className="w-3.5 h-3.5 text-[#20C997] shrink-0 mt-0.5" />
                          <span>{p}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>

                <div className="space-y-2">
                  <h4 className="text-xs font-bold uppercase tracking-wider text-[#4F8CFF]">
                    SCAMNEX Detection Indicators
                  </h4>
                  <div className="flex flex-wrap gap-2">
                    {selected.detection_indicators.map((ind) => (
                      <span
                        key={ind}
                        className="text-[11px] font-mono px-2.5 py-1 rounded-lg scamnex-elevated"
                      >
                        {ind}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="pt-3 border-t border-slate-200 dark:border-[#1A2E4B] space-y-2">
                  <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                    Official Resources
                  </h4>
                  <div className="flex flex-wrap gap-2">
                    {selected.official_resources.map((res) => (
                      <a
                        key={res.name}
                        href={res.url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1.5 text-xs px-3 py-1.5 rounded-lg scamnex-elevated hover:border-[#16D9F5]"
                      >
                        <span>{res.name}</span>
                        <ExternalLink className="w-3 h-3 text-[#16D9F5]" />
                      </a>
                    ))}
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
