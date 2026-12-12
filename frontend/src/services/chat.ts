import { api } from "./api";
import type { ChatMessage } from "../types";

export const getChat = (quizId: string) => api<{ id: string; messages: ChatMessage[] }>(`/quizzes/${quizId}/chat`);
export const sendMessage = (quizId: string, content: string, attemptId?: string | null) =>
  api<{ user_message: ChatMessage; assistant_message: ChatMessage }>(`/quizzes/${quizId}/chat/messages`, {
    method: "POST", body: JSON.stringify({ content, attempt_id: attemptId ?? null }) });
