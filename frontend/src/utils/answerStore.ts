import type { Answers } from "../types";

const key = (attemptId: string) => `studyloom:answers:${attemptId}`;

export function loadAnswers(attemptId: string): Answers {
  try {
    const raw = localStorage.getItem(key(attemptId));
    return raw ? (JSON.parse(raw) as Answers) : {};
  } catch { return {}; }
}
export function saveAnswers(attemptId: string, answers: Answers): void {
  try { localStorage.setItem(key(attemptId), JSON.stringify(answers)); } catch { /* storage unavailable */ }
}
export function clearAnswers(attemptId: string): void {
  try { localStorage.removeItem(key(attemptId)); } catch { /* ignore */ }
}
