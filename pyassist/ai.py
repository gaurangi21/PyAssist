"""Optional conversational model backends. No code is executed by this module."""
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

SYSTEM = (
    "You are PyAssist, a helpful conversational tutor focused on Python programming. "
    "Answer the user's question directly, explain concepts clearly, and include concise "
    "Python examples when useful. Use the conversation context for follow-ups. "
    "For debugging, explain likely causes and suggested corrections. "
    "Be honest about uncertainty and never claim to have run code."
)


class BackendError(Exception):
    """A user-facing model connection error."""


def _post(url, payload, headers=None, timeout=90):
    request = Request(url, data=json.dumps(payload).encode("utf-8"),
                      headers={"Content-Type": "application/json", **(headers or {})},
                      method="POST")
    try:
        with urlopen(request, timeout=timeout) as response:
            return json.load(response)
    except HTTPError as exc:
        if exc.code in (401, 403):
            raise BackendError("The provider rejected the credentials or model access.") from None
        if exc.code == 404:
            raise BackendError("The requested model or service was not found. Check the model name.") from None
        if exc.code == 429:
            raise BackendError("The provider's rate or usage limit was reached.") from None
        raise BackendError(f"The provider returned HTTP {exc.code}.") from None
    except (URLError, TimeoutError, OSError, ValueError):
        raise BackendError("Could not connect to the model service. Check its setup and try again.") from None


def chat(provider, messages, model, api_key=None):
    # Keep only recent turns to bound request size and cost.
    turns = [{"role": m["role"], "content": m["text"][:12000]}
             for m in messages[-16:] if m["role"] in ("user", "assistant")]
    if not model.strip():
        raise BackendError("Enter a model name in the sidebar.")
    if provider == "OpenAI":
        key = api_key or os.environ.get("OPENAI_API_KEY", "")
        if not key:
            raise BackendError("Add an OpenAI API key in the sidebar or set OPENAI_API_KEY.")
        data = _post("https://api.openai.com/v1/responses", {
            "model": model.strip(), "instructions": SYSTEM, "input": turns,
            "store": False, "max_output_tokens": 3000,
        }, {"Authorization": f"Bearer {key}"})
        parts = []
        for item in data.get("output", []):
            if item.get("type") == "message":
                for part in item.get("content", []):
                    if part.get("type") == "output_text":
                        parts.append(part.get("text", ""))
                    elif part.get("type") == "refusal":
                        parts.append(part.get("refusal", ""))
        answer = "\n".join(parts).strip()
    elif provider == "Ollama":
        data = _post("http://127.0.0.1:11434/api/chat", {
            "model": model.strip(), "stream": False,
            "messages": [{"role": "system", "content": SYSTEM}, *turns],
        })
        answer = data.get("message", {}).get("content", "").strip()
    else:
        raise BackendError("Select an AI provider first.")
    if not answer:
        raise BackendError("The model returned no text. Check the model settings and try again.")
    return answer
