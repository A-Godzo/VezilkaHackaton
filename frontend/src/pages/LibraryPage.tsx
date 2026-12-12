import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { FileText, Trash2 } from "lucide-react";
import { PageHeader } from "../components/ui/PageHeader";
import { EmptyState } from "../components/ui/EmptyState";
import { ErrorNote, Spinner } from "../components/ui/Feedback";
import { StatusBadge } from "../components/ui/StatusBadge";
import { ConfirmDialog } from "../components/ui/ConfirmDialog";
import { useAsync } from "../hooks";
import { deletePresentation, getFileUrl, listLibrary, retryGeneration } from "../services/presentations";
import { cap, formatDate, formatSize, IN_PROGRESS } from "../utils/format";
import type { Presentation } from "../types";

export default function LibraryPage() {
  const { data, error, loading, reload } = useAsync(() => listLibrary(50, 0), []);
  const [toDelete, setToDelete] = useState<Presentation | null>(null);
  const [busy, setBusy] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);

  const processing = data?.items.some((p) => IN_PROGRESS.includes(p.processing_status));
  useEffect(() => {
    if (!processing) return;
    const t = setInterval(() => void reload(), 3000);
    return () => clearInterval(t);
  }, [processing, reload]);

  async function remove() {
    if (!toDelete) return;
    setBusy(true);
    try { await deletePresentation(toDelete.id); setToDelete(null); await reload(); } catch (e) { setActionError((e as Error).message); }
    setBusy(false);
  }
  async function open(p: Presentation) {
    try { window.open((await getFileUrl(p.id)).url, "_blank", "noopener"); } catch (e) { setActionError((e as Error).message); }
  }

  return (
    <>
      <PageHeader title="My library" description="Your presentations and the quizzes built from them."
        action={<Link to="/app/upload" className="btn-primary">Upload presentation</Link>} />
      {actionError && <div className="mb-4"><ErrorNote message={actionError} /></div>}
      {loading && !data && <Spinner />}
      {error && !data && <ErrorNote message={error} onRetry={reload} />}
      {data && data.items.length === 0 && (
        <EmptyState title="Your library is empty" text="Upload a presentation and we'll turn it into a quiz."
          action={<Link to="/app/upload" className="btn-primary">Upload presentation</Link>} />
      )}
      <ul className="space-y-3">
        {data?.items.map((p) => (
          <li key={p.id} className="card flex flex-wrap items-center gap-4 p-4">
            <FileText className="text-brand-600" aria-hidden />
            <div className="min-w-0 flex-1">
              <p className="truncate font-medium">{p.filename}</p>
              <p className="text-sm text-ink-soft">
                {p.file_type.toUpperCase()} · {formatSize(p.file_size)} · {formatDate(p.created_at)}
                {p.quiz && p.processing_status === "ready" && ` · ${p.quiz.question_count} questions · ${cap(p.quiz.difficulty)}`}
              </p>
              {p.processing_status === "failed" && <p className="mt-1 text-sm text-red-700">{p.processing_error}</p>}
            </div>
            <StatusBadge status={p.processing_status} />
            <div className="flex flex-wrap gap-2">
              <button className="btn-secondary !py-1.5" onClick={() => open(p)}>Open file</button>
              {p.quiz && p.processing_status === "ready" && <>
                <Link className="btn-primary !py-1.5" to={`/app/quizzes/${p.quiz.id}`}>Open quiz</Link>
                <Link className="btn-secondary !py-1.5" to={`/app/quizzes/${p.quiz.id}/attempts`}>Attempts</Link>
              </>}
              {p.quiz && p.processing_status === "failed" &&
                <button className="btn-primary !py-1.5" onClick={() => retryGeneration(p.quiz!.id).then(reload).catch((e: Error) => setActionError(e.message))}>Retry</button>}
              <button className="btn-secondary !p-2" aria-label={`Delete ${p.filename}`} onClick={() => setToDelete(p)}><Trash2 size={16} /></button>
            </div>
          </li>
        ))}
      </ul>
      <ConfirmDialog open={!!toDelete} title="Delete this presentation?" confirmLabel="Delete" danger busy={busy}
        onConfirm={remove} onCancel={() => setToDelete(null)}>
        This also deletes its quiz, all attempts and the chat history. This can't be undone.
      </ConfirmDialog>
    </>
  );
}
