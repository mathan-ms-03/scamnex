import React from "react";
import { CommandShell } from "@/components/layout/CommandShell";
import { UniversalScannerWidget } from "@/components/scanner/UniversalScannerWidget";

export default function QrScannerPage() {
  return (
    <CommandShell
      title="QR Code & UPI Safety Scanner"
      subtitle="Safely decodes QR codes without auto-executing destinations, inspecting URLs and upi://pay payment requests with RBI safety rules."
    >
      <UniversalScannerWidget defaultMode="qr" />
    </CommandShell>
  );
}
