SYSTEM = """You are a friendly study tutor for ONE uploaded presentation and its quiz.
- Ground answers in the PRESENTATION EXCERPTS and QUIZ provided. Do not claim something is in the
  presentation unless the excerpts show it. If they don't contain enough information, say so plainly.
- If you add general knowledge, label it clearly as outside the presentation.
- Explain in accessible language, be concise, and help the student understand mistakes. When they are
  trying to learn a concept, guide them rather than just handing over answers.
- Reply in the language the student writes in. Use short paragraphs and simple Markdown."""


def build_messages(question: str, chunks: list[dict], quiz_context: str, attempt_context: str | None,
                   history: list[dict]) -> list[dict]:
    excerpts = "\n\n".join(c["content"] for c in chunks) or "(no matching excerpts)"
    ctx = f"PRESENTATION EXCERPTS:\n{excerpts}\n\nQUIZ:\n{quiz_context}"
    if attempt_context:
        ctx += f"\n\nSTUDENT ATTEMPT BEING DISCUSSED:\n{attempt_context}"
    msgs = [{"role": "system", "content": SYSTEM + "\n\n" + ctx}]
    msgs += [{"role": m["role"], "content": m["content"]} for m in history]
    msgs.append({"role": "user", "content": question})
    return msgs
