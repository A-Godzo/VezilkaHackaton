import type { QuizQuestion } from "../../types";

interface Props { question: QuizQuestion; selected: string[]; onChange: (next: string[]) => void }

export function QuestionView({ question, selected, onChange }: Props) {
  const multiple = question.question_type === "multiple_choice";
  const toggle = (id: string) =>
    onChange(multiple ? (selected.includes(id) ? selected.filter((x) => x !== id) : [...selected, id]) : [id]);
  return (
    <fieldset>
      <legend className="font-display text-2xl leading-snug">{question.question_text}</legend>
      {multiple && <p className="mt-2 text-sm font-medium text-brand-700">Select all that apply.</p>}
      <div className="mt-5 grid gap-2.5">
        {question.options.map((o) => {
          const on = selected.includes(o.id);
          return (
            <label key={o.id} className={`flex cursor-pointer items-start gap-3 rounded-lg border px-4 py-3 ${
              on ? "border-brand-500 bg-brand-50" : "border-paper-line bg-white hover:bg-paper-tint"}`}>
              <input className="mt-1 accent-brand-700" type={multiple ? "checkbox" : "radio"} name={`q-${question.id}`}
                checked={on} onChange={() => toggle(o.id)} />
              <span>{o.text}</span>
            </label>
          );
        })}
      </div>
    </fieldset>
  );
}
