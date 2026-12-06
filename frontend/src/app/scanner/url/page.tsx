import React from "react";
import { CommandShell } from "@/components/layout/CommandShell";
import { UniversalScannerWidget } from "@/components/scanner/UniversalScannerWidget";

export default function UrlScannerPage() {
  return (
    <CommandShell
      title="URL & Website Security Scanner"
      subtitle="Isolated SSRF-safe domain, typosquatting, punycode, shortener, and redirect analysis."
    >
      <UniversalScannerWidget defaultMode="url" />
    </CommandShell>
  );
}
