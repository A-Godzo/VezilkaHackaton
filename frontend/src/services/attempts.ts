import { api } from "./api";
import type { Answers, AttemptDetail, AttemptSummary } from "../types";

export const startAttempt = (quizId: string) => api<AttemptSummary>(`/quizzes/${quizId}/attempts`, { method: "POST" });
export const listAttempts = (quizId: string) => api<{ items: AttemptSummary[] }>(`/quizzes/${quizId}/attempts`);
export const getAttempt = (id: string) => api<AttemptDetail>(`/attempts/${id}`);
export const submitAttempt = (id: string, answers: Answers) =>
  api<AttemptDetail>(`/attempts/${id}/submit`, { method: "POST", body: JSON.stringify({ answers }) });
