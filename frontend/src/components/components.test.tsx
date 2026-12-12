import { fireEvent, render, screen } from "@testing-library/react";
import { useState } from "react";
import { QuestionView } from "./quizzes/QuestionView";
import { ReviewList } from "./results/ReviewList";
import { ConfirmDialog } from "./ui/ConfirmDialog";
import type { QuizQuestion, ReviewQuestion } from "../types";

const opts = [{ id: "a", text: "Alpha" }, { id: "b", text: "Beta" }, { id: "c", text: "Gamma" }];
const mk = (t: QuizQuestion["question_type"]): QuizQuestion => ({ id: "q1", position: 1, question_text: "Pick?", question_type: t, options: opts });

function Harness({ type }: { type: QuizQuestion["question_type"] }) {
  const [sel, setSel] = useState<string[]>([]);
  return <><QuestionView question={mk(type)} selected={sel} onChange={setSel} /><output>{sel.join(",")}</output></>;
}

describe("QuestionView", () => {
  it("single choice uses radios and keeps one answer", () => {
    render(<Harness type="single_choice" />);
    expect(screen.getAllByRole("radio")).toHaveLength(3);
    fireEvent.click(screen.getByLabelText("Alpha")); fireEvent.click(screen.getByLabelText("Beta"));
    expect(screen.getByRole("status").textContent).toBe("b");
  });
  it("multiple choice uses checkboxes, allows several, and says so", () => {
    render(<Harness type="multiple_choice" />);
    expect(screen.getByText(/select all that apply/i)).toBeInTheDocument();
    fireEvent.click(screen.getByLabelText("Alpha")); fireEvent.click(screen.getByLabelText("Gamma"));
    expect(screen.getByRole("status").textContent).toBe("a,c");
    fireEvent.click(screen.getByLabelText("Alpha"));
    expect(screen.getByRole("status").textContent).toBe("c");
  });
  it("true/false renders two options", () => {
    render(<QuestionView question={{ ...mk("true_false"), options: [{ id: "true", text: "True" }, { id: "false", text: "False" }] }} selected={[]} onChange={() => {}} />);
    expect(screen.getAllByRole("radio")).toHaveLength(2);
  });
});

describe("ReviewList", () => {
  const base: ReviewQuestion = { ...mk("single_choice"), correct_answers: ["a"], explanation: "Because alpha is first.", source_reference: "Slide 2", selected_answers: ["a"], is_correct: true };
  it("shows explanations for correct, incorrect and unanswered questions", () => {
    render(<ReviewList questions={[base, { ...base, id: "q2", position: 2, explanation: "Beta is wrong.", selected_answers: ["b"], is_correct: false },
      { ...base, id: "q3", position: 3, explanation: "Skipped one.", selected_answers: [], is_correct: false }]} />);
    expect(screen.getByText("Because alpha is first.")).toBeInTheDocument();
    expect(screen.getByText("Beta is wrong.")).toBeInTheDocument();
    expect(screen.getByText("Skipped one.")).toBeInTheDocument();
    expect(screen.getByText("Correct")).toBeInTheDocument();
    expect(screen.getByText("Incorrect")).toBeInTheDocument();
    expect(screen.getByText("Unanswered")).toBeInTheDocument();
  });
});

describe("ConfirmDialog", () => {
  it("confirms, cancels and closes on Escape", () => {
    const ok = vi.fn(), no = vi.fn();
    const { rerender } = render(<ConfirmDialog open title="Sure?" confirmLabel="Yes" onConfirm={ok} onCancel={no}>body</ConfirmDialog>);
    fireEvent.click(screen.getByText("Yes")); expect(ok).toHaveBeenCalled();
    fireEvent.keyDown(window, { key: "Escape" }); expect(no).toHaveBeenCalled();
    rerender(<ConfirmDialog open={false} title="Sure?" confirmLabel="Yes" onConfirm={ok} onCancel={no}>body</ConfirmDialog>);
    expect(screen.queryByRole("dialog")).toBeNull();
  });
});
