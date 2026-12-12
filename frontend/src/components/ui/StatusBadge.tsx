import type { ProcessingStatus } from "../../types";

const LABEL: Record<ProcessingStatus, string> = {
  uploaded: "Queued", extracting: "Reading file", embedding: "Indexing", generating: "Writing questions",
  validating: "Checking quiz", ready: "Ready", failed: "Failed" };

export function StatusBadge({ status }: { status: ProcessingStatus }) {
  const tone = status === "ready" ? "bg-brand-50 text-brand-800" : status === "failed" ? "bg-red-50 text-red-800" : "bg-amber-50 text-amber-800";
  return <span className={`inline-block rounded-full px-2.5 py-0.5 text-xs font-medium ${tone}`}>{LABEL[status]}</span>;
}
