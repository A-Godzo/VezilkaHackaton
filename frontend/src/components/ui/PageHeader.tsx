import type { ReactNode } from "react";

export function PageHeader({ title, description, action }: { title: string; description?: string; action?: ReactNode }) {
  return (
    <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
      <div>
        <h1 className="text-3xl font-medium text-ink">{title}</h1>
        {description && <p className="mt-1 max-w-xl text-ink-soft">{description}</p>}
      </div>
      {action}
    </div>
  );
}
