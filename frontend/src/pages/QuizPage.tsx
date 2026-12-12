import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { MessageSquare } from "lucide-react";
import { PageHeader } from "../components/ui/PageHeader";
import { ErrorNote, Spinner } from "../components/ui/Feedback";
import { ConfirmDialog } from "../components/ui/ConfirmDialog";
import { QuestionView } from "../components/quizzes/QuestionView";
import { getQuiz } from "../services/quizzes";
import { startAttempt, submitAttempt } from "../services/attempts";
import { clearAnswers, loadAnswers, saveAnswers } from "../utils/answerStore";
import type { Answers, QuizDetail } from "../types";

export default function QuizPage() {
  const { id = "" } = useParams();
  const nav = useNavigate();
  const [quiz, setQuiz] = useState<QuizDetail | null>(null);
  const [attemptId, setAttemptId] = useState<string | null>(null);
  const [answers, setAnswers] = useState<Answers>({});
  const [index, setIndex] = useState(0);
  const [reviewing, setReviewing] = useState(false);
  const [confirm, setConfirm] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let live = true;
    (async () => {
      try {
        const q = await getQuiz(id);
        if (q.generation_status !== "ready") throw new Error("This quiz isn't ready yet. Check My library for its status.");
        const a = await startAttempt(id);  // resumes an unfinished attempt after refresh
        if (!live) return;
        setQuiz(q); setAttemptId(a.id); setAnswers(loadAnswers(a.id));
      } catch (e) { if (live) setError((e as Error).message); }
    })();
    return () => { live = false; };
  }, [id]);

  if (error && !quiz) return <ErrorNote message={error} />;
  if (!quiz || !attemptId) return <Spinner label="Preparing your quiz…" />;

  const total = quiz.questions.length;
  const answered = quiz.questions.filter((q) => (answers[q.id] ?? []).length > 0);
  const unanswered = quiz.questions.filter((q) => (answers[q.id] ?? []).length === 0);
  const q = quiz.questions[index];
  const setAnswer = (qid: string, sel: string[]) => {
    const next = { ...answers, [qid]: sel };
    setAnswers(next); saveAnswers(attemptId, next);
  };
  async function submit() {
    setBusy(true); setError(null);
    try {
      const res = await submitAttempt(attemptId!, answers);
      clearAnswers(attemptId!);
      nav(`/app/attempts/${res.id}`, { replace: true });
    } catch (e) { setError((e as Error).message); setConfirm(false); }
    setBusy(false);
  }

  const chatLink = <Link to={`/app/quizzes/${id}/chat`} className="btn-secondary"><MessageSquare size={16} /> Ask the tutor</Link>;

  if (reviewing) {
    return (
      <>
        <PageHeader title="Review before submitting" description={`${answered.length} of ${total} answered.`} action={chatLink} />
        {error && <div className="mb-4"><ErrorNote message={error} /></div>}
        <ul className="card divide-y divide-paper-line">
          {quiz.questions.map((x, i) => {
            const done = (answers[x.id] ?? []).length > 0;
            return (
              <li key={x.id}>
                <button className="flex w-full items-center justify-between gap-3 px-4 py-3 text-left hover:bg-paper-tint"
                  onClick={() => { setIndex(i); setReviewing(false); }}>
                  <span className="truncate">{i + 1}. {x.question_text}</span>
                  <span className={`shrink-0 text-xs font-medium ${done ? "text-brand-700" : "text-amber-700"}`}>{done ? "Answered" : "Unanswered"}</span>
                </button>
              </li>
            );
          })}
        </ul>
        <div className="mt-6 flex justify-between">
          <button className="btn-secondary" onClick={() => setReviewing(false)}>Back to questions</button>
          <button className="btn-primary" onClick={() => setConfirm(true)}>Submit quiz</button>
        </div>
        <ConfirmDialog open={confirm} title="Submit your answers?" confirmLabel="Submit" busy={busy} onConfirm={submit} onCancel={() => setConfirm(false)}>
          {unanswered.length > 0 ? `${unanswered.length} question${unanswered.length > 1 ? "s are" : " is"} unanswered and will count as incorrect. ` : ""}
          You can't change your answers after submitting, but you can retake the quiz.
        </ConfirmDialog>
      </>
    );
  }

  return (
    <>
      <PageHeader title={quiz.title} description={`Question ${index + 1} of ${total}`} action={chatLink} />
      <div className="mb-6 h-2 overflow-hidden rounded-full bg-paper-line" role="progressbar" aria-valuenow={answered.length} aria-valuemin={0} aria-valuemax={total} aria-label="Answered questions">
        <div className="h-full bg-brand-600 transition-all" style={{ width: `${(answered.length / total) * 100}%` }} />
      </div>
      <div className="card p-6 sm:p-8">
        <QuestionView key={q.id} question={q} selected={answers[q.id] ?? []} onChange={(s) => setAnswer(q.id, s)} />
      </div>
      <nav className="mt-5 flex flex-wrap gap-1.5" aria-label="Question navigation">
        {quiz.questions.map((x, i) => (
          <button key={x.id} onClick={() => setIndex(i)} aria-label={`Question ${i + 1}${(answers[x.id] ?? []).length ? ", answered" : ", unanswered"}`}
            aria-current={i === index} className={`h-9 w-9 rounded-lg border text-sm ${i === index ? "border-brand-700 bg-brand-700 text-white" : (answers[x.id] ?? []).length ? "border-brand-200 bg-brand-50" : "border-paper-line bg-white"}`}>{i + 1}</button>
        ))}
      </nav>
      <div className="mt-6 flex justify-between">
        <button className="btn-secondary" disabled={index === 0} onClick={() => setIndex(index - 1)}>Previous</button>
        {index < total - 1
          ? <button className="btn-primary" onClick={() => setIndex(index + 1)}>Next</button>
          : <button className="btn-primary" onClick={() => setReviewing(true)}>Review answers</button>}
      </div>
    </>
  );
}
