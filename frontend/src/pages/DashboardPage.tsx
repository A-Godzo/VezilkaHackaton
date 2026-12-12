import { Link } from "react-router-dom";
import { Upload } from "lucide-react";
import { PageHeader } from "../components/ui/PageHeader";
import { EmptyState } from "../components/ui/EmptyState";
import { ErrorNote, Spinner } from "../components/ui/Feedback";
import { StatusBadge } from "../components/ui/StatusBadge";
import { useAuth } from "../contexts/AuthContext";
import { useAsync } from "../hooks";
import { getDashboard } from "../services/dashboard";
import { formatDate } from "../utils/format";

export default function DashboardPage() {
  const { user } = useAuth();
  const { data, error, loading, reload } = useAsync(getDashboard, []);
  const name = user?.email ? `, ${user.email.split("@")[0]}` : "";
  const first = data?.recent_presentations.find((p) => p.processing_status === "ready" && p.quiz);
  return (
    <>
      <PageHeader title={`Welcome${name}`} description="Upload slides, take the quiz, then talk through what you missed."
        action={<Link to="/app/upload" className="btn-primary"><Upload size={16} /> Upload presentation</Link>} />
      {loading && !data && <Spinner />}
      {error && !data && <ErrorNote message={error} onRetry={reload} />}
      {data && data.totals.presentations === 0 && (
        <EmptyState title="Nothing to study yet" text="Your presentations, quizzes and attempts will appear here once you upload your first file."
          action={<Link to="/app/upload" className="btn-primary">Upload presentation</Link>} />
      )}
      {data && data.totals.presentations > 0 && (
        <>
          <dl className="grid gap-4 sm:grid-cols-3">
            {([["Presentations", data.totals.presentations], ["Quizzes ready", data.totals.quizzes], ["Attempts", data.totals.attempts]] as const).map(([k, v]) => (
              <div key={k} className="card p-5"><dt className="text-sm text-ink-soft">{k}</dt><dd className="mt-1 font-display text-4xl">{v}</dd></div>
            ))}
          </dl>
          {first?.quiz && (
            <div className="card mt-6 flex flex-wrap items-center justify-between gap-3 p-5">
              <div><p className="text-sm text-ink-soft">Continue studying</p><p className="font-medium">{first.quiz.title}</p></div>
              <Link className="btn-primary" to={`/app/quizzes/${first.quiz.id}`}>Open quiz</Link>
            </div>
          )}
          <div className="mt-8 grid gap-6 lg:grid-cols-2">
            <section><h2 className="mb-3 text-xl font-medium">Recent uploads</h2>
              <ul className="card divide-y divide-paper-line">
                {data.recent_presentations.map((p) => (
                  <li key={p.id} className="flex items-center justify-between gap-3 px-4 py-3">
                    <div className="min-w-0"><p className="truncate font-medium">{p.filename}</p><p className="text-xs text-ink-faint">{formatDate(p.created_at)}</p></div>
                    <StatusBadge status={p.processing_status} />
                  </li>))}
              </ul></section>
            <section><h2 className="mb-3 text-xl font-medium">Recent attempts</h2>
              {data.recent_attempts.length === 0 ? <p className="card p-4 text-sm text-ink-soft">No attempts yet. Take a quiz to see your results here.</p> :
                <ul className="card divide-y divide-paper-line">
                  {data.recent_attempts.map((a) => (
                    <li key={a.id}><Link to={`/app/attempts/${a.id}`} className="flex items-center justify-between px-4 py-3 hover:bg-brand-50">
                      <span className="truncate">{a.quiz_title}</span><span className="font-medium">{Math.round(a.percentage)}%</span></Link></li>))}
                </ul>}</section>
          </div>
        </>
      )}
    </>
  );
}
