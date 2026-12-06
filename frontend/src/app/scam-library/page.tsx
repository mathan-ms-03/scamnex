import React from "react";
import { PublicNavbar } from "@/components/layout/PublicNavbar";
import { PublicFooter } from "@/components/layout/PublicFooter";
import { IndiaScamExplorer } from "@/components/intelligence/IndiaScamExplorer";

export default function ScamLibraryPublicPage() {
  return (
    <div className="min-h-screen flex flex-col">
      <PublicNavbar />
      <main className="flex-1 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-6 w-full">
        <div className="space-y-2">
          <span className="text-xs font-bold uppercase tracking-widest text-[#16D9F5]">
            Scam Awareness Library
          </span>
          <h1 className="text-3xl font-extrabold">
            India Digital Scam Playbooks & RBI-Grounded UPI Assistant
          </h1>
          <p className="text-sm text-slate-600 dark:text-slate-300 max-w-3xl">
            Study real-world attack structures, warning signs, and official countermeasures across 15 major digital scam categories. Switch language at the top bar for Tamil explanations.
          </p>
        </div>
        <IndiaScamExplorer />
      </main>
      <PublicFooter />
    </div>
  );
}
