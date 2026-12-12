import { Link, useParams } from "react-router-dom";
import { PageHeader } from "../components/ui/PageHeader";
import { ErrorNote, Spinner } from "../components/ui/Feedback";
import { ReviewList } from "../components/results/ReviewList";
import { useAsync } from "../hooks";
import { getAttempt } from "../services/attempts";
import { formatDateTime } from "../utils/format";

export default function ResultsPage() {
  const { id = "" } = useParams();
  const { data: a, error, loading, reload } = useAsync(() => getAttempt(id), [id]);
  if (loading && !a) return <Spinner />;
  if (error || !a) return <ErrorNote message={error ?? "Not found."} onRetry={reload} />;
  if (a.status !== "completed" || !a.questions)
    return <ErrorNote message="This attempt isn't submitted yet." />;
  const stats = [["Correct", a.correct_count], ["Incorrect", a.incorrect_count], ["Unanswered", a.unanswered_count]];
  return (
    <>
      <PageHeader title={`Attempt ${a.attempt_number} results`} description={`Completed ${formatDateTime(a.completed_at!)}`} />
      <div className="card mb-6 flex flex-wrap items-center gap-8 p-6">
        <div>
          <p className="font-display text-5xl text-brand-800">{Math.round(a.percentage ?? 0)}%</p>
          <p className="text-sm text-ink-soft">Score {a.score} / {a.questions.length}</p>
        </div>
        <dl className="flex gap-8">
          {stats.map(([k, v]) => <div key={k as string}><dt className="text-sm text-ink-soft">{k}</dt><dd className="text-2xl font-medium">{v}</dd></div>)}
        </dl>
      </div>
      <div className="mb-8 flex flex-wrap gap-2">
        <Link className="btn-primary" to={`/app/quizzes/${a.quiz_id}`}>Retake quiz</Link>
        <Link className="btn-secondary" to={`/app/quizzes/${a.quiz_id}/chat?attempt=${a.id}`}>Ask the tutor about this attempt</Link>
        <Link className="btn-secondary" to={`/app/quizzes/${a.quiz_id}/attempts`}>Previous attempts</Link>
        <Link className="btn-secondary" to="/app/library">Back to library</Link>
      </div>
      <ReviewList questions={a.questions} />
    </>
  );
}
