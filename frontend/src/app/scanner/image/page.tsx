import React from "react";
import { CommandShell } from "@/components/layout/CommandShell";
import { UniversalScannerWidget } from "@/components/scanner/UniversalScannerWidget";

export default function ImageScannerPage() {
  return (
    <CommandShell
      title="Image & Screenshot OCR Scanner"
      subtitle="Extracts embedded text and QR codes from JPG, PNG, and WEBP screenshots—and explicitly distinguishes visual clues from verified transaction proof."
    >
      <UniversalScannerWidget defaultMode="image" />
    </CommandShell>
  );
}
