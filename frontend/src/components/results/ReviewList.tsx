import { Check, X } from "lucide-react";
import type { ReviewQuestion } from "../../types";

export function ReviewList({ questions }: { questions: ReviewQuestion[] }) {
  return (
    <ol className="space-y-5">
      {questions.map((q) => {
        const unanswered = q.selected_answers.length === 0;
        const verdict = q.is_correct ? "Correct" : unanswered ? "Unanswered" : "Incorrect";
        return (
          <li key={q.id} className="card p-5" data-testid={`review-${q.position}`}>
            <div className="flex items-start justify-between gap-3">
              <h3 className="font-display text-lg">{q.position}. {q.question_text}</h3>
              <span className={`shrink-0 rounded-full px-2.5 py-0.5 text-xs font-medium ${q.is_correct ? "bg-brand-50 text-brand-800" : "bg-red-50 text-red-800"}`}>{verdict}</span>
            </div>
            <ul className="mt-3 space-y-1.5">
              {q.options.map((o) => {
                const chosen = q.selected_answers.includes(o.id);
                const right = q.correct_answers.includes(o.id);
                return (
                  <li key={o.id} className={`flex items-center gap-2 rounded-lg border px-3 py-2 text-sm ${
                    right ? "border-brand-200 bg-brand-50" : chosen ? "border-red-200 bg-red-50" : "border-paper-line"}`}>
                    {right ? <Check size={16} className="text-brand-700" aria-label="Correct answer" /> : chosen ? <X size={16} className="text-red-700" aria-label="Your wrong answer" /> : <span className="w-4" />}
                    <span>{o.text}</span>
                    {chosen && <span className="ml-auto text-xs text-ink-faint">Your answer</span>}
                  </li>
                );
              })}
            </ul>
            <div className="mt-4 rounded-lg bg-paper-tint p-3 text-sm">
              <p className="font-medium">Explanation</p>
              <p className="mt-1 whitespace-pre-wrap text-ink-soft">{q.explanation}</p>
              {q.source_reference && <p className="mt-2 text-xs text-ink-faint">Source: {q.source_reference}</p>}
            </div>
          </li>
        );
      })}
    </ol>
  );
}
