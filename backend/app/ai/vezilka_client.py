"""VEZILKA gateway (OpenAI-compatible). The API key stays server-side."""
from openai import OpenAI

from app.core.config import get_settings


def _client() -> OpenAI:
    s = get_settings()
    return OpenAI(base_url=s.vezilka_base_url, api_key=s.vezilka_api_key, timeout=120)


def chat(messages: list[dict], json_mode: bool = False) -> str:
    s = get_settings()
    kwargs: dict = {"model": s.vezilka_chat_model, "messages": messages,
                    "extra_body": {"chat_template_kwargs": {"enable_thinking": False}}}
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
    return _client().chat.completions.create(**kwargs).choices[0].message.content or ""


def chat_vision(model: str, image_b64_png: str, prompt: str) -> str:
    """Image-input chat completion (used for OCR). Unverified against the live gateway."""
    messages = [{"role": "user", "content": [
        {"type": "text", "text": prompt},
        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_b64_png}"}}]}]
    r = _client().chat.completions.create(model=model, messages=messages, temperature=0)
    return r.choices[0].message.content or ""


def embed(texts: list[str]) -> list[list[float]]:
    s = get_settings()
    if not s.vezilka_embedding_model:
        raise RuntimeError("VEZILKA_EMBEDDING_MODEL is not configured.")
    r = _client().embeddings.create(model=s.vezilka_embedding_model, input=texts)
    return [d.embedding for d in sorted(r.data, key=lambda d: d.index)]
