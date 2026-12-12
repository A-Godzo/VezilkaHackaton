import { config } from "../../utils/config";

export function Logo({ light = false }: { light?: boolean }) {
  return (
    <span className="inline-flex items-center gap-2">
      <span className="grid h-8 w-8 place-items-center rounded-lg bg-brand-700 font-display text-lg font-semibold text-white">S</span>
      <span className={`font-display text-xl font-semibold ${light ? "text-white" : "text-brand-800"}`}>{config.appName}</span>
    </span>
  );
}
