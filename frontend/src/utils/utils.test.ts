import { clampQuestionCount, validateFile } from "./validation";
import { clearAnswers, loadAnswers, saveAnswers } from "./answerStore";

const f = (name: string, size: number) => new File([new Uint8Array(size)], name);

describe("validateFile", () => {
  it("accepts pdf and pptx", () => { expect(validateFile(f("a.pdf", 10))).toBeNull(); expect(validateFile(f("A.PPTX", 10))).toBeNull(); });
  it("rejects other types", () => expect(validateFile(f("a.docx", 10))).toMatch(/PDF or PPTX/));
  it("rejects files over 10 MB", () => expect(validateFile(f("a.pdf", 10 * 1024 * 1024 + 1))).toMatch(/10 MB/));
  it("rejects empty files", () => expect(validateFile(f("a.pdf", 0))).toMatch(/empty/));
});

describe("clampQuestionCount", () => {
  it("clamps to 3..20", () => { expect(clampQuestionCount(1)).toBe(3); expect(clampQuestionCount(99)).toBe(20); expect(clampQuestionCount(7.4)).toBe(7); });
  it("falls back to 10 for NaN", () => expect(clampQuestionCount(NaN)).toBe(10));
});

describe("answerStore", () => {
  it("persists and clears answers per attempt", () => {
    saveAnswers("a1", { q1: ["a"] });
    expect(loadAnswers("a1")).toEqual({ q1: ["a"] });
    expect(loadAnswers("a2")).toEqual({});
    clearAnswers("a1");
    expect(loadAnswers("a1")).toEqual({});
  });
  it("survives corrupt storage", () => { localStorage.setItem("studyloom:answers:bad", "{"); expect(loadAnswers("bad")).toEqual({}); });
});
