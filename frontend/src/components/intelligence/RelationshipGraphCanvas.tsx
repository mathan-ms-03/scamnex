"use client";

import React, { useMemo, useState } from "react";
import { Info } from "lucide-react";
import { RelationshipGraphData } from "@/types/scamnex";

const TYPE_STYLE: Record<string, { color: string; column: number; label: string }> = {
  message_template: { color: "#FFB84D", column: 0, label: "Message Template" },
  domain: { color: "#FF5263", column: 0, label: "Suspicious Domain" },
  upi_handle: { color: "#FF5263", column: 0, label: "UPI Handle" },
  keyword_pattern: { color: "#4F8CFF", column: 0, label: "Pattern Signal" },
  community_indicator: { color: "#16D9F5", column: 0, label: "Community Report" },
  campaign: { color: "#16D9F5", column: 1, label: "Scam Campaign" },
  impersonated_brand: { color: "#FF5263", column: 2, label: "Impersonated Brand" },
  scam_category: { color: "#20C997", column: 2, label: "Scam Category" },
};

export function RelationshipGraphCanvas({ graph }: { graph: RelationshipGraphData }) {
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [filterDemo, setFilterDemo] = useState<"all" | "verified_only">("all");

  const filteredNodes = useMemo(() => {
    if (filterDemo === "all") return graph.nodes;
    return graph.nodes.filter((n) => n.verification_status !== "user_reported");
  }, [graph.nodes, filterDemo]);

  const layout = useMemo(() => {
    const cols: Record<number, typeof filteredNodes> = { 0: [], 1: [], 2: [] };
    filteredNodes.forEach((n) => {
      const col = TYPE_STYLE[n.node_type]?.column ?? 1;
      cols[col].push(n);
    });

    const coords: Record<string, { x: number; y: number }> = {};
    const colX = [145, 450, 755];
    const height = 460;
    [0, 1, 2].forEach((c) => {
      const list = cols[c];
      const step = height / Math.max(1, list.length + 1);
      list.forEach((node, idx) => {
        coords[node.id] = { x: colX[c], y: Math.round((idx + 1) * step) };
      });
    });
    return coords;
  }, [filteredNodes]);

  const selectedNode = filteredNodes.find((n) => n.id === selectedId) || null;
  const connectedEdges = selectedNode
    ? graph.edges.filter((e) => e.source === selectedNode.id || e.target === selectedNode.id)
    : [];

  return (
    <div className="scamnex-card rounded-2xl p-6 space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h3 className="text-lg font-bold">Scam Relationship Intelligence Graph</h3>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Click any node to inspect evidence-backed links across templates, indicators, campaigns, and impersonated brands.
          </p>
        </div>
        <div className="flex items-center gap-2 text-xs">
          <button
            type="button"
            onClick={() => setFilterDemo("all")}
            className={`px-3 py-1.5 rounded-lg border font-semibold ${
              filterDemo === "all" ? "bg-[#16D9F5] text-[#07111F] border-[#16D9F5]" : "scamnex-elevated"
            }`}
          >
            All Nodes ({graph.nodes.length})
          </button>
          <button
            type="button"
            onClick={() => setFilterDemo("verified_only")}
            className={`px-3 py-1.5 rounded-lg border font-semibold ${
              filterDemo === "verified_only" ? "bg-[#16D9F5] text-[#07111F] border-[#16D9F5]" : "scamnex-elevated"
            }`}
          >
            Verified & Demo Only
          </button>
        </div>
      </div>

      {/* Legend */}
      <div className="flex flex-wrap gap-3 text-[11px]">
        {[
          { label: "Indicators / Templates", color: "#FFB84D" },
          { label: "Campaigns", color: "#16D9F5" },
          { label: "Impersonated Brands", color: "#FF5263" },
          { label: "Scam Categories", color: "#20C997" },
        ].map((item) => (
          <span key={item.label} className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full scamnex-elevated">
            <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: item.color }} />
            {item.label}
          </span>
        ))}
      </div>

      {/* Interactive SVG Network Visualization */}
      <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-[#1A2E4B] bg-[#07111F]">
        <svg viewBox="0 0 900 460" className="w-full min-w-[680px] h-[440px]">
          <text x="145" y="24" textAnchor="middle" fill="#64748B" fontSize="11" fontWeight="700">
            INDICATORS & TEMPLATES
          </text>
          <text x="450" y="24" textAnchor="middle" fill="#64748B" fontSize="11" fontWeight="700">
            CAMPAIGNS
          </text>
          <text x="755" y="24" textAnchor="middle" fill="#64748B" fontSize="11" fontWeight="700">
            BRANDS & CATEGORIES
          </text>

          {/* Edges */}
          {graph.edges.map((edge, idx) => {
            const p1 = layout[edge.source];
            const p2 = layout[edge.target];
            if (!p1 || !p2) return null;
            const active = selectedId === edge.source || selectedId === edge.target;
            return (
              <line
                key={idx}
                x1={p1.x}
                y1={p1.y}
                x2={p2.x}
                y2={p2.y}
                stroke={active ? "#16D9F5" : "#274066"}
                strokeWidth={active ? 2.2 : 1.2}
                strokeOpacity={selectedId && !active ? 0.25 : 0.85}
              />
            );
          })}

          {/* Nodes */}
          {filteredNodes.map((node) => {
            const pos = layout[node.id];
            if (!pos) return null;
            const style = TYPE_STYLE[node.node_type] || { color: "#4F8CFF", label: node.node_type };
            const isSelected = selectedId === node.id;
            const shortLabel = node.label.length > 28 ? node.label.slice(0, 26) + "…" : node.label;
            return (
              <g
                key={node.id}
                onClick={() => setSelectedId(isSelected ? null : node.id)}
                className="cursor-pointer"
              >
                <rect
                  x={pos.x - 108}
                  y={pos.y - 16}
                  width="216"
                  height="32"
                  rx="8"
                  fill={isSelected ? "#102038" : "#0B1728"}
                  stroke={isSelected ? "#16D9F5" : style.color}
                  strokeWidth={isSelected ? 2.2 : 1.3}
                />
                <circle cx={pos.x - 92} cy={pos.y} r="4.5" fill={style.color} />
                <text
                  x={pos.x - 80}
                  y={pos.y + 4}
                  fill="#E2E8F0"
                  fontSize="10.5"
                  fontWeight={isSelected ? "700" : "500"}
                >
                  {shortLabel}
                </text>
              </g>
            );
          })}
        </svg>
      </div>

      {selectedNode && (
        <div className="scamnex-elevated rounded-xl p-4 space-y-2 text-xs">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="font-bold text-sm">{selectedNode.label}</span>
            <div className="flex items-center gap-2">
              <span className="px-2 py-0.5 rounded font-mono bg-[#16D9F5]/15 text-[#16D9F5]">
                {selectedNode.node_type}
              </span>
              <span className="px-2 py-0.5 rounded font-mono bg-[#FFB84D]/15 text-[#FFB84D]">
                {selectedNode.verification_status}
              </span>
              {selectedNode.is_demo_data && (
                <span className="px-2 py-0.5 rounded font-mono bg-slate-500/20 text-slate-300">
                  DEMO DATA
                </span>
              )}
            </div>
          </div>
          <p className="text-slate-500 dark:text-slate-400">
            Connected relationships: {connectedEdges.length}
          </p>
        </div>
      )}

      <div className="flex items-start gap-2 text-xs text-slate-500 dark:text-slate-400 bg-slate-100 dark:bg-[#07111F] rounded-xl p-3">
        <Info className="w-4 h-4 text-[#FFB84D] shrink-0 mt-0.5" />
        <span>{graph.disclaimer}</span>
      </div>
    </div>
  );
}
