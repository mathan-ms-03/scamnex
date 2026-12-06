import React from "react";
import { CommandShell } from "@/components/layout/CommandShell";
import { UniversalScannerWidget } from "@/components/scanner/UniversalScannerWidget";

export default function EmailScannerPage() {
  return (
    <CommandShell
      title="Email Security Analyzer"
      subtitle="Checks sender display name spoofing, Reply-To mismatch, attachment risk, and SPF/DKIM/DMARC records when headers are supplied."
    >
      <UniversalScannerWidget defaultMode="email" />
    </CommandShell>
  );
}
