import { VerdictType } from "@/types/scamnex";

export function cn(...classes: Array<string | false | null | undefined>): string {
  return classes.filter(Boolean).join(" ");
}

export function getVerdictStyle(verdict: VerdictType | string) {
  switch (verdict) {
    case "High Risk":
      return {
        badge: "bg-[#FF5263]/15 text-[#FF5263] border border-[#FF5263]/35",
        bar: "bg-[#FF5263]",
        accent: "#FF5263",
      };
    case "Suspicious":
      return {
        badge: "bg-[#FFB84D]/15 text-[#FFB84D] border border-[#FFB84D]/35",
        bar: "bg-[#FFB84D]",
        accent: "#FFB84D",
      };
    case "Needs Verification":
      return {
        badge: "bg-[#4F8CFF]/15 text-[#4F8CFF] border border-[#4F8CFF]/35",
        bar: "bg-[#4F8CFF]",
        accent: "#4F8CFF",
      };
    default:
      return {
        badge: "bg-[#20C997]/15 text-[#20C997] border border-[#20C997]/35",
        bar: "bg-[#20C997]",
        accent: "#20C997",
      };
  }
}

export function getSeverityStyle(severity: string) {
  switch (severity) {
    case "critical":
      return "bg-[#FF5263]/15 text-[#FF5263] border-[#FF5263]/35";
    case "high":
      return "bg-[#FFB84D]/15 text-[#FFB84D] border-[#FFB84D]/35";
    case "medium":
      return "bg-[#4F8CFF]/15 text-[#4F8CFF] border-[#4F8CFF]/35";
    case "low":
      return "bg-[#16D9F5]/15 text-[#16D9F5] border-[#16D9F5]/35";
    default:
      return "bg-slate-500/15 text-slate-400 border-slate-500/30";
  }
}

export function formatShortDate(iso: string): string {
  try {
    return new Date(iso).toLocaleString(undefined, {
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  } catch {
    return iso;
  }
}
