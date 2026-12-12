import { api } from "./api";
import type { Difficulty, Page, Presentation } from "../types";

export const uploadPresentation = (file: File, difficulty: Difficulty, questionCount: number) => {
  const form = new FormData();
  form.append("file", file);
  form.append("difficulty", difficulty);
  form.append("question_count", String(questionCount));
  return api<Presentation>("/presentations", { method: "POST", body: form });
};
export const listLibrary = (limit = 20, offset = 0) => api<Page<Presentation>>(`/library?limit=${limit}&offset=${offset}`);
export const getPresentation = (id: string) => api<Presentation>(`/presentations/${id}`);
export const getFileUrl = (id: string) => api<{ url: string }>(`/presentations/${id}/file`);
export const deletePresentation = (id: string) => api<void>(`/presentations/${id}`, { method: "DELETE" });
export const retryGeneration = (quizId: string) => api<Presentation>(`/quizzes/${quizId}/generate`, { method: "POST" });
