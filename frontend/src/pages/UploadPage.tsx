import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { FileUp } from "lucide-react";
import { PageHeader } from "../components/ui/PageHeader";
import { ErrorNote } from "../components/ui/Feedback";
import { getPresentation, retryGeneration, uploadPresentation } from "../services/presentations";
import { clampQuestionCount, MAX_QUESTIONS, MIN_QUESTIONS, validateFile } from "../utils/validation";
import { formatSize } from "../utils/format";
import type { Difficulty, Presentation, ProcessingStatus } from "../types";

const STEPS: { status: ProcessingStatus; label: string }[] = [
  { status: "uploaded", label: "Uploaded" }, { status: "extracting", label: "Reading your slides" },
  { status: "embedding", label: "Indexing for the tutor" }, { status: "generating", label: "Writing questions" },
  { status: "validating", label: "Checking the quiz" }];

export default function UploadPage() {
  const nav = useNavigate();
  const input = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [difficulty, setDifficulty] = useState<Difficulty>("medium");
  const [count, setCount] = useState(10);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [job, setJob] = useState<Presentation | null>(null);

  useEffect(() => {
    if (!job || job.processing_status === "ready" || job.processing_status === "failed") return;
    const t = setInterval(() => getPresentation(job.id).then(setJob).catch(() => undefined), 2000);
    return () => clearInterval(t);
  }, [job]);
  useEffect(() => {
    if (job?.processing_status === "ready" && job.quiz) nav(`/app/quizzes/${job.quiz.id}`);
  }, [job, nav]);

  const pick = (f: File | undefined) => { if (f) { setError(validateFile(f)); setFile(f); } };
  async function start() {
    if (!file) return;
    const v = validateFile(file);
    if (v) return setError(v);
    setBusy(true); setError(null);
    try { setJob(await uploadPresentation(file, difficulty, count)); } catch (e) { setError((e as Error).message); }
    setBusy(false);
  }
  async function retry() {
    if (!job?.quiz) return;
    try { setJob(await retryGeneration(job.quiz.id)); } catch (e) { setError((e as Error).message); }
  }

  if (job) {
    const failed = job.processing_status === "failed";
    const at = STEPS.findIndex((s) => s.status === job.processing_status);
    return (
      <>
        <PageHeader title="Building your quiz" description={job.filename} />
        <div className="card p-6">
          <ol className="space-y-3">
            {STEPS.map((s, i) => (
              <li key={s.status} className={`flex items-center gap-3 text-sm ${i < at ? "text-brand-700" : i === at && !failed ? "font-medium text-ink" : "text-ink-faint"}`}>
                <span className={`h-2.5 w-2.5 rounded-full ${i < at ? "bg-brand-600" : i === at && !failed ? "animate-pulse bg-brand-500" : "bg-paper-line"}`} />
                {s.label}
              </li>
            ))}
          </ol>
          {failed && (
            <div className="mt-6 space-y-3">
              <ErrorNote message={job.processing_error ?? "Processing failed."} />
              <div className="flex gap-2">
                <button className="btn-primary" onClick={retry}>Retry generation</button>
                <button className="btn-secondary" onClick={() => { setJob(null); setFile(null); }}>Choose another file</button>
              </div>
            </div>
          )}
          {!failed && <p className="mt-6 text-sm text-ink-soft">This usually takes under a minute. You can leave this page; the quiz will appear in <Link className="underline" to="/app/library">My library</Link>.</p>}
          {error && <div className="mt-4"><ErrorNote message={error} /></div>}
        </div>
      </>
    );
  }

  return (
    <>
      <PageHeader title="Upload presentation" description="Add a PDF or PowerPoint file and choose how your quiz should feel." />
      <div className="grid gap-6 lg:grid-cols-5">
        <div className="card p-6 lg:col-span-3">
          <button type="button" onClick={() => input.current?.click()}
            onDragOver={(e) => e.preventDefault()} onDrop={(e) => { e.preventDefault(); pick(e.dataTransfer.files[0]); }}
            className="grid w-full place-items-center rounded-xl border-2 border-dashed border-paper-line px-4 py-12 text-center hover:bg-brand-50">
            <FileUp className="text-brand-600" />
            {file ? <span className="mt-2 font-medium">{file.name} <span className="font-normal text-ink-faint">({formatSize(file.size)})</span></span>
              : <span className="mt-2 text-ink-soft">Drop a file here, or choose one. PDF or PPTX, up to 10 MB.</span>}
          </button>
          <input ref={input} type="file" accept=".pdf,.pptx" className="sr-only" aria-label="Presentation file" onChange={(e) => pick(e.target.files?.[0])} />
        </div>
        <div className="card space-y-5 p-6 lg:col-span-2">
          <fieldset>
            <legend className="text-sm font-medium">Difficulty</legend>
            <div className="mt-2 grid grid-cols-3 gap-2">
              {(["easy", "medium", "hard"] as Difficulty[]).map((d) => (
                <label key={d} className={`cursor-pointer rounded-lg border px-3 py-2 text-center text-sm capitalize ${difficulty === d ? "border-brand-500 bg-brand-50 font-medium" : "border-paper-line"}`}>
                  <input type="radio" className="sr-only" name="difficulty" checked={difficulty === d} onChange={() => setDifficulty(d)} />{d}
                </label>
              ))}
            </div>
          </fieldset>
          <label className="block text-sm font-medium">Number of questions ({MIN_QUESTIONS}–{MAX_QUESTIONS})
            <input className="input mt-2" type="number" min={MIN_QUESTIONS} max={MAX_QUESTIONS} value={count}
              onChange={(e) => setCount(Number(e.target.value))} onBlur={() => setCount(clampQuestionCount(count))} />
          </label>
          <p className="text-xs text-ink-soft">Every quiz mixes single-choice, multiple-choice and true/false questions.</p>
          {error && <ErrorNote message={error} />}
          <button className="btn-primary w-full" disabled={!file || busy || !!(file && validateFile(file))} onClick={start}>
            {busy ? "Uploading…" : "Generate quiz"}
          </button>
        </div>
      </div>
    </>
  );
}
