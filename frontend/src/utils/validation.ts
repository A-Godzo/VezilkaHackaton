export const MAX_FILE_BYTES = 10 * 1024 * 1024;
export const MIN_QUESTIONS = 3;
export const MAX_QUESTIONS = 20;

export function validateFile(file: File): string | null {
  const ext = file.name.split(".").pop()?.toLowerCase();
  if (ext !== "pdf" && ext !== "pptx") return "Choose a PDF or PPTX file.";
  if (file.size === 0) return "This file is empty.";
  if (file.size > MAX_FILE_BYTES) return "This file is larger than 10 MB.";
  return null;
}

export const clampQuestionCount = (n: number) =>
  Number.isFinite(n) ? Math.min(MAX_QUESTIONS, Math.max(MIN_QUESTIONS, Math.round(n))) : 10;
