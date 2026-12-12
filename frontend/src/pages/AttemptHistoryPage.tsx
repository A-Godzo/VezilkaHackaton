import { Link, useParams } from "react-router-dom";
import { PageHeader } from "../components/ui/PageHeader";
import { EmptyState } from "../components/ui/EmptyState";
import { ErrorNote, Spinner } from "../components/ui/Feedback";
import { useAsync } from "../hooks";
import { listAttempts } from "../services/attempts";
import { formatDateTime } from "../utils/format";

export default function AttemptHistoryPage() {
  const { id = "" } = useParams();
  const { data, error, loading, reload } = useAsync(() => listAttempts(id), [id]);
  if (loading && !data) return <Spinner />;
  if (error || !data) return <ErrorNote message={error ?? "Not found."} onRetry={reload} />;
  return (
    <>
      <PageHeader title="Attempt history" action={<Link className="btn-primary" to={`/app/quizzes/${id}`}>Take quiz</Link>} />
      {data.items.length === 0
        ? <EmptyState title="No attempts yet" text="Finish the quiz once and your results will be saved here." action={<Link className="btn-primary" to={`/app/quizzes/${id}`}>Start quiz</Link>} />
        : <ul className="space-y-3">
            {data.items.map((a) => (
              <li key={a.id}>
                <Link to={`/app/attempts/${a.id}`} className="card flex items-center justify-between gap-4 p-4 hover:bg-brand-50">
                  <div><p className="font-medium">Attempt {a.attempt_number}</p><p className="text-sm text-ink-soft">{formatDateTime(a.completed_at!)}</p></div>
                  <p className="text-right"><span className="text-2xl font-medium">{Math.round(a.percentage ?? 0)}%</span><span className="block text-sm text-ink-soft">{a.score} correct</span></p>
                </Link>
              </li>
            ))}
          </ul>}
    </>
  );
}
