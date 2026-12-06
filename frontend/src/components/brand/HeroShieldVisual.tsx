"use client";

import React, { useState } from "react";
import { motion } from "framer-motion";
import { Globe, Image as ImageIcon, Mail, MessageSquareWarning, QrCode, ShieldCheck } from "lucide-react";

const NODES = [
  { id: "email", label: "Email Spoofing", icon: Mail, x: "50%", y: "9%", lineX: 200, lineY: 34, risk: "Reply-To & Auth Headers" },
  { id: "url", label: "URL Inspector", icon: Globe, x: "22%", y: "26%", lineX: 88, lineY: 96, risk: "DNS, Typosquatting & Punycode" },
  { id: "msg", label: "Multilingual NLP", icon: MessageSquareWarning, x: "78%", y: "26%", lineX: 312, lineY: 96, risk: "EN / Tamil / Tanglish / Hindi" },
  { id: "qr", label: "QR & UPI Guard", icon: QrCode, x: "24%", y: "85%", lineX: 96, lineY: 314, risk: "UPI Collect & PIN Safety" },
  { id: "img", label: "OCR & Screenshots", icon: ImageIcon, x: "76%", y: "85%", lineX: 304, lineY: 314, risk: "Fake Payment Detection" },
];

export function HeroShieldVisual() {
  const [activeNode, setActiveNode] = useState(NODES[1]);

  return (
    <div className="relative w-full max-w-[520px] mx-auto rounded-3xl scamnex-card p-5 overflow-hidden shadow-scamnex-card flex flex-col gap-4">
      <div className="absolute inset-0 scamnex-grid-bg opacity-70 pointer-events-none" />
      <div
        className="absolute inset-0 pointer-events-none"
        style={{
          background:
            "radial-gradient(circle at 50% 52%, rgba(22, 217, 245, 0.14), rgba(79, 140, 255, 0.04) 48%, transparent 72%)",
        }}
      />

      {/* Dedicated Pentagon Network Canvas */}
      <div className="relative w-full h-[360px] sm:h-[380px]">
        <svg
          className="absolute inset-0 w-full h-full pointer-events-none"
          viewBox="0 0 400 370"
          preserveAspectRatio="none"
        >
          <circle cx="200" cy="192" r="122" stroke="#16D9F5" strokeOpacity="0.18" strokeWidth="1" strokeDasharray="5 5" fill="none" />
          <circle cx="200" cy="192" r="82" stroke="#4F8CFF" strokeOpacity="0.24" strokeWidth="1" fill="none" />
          {NODES.map((n) => (
            <line
              key={n.id}
              x1="200"
              y1="192"
              x2={n.lineX}
              y2={n.lineY}
              stroke={activeNode.id === n.id ? "#16D9F5" : "#4F8CFF"}
              strokeOpacity={activeNode.id === n.id ? 0.65 : 0.25}
              strokeWidth={activeNode.id === n.id ? 1.8 : 1.2}
            />
          ))}
        </svg>

        {/* Central Shield Core */}
        <div className="absolute inset-0 flex items-center justify-center pointer-events-none z-10 pt-4">
          <motion.div
            animate={{ scale: [1, 1.03, 1] }}
            transition={{ duration: 4.5, repeat: Infinity, ease: "easeInOut" }}
            className="flex flex-col items-center justify-center w-28 h-28 sm:w-32 sm:h-32 rounded-full bg-[#07111F] border-2 border-[#16D9F5]/65 shadow-scamnex-cyan"
          >
            <ShieldCheck className="w-10 h-10 text-[#16D9F5]" />
            <span className="mt-1 text-[10px] sm:text-[11px] font-bold tracking-wider uppercase text-white">
              SCAMNEX AI
            </span>
            <span className="text-[9px] sm:text-[10px] text-[#20C997] font-mono">10-STEP ENGINE</span>
          </motion.div>
        </div>

        {/* Interactive Threat Detection Nodes */}
        {NODES.map((node) => {
          const Icon = node.icon;
          const isActive = activeNode.id === node.id;
          return (
            <button
              key={node.id}
              type="button"
              onClick={() => setActiveNode(node)}
              onMouseEnter={() => setActiveNode(node)}
              style={{ left: node.x, top: node.y }}
              className={`absolute -translate-x-1/2 -translate-y-1/2 z-20 flex items-center gap-1.5 px-2.5 sm:px-3 py-1.5 sm:py-2 rounded-xl border text-left transition-all ${
                isActive
                  ? "bg-[#0B1728] border-[#16D9F5] text-white shadow-scamnex-cyan scale-105"
                  : "bg-white/95 dark:bg-[#0B1728]/95 border-slate-200 dark:border-[#1A2E4B] text-slate-800 dark:text-slate-200 hover:border-[#4F8CFF]"
              }`}
            >
              <Icon className={`w-3.5 h-3.5 sm:w-4 sm:h-4 shrink-0 ${isActive ? "text-[#16D9F5]" : "text-[#4F8CFF]"}`} />
              <span className="text-[11px] sm:text-xs font-semibold whitespace-nowrap">{node.label}</span>
            </button>
          );
        })}
      </div>

      {/* Bottom Interactive Inspection Caption */}
      <div className="relative z-20 rounded-xl bg-slate-900/95 dark:bg-[#07111F]/95 border border-[#1A2E4B] px-4 py-2.5 flex items-center justify-between gap-3">
        <div>
          <p className="text-[11px] uppercase tracking-wider text-[#16D9F5] font-semibold">
            Active Sensor: {activeNode.label}
          </p>
          <p className="text-xs text-slate-300">{activeNode.risk}</p>
        </div>
        <span className="text-[10px] font-mono px-2 py-1 rounded bg-[#20C997]/15 text-[#20C997] border border-[#20C997]/30 shrink-0">
          EXPLAINABLE
        </span>
      </div>
    </div>
  );
}
