import json

DIFFICULTY_GUIDE = {
    "easy": "Fundamental concepts; direct understanding and basic recall of what the material states.",
    "medium": "Understanding, interpretation and application; require telling similar concepts apart.",
    "hard": "Deeper understanding; require combining several concepts or applying them to a less obvious situation.",
}

SYSTEM = """You write exam questions for students, strictly from the provided lecture material.
Rules:
- Use ONLY facts, definitions and concepts present in the material. Never invent content.
- Write in the same language as the material.
- Each question must have one unambiguous reading, plausible distractors, and cover a different concept.
- Every explanation is mandatory. single_choice: explain why the answer is correct. multiple_choice: explain,
  option by option, why each is correct or incorrect. true_false: explain the reasoning behind the judgment.
- Set source_reference to the slide/page label the question is based on (e.g. "Slide 3").
Output ONLY one JSON object, no markdown, in exactly this shape:
{"questions":[{"question_text":"...","question_type":"single_choice|multiple_choice|true_false",
"difficulty":"easy|medium|hard","options":[{"id":"a","text":"..."}],"correct_answers":["a"],
"explanation":"...","source_reference":"Slide 3"}]}
Type rules: single_choice = 3-5 options (ids a,b,c...) and EXACTLY one correct id.
multiple_choice = 4-6 options and 2 or more correct ids. true_false = options exactly
[{"id":"true","text":"True"},{"id":"false","text":"False"}] and correct_answers ["true"] or ["false"]."""


def build_messages(context: str, difficulty: str, distribution: dict[str, int], examples: list[dict]) -> list[dict]:
    total = sum(distribution.values())
    lines = [f"Create exactly {total} questions. Difficulty: {difficulty} - {DIFFICULTY_GUIDE[difficulty]}",
             "Required counts per type (exact):"]
    lines += [f"{t}: {n}" for t, n in distribution.items()]
    if examples:
        lines.append("\nStyle examples from past exams (imitate the style only; never reuse their content):")
        lines += [json.dumps(e, ensure_ascii=False) for e in examples]
    lines.append(f"\nLECTURE MATERIAL:\n{context}")
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": "\n".join(lines)}]
