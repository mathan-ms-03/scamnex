"use client";

import React, { Suspense } from "react";
import { useSearchParams } from "next/navigation";
import { InvestigationDetailLoader } from "@/components/scanner/InvestigationDetailLoader";

function ViewInner() {
  const searchParams = useSearchParams();
  const id = searchParams.get("id");
  return <InvestigationDetailLoader scanId={id} />;
}

export default function InvestigationViewPage() {
  return (
    <Suspense fallback={<div className="p-8 text-center text-sm">Loading investigation...</div>}>
      <ViewInner />
    </Suspense>
  );
}
