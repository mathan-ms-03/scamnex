import React from "react";
import { CommandShell } from "@/components/layout/CommandShell";
import { UniversalScannerWidget } from "@/components/scanner/UniversalScannerWidget";

export default function UniversalScannerPage() {
  return (
    <CommandShell
      title="Universal AI Scam Scanner"
      subtitle="Auto-detects URLs, SMS/WhatsApp messages, emails, screenshots, and QR/UPI payloads across our 10-step explainable pipeline."
    >
      <UniversalScannerWidget defaultMode="universal" />
    </CommandShell>
  );
}
