"use client";

import React from "react";
import { Languages, Moon, Sun } from "lucide-react";
import { useApp } from "@/context/AppContext";
import { LanguageCode } from "@/types/scamnex";

export function ThemeAndLanguageControls({ compact = false }: { compact?: boolean }) {
  const { theme, toggleTheme, language, setLanguage } = useApp();

  return (
    <div className="flex items-center gap-2">
      <div className="relative flex items-center">
        <Languages className="w-3.5 h-3.5 text-[#16D9F5] absolute left-2.5 pointer-events-none" />
        <select
          aria-label="Select explanation language"
          value={language}
          onChange={(e) => setLanguage(e.target.value as LanguageCode)}
          className="pl-8 pr-2.5 py-1.5 text-xs font-medium rounded-lg border border-slate-200 dark:border-[#1A2E4B] bg-white dark:bg-[#0B1728] text-slate-800 dark:text-slate-200 cursor-pointer"
        >
          <option value="en">{compact ? "EN" : "English"}</option>
          <option value="ta">{compact ? "TA" : "தமிழ் (Tamil)"}</option>
          <option value="tanglish">{compact ? "TGL" : "Tanglish"}</option>
          <option value="hi">{compact ? "HI" : "हिन्दी (Hindi)"}</option>
        </select>
      </div>

      <button
        type="button"
        onClick={toggleTheme}
        aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
        className="p-2 rounded-lg border border-slate-200 dark:border-[#1A2E4B] bg-white dark:bg-[#0B1728] text-slate-700 dark:text-slate-200 hover:border-[#16D9F5] transition-colors"
      >
        {theme === "dark" ? <Sun className="w-4 h-4 text-[#FFB84D]" /> : <Moon className="w-4 h-4 text-[#4F8CFF]" />}
      </button>
    </div>
  );
}
