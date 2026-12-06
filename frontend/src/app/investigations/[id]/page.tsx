import React from "react";
import { InvestigationDetailLoader } from "@/components/scanner/InvestigationDetailLoader";

export function generateStaticParams() {
  return [{ id: "overview" }];
}

export default async function InvestigationDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  return <InvestigationDetailLoader scanId={id} />;
}
