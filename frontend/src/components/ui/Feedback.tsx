export const Spinner = ({ label = "Loading…" }: { label?: string }) => (
  <div role="status" className="py-12 text-center text-ink-soft">{label}</div>
);
export const ErrorNote = ({ message, onRetry }: { message: string; onRetry?: () => void }) => (
  <div role="alert" className="card border-red-200 p-4 text-sm text-red-800">
    {message}
    {onRetry && <button className="btn-secondary ml-3 !py-1" onClick={onRetry}>Try again</button>}
  </div>
);
