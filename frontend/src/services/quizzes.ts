import { api } from "./api";
import type { QuizDetail } from "../types";

export const getQuiz = (id: string) => api<QuizDetail>(`/quizzes/${id}`);
