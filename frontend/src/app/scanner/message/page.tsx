import React from "react";
import { CommandShell } from "@/components/layout/CommandShell";
import { UniversalScannerWidget } from "@/components/scanner/UniversalScannerWidget";

export default function MessageScannerPage() {
  return (
    <CommandShell
      title="Message & Social Engineering Analyzer"
      subtitle="Inspect WhatsApp, SMS, Telegram, and social messages in English, Tamil, Tanglish, or Hindi while preserving your original message."
    >
      <UniversalScannerWidget defaultMode="message" />
    </CommandShell>
  );
}
