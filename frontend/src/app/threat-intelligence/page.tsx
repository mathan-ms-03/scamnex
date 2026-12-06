"use client";

import React, { useEffect, useState } from "react";
import { Info, ShieldAlert } from "lucide-react";
import { PublicNavbar } from "@/components/layout/PublicNavbar";
import { PublicFooter } from "@/components/layout/PublicFooter";
import { RelationshipGraphCanvas } from "@/components/intelligence/RelationshipGraphCanvas";
import { apiRequest } from "@/lib/api";
import { RelationshipGraphData } from "@/types/scamnex";

interface IntelPayload {
  transparency_notice: string;
  sources: { code: string; name: string; source_type: string; description: string }[];
  campaigns: {
    id: string;
    title: string;
    scam_category: string;
    impersonated_brand: string;
    description: string;
    verification_status: string;
    severity: string;
    is_demo_data: boolean;
  }[];
}

export default function ThreatIntelligencePublicPage() {
  const [intel, setIntel] = useState<IntelPayload | null>(null);
  const [graph, setGraph] = useState<RelationshipGraphData | null>(null);

  useEffect(() => {
    apiRequest<IntelPayload>("/intelligence").then(setIntel).catch(() => {});
    apiRequest<RelationshipGraphData>("/intelligence/graph").then(setGraph).catch(() => {});
  }, []);

  return (
    <div className="min-h-screen flex flex-col">
      <PublicNavbar />
      <main className="flex-1 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 w-full">
        <div className="space-y-2">
          <span className="text-xs font-bold uppercase tracking-widest text-[#16D9F5]">
            Public Intelligence Briefing
          </span>
          <h1 className="text-3xl font-extrabold">Threat Intelligence & Relationship Graph</h1>
          <p className="text-sm text-slate-600 dark:text-slate-300 max-w-3xl">
            Verified patterns, authoritative guidance sources, and labeled demonstration campaigns. Unverified user reports are never presented as proof of criminal activity.
          </p>
        </div>

        {intel && (
          <div className="scamnex-card rounded-2xl p-4 border-l-4 border-l-[#FFB84D] flex items-start gap-3 text-xs text-slate-700 dark:text-slate-300">
            <Info className="w-4 h-4 text-[#FFB84D] shrink-0 mt-0.5" />
            <span>{intel.transparency_notice}</span>
          </div>
        )}

        {graph && <RelationshipGraphCanvas graph={graph} />}

        {intel && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="scamnex-card rounded-2xl p-6 space-y-4">
              <h2 className="text-lg font-bold flex items-center gap-2">
                <ShieldAlert className="w-4 h-4 text-[#FF5263]" />
                Tracked & Demonstration Campaigns
              </h2>
              <div className="space-y-3">
                {intel.campaigns.map((c) => (
                  <div key={c.id} className="scamnex-elevated rounded-xl p-4 space-y-1.5">
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-sm font-bold">{c.title}</span>
                      <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-[#FFB84D]/15 text-[#FFB84D]">
                        {c.is_demo_data ? "DEMO" : c.verification_status}
                      </span>
                    </div>
                    <p className="text-xs text-slate-600 dark:text-slate-300">{c.description}</p>
                    <p className="text-[11px] font-mono text-[#16D9F5]">
                      Brand Pattern: {c.impersonated_brand || "Various"} • {c.scam_category}
                    </p>
                  </div>
                ))}
              </div>
            </div>

            <div className="scamnex-card rounded-2xl p-6 space-y-4">
              <h2 className="text-lg font-bold">Configured & Authoritative Sources</h2>
              <div className="space-y-3">
                {intel.sources.map((s) => (
                  <div key={s.code} className="scamnex-elevated rounded-xl p-4 space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="text-sm font-bold">{s.name}</span>
                      <span className="text-[10px] font-mono uppercase px-2 py-0.5 rounded bg-[#16D9F5]/15 text-[#16D9F5]">
                        {s.source_type}
                      </span>
                    </div>
                    <p className="text-xs text-slate-600 dark:text-slate-300">{s.description}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </main>
      <PublicFooter />
    </div>
  );
}
