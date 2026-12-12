import { useEffect, useRef, useState, type FormEvent } from "react";
import { useParams, useSearchParams } from "react-router-dom";
import ReactMarkdown from "react-markdown";
import { Send } from "lucide-react";
import { PageHeader } from "../components/ui/PageHeader";
import { ErrorNote, Spinner } from "../components/ui/Feedback";
import { getChat, sendMessage } from "../services/chat";
import type { ChatMessage } from "../types";

export default function ChatPage() {
  const { id = "" } = useParams();
  const attemptId = useSearchParams()[0].get("attempt");
  const [messages, setMessages] = useState<ChatMessage[] | null>(null);
  const [text, setText] = useState("");
  const [pending, setPending] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const end = useRef<HTMLDivElement>(null);

  useEffect(() => { getChat(id).then((c) => setMessages(c.messages)).catch((e: Error) => setError(e.message)); }, [id]);
  useEffect(() => { end.current?.scrollIntoView?.({ behavior: "smooth" }); }, [messages, pending]);

  async function send(e: FormEvent) {
    e.preventDefault();
    const content = text.trim();
    if (!content || pending) return;
    setPending(content); setError(null);
    try {
      const r = await sendMessage(id, content, attemptId);
      setMessages((m) => [...(m ?? []), r.user_message, r.assistant_message]);
      setText("");
    } catch (err) { setError((err as Error).message); }  // text stays in the box so the user can retry
    setPending(null);
  }

  if (!messages) return error ? <ErrorNote message={error} /> : <Spinner />;
  return (
    <div className="flex h-[calc(100vh-9rem)] flex-col">
      <PageHeader title="Study tutor" description={attemptId ? "Discussing your selected attempt." : "Ask about your slides or any quiz question."} />
      <div className="card flex-1 space-y-4 overflow-y-auto p-4" aria-live="polite">
        {messages.length === 0 && !pending && <p className="py-8 text-center text-ink-soft">Ask anything about the presentation, for example "Explain the main idea of slide 3."</p>}
        {[...messages, ...(pending ? [{ id: "pending", role: "user" as const, content: pending, attempt_id: null, created_at: "" }] : [])].map((m) => (
          <div key={m.id} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
            <div className={`max-w-[85%] rounded-2xl px-4 py-2.5 text-sm ${m.role === "user" ? "bg-brand-700 text-white" : "border border-paper-line bg-paper-tint"}`}>
              {m.role === "user" ? <p className="whitespace-pre-wrap">{m.content}</p>
                : <div className="space-y-2 [&_li]:ml-4 [&_li]:list-disc [&_pre]:overflow-x-auto"><ReactMarkdown>{m.content}</ReactMarkdown></div>}
            </div>
          </div>
        ))}
        {pending && <p className="text-sm text-ink-faint" role="status">Tutor is thinking…</p>}
        <div ref={end} />
      </div>
      {error && <div className="mt-3"><ErrorNote message={error} /></div>}
      <form onSubmit={send} className="mt-3 flex gap-2">
        <input className="input" value={text} onChange={(e) => setText(e.target.value)} maxLength={4000} placeholder="Ask a question…" aria-label="Message" />
        <button className="btn-primary" disabled={!text.trim() || !!pending} aria-label="Send"><Send size={16} /></button>
      </form>
    </div>
  );
}
