export type QuestionType = "single_choice" | "multiple_choice" | "true_false";
export type Difficulty = "easy" | "medium" | "hard";
export type ProcessingStatus = "uploaded" | "extracting" | "embedding" | "generating" | "validating" | "ready" | "failed";
export interface ApiErrorBody { error: { code: string; message: string } }

export interface QuizSummary { id: string; title: string; difficulty: Difficulty; question_count: number; generation_status: string }
export interface Presentation {
  id: string; filename: string; file_type: "pdf" | "pptx"; file_size: number; created_at: string;
  processing_status: ProcessingStatus; processing_error: string | null; quiz: QuizSummary | null;
}
export interface Page<T> { items: T[]; total: number; limit: number; offset: number }
export interface Option { id: string; text: string }
export interface QuizQuestion { id: string; position: number; question_text: string; question_type: QuestionType; options: Option[] }
export interface QuizDetail extends QuizSummary { presentation_id: string; questions: QuizQuestion[] }
export interface AttemptSummary {
  id: string; quiz_id: string; status: "in_progress" | "completed"; attempt_number: number | null;
  score: number | null; percentage: number | null; correct_count: number | null; incorrect_count: number | null;
  unanswered_count: number | null; started_at: string; completed_at: string | null;
}
export interface ReviewQuestion extends QuizQuestion {
  correct_answers: string[]; explanation: string; source_reference: string | null;
  selected_answers: string[]; is_correct: boolean;
}
export interface AttemptDetail extends AttemptSummary { questions?: ReviewQuestion[] }
export interface ChatMessage { id: string; role: "user" | "assistant"; content: string; attempt_id: string | null; created_at: string }
export interface DashboardData {
  totals: { presentations: number; quizzes: number; attempts: number };
  recent_presentations: Presentation[];
  recent_attempts: { id: string; quiz_id: string; quiz_title: string; percentage: number; completed_at: string }[];
}
export type Answers = Record<string, string[]>;
