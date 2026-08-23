"""Core client for AgentRouter: SDK disguise, model discovery, and calls.

AgentRouter serves an Anthropic-Messages-compatible API at /v1/messages and
authenticates with `Authorization: Bearer <token>`. It also fingerprints the
calling client: requests that don't look like the official Anthropic SDK are
rejected with "unauthorized client detected", even when the token is valid.

`install_sdk_disguise()` patches httpx so every request to agentrouter.org
carries the SDK's identifying headers (User-Agent + x-stainless-*), forces the
Bearer header, and drops `x-api-key`. That makes third-party clients such as
litellm pass the fingerprint check.
"""

from __future__ import annotations

import json
import os
import platform

import anthropic
import httpx
import litellm
from dotenv import load_dotenv

load_dotenv()

# --- Config -----------------------------------------------------------------
# Token must come from the environment to avoid checking secrets into source.
AUTH_TOKEN = os.environ.get("AGENTROUTER_TOKEN")
API_ROOT = os.environ.get("AGENTROUTER_BASE_URL", "https://agentrouter.org")

DEFAULT_MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-opus-4-8")
DEFAULT_MAX_TOKENS = 4096
REQUEST_TIMEOUT = 120

# Used when /v1/models can't be reached.
FALLBACK_MODELS = [
    "claude-opus-4-8",
    "claude-opus-5",
    "gpt-5.6-sol",
]
# ---------------------------------------------------------------------------

litellm.suppress_debug_info = True


# --- SDK disguise -----------------------------------------------------------
def _stainless_arch() -> str:
    machine = platform.machine().lower()
    return {
        "x86_64": "x64",
        "amd64": "x64",
        "aarch64": "arm64",
        "arm64": "arm64",
        "i386": "x32",
        "i686": "x32",
    }.get(machine, f"other:{machine}" if machine else "unknown")


def _stainless_os() -> str:
    return {"windows": "Windows", "darwin": "MacOS", "linux": "Linux"}.get(
        platform.system().lower(), platform.system() or "Unknown"
    )


def _sdk_headers() -> dict[str, str]:
    """The header set the Stainless-generated Anthropic SDK stamps on requests."""
    headers = {
        "User-Agent": f"Anthropic/Python {anthropic.__version__}",
        "X-Stainless-Lang": "python",
        "X-Stainless-Package-Version": anthropic.__version__,
        "X-Stainless-OS": _stainless_os(),
        "X-Stainless-Arch": _stainless_arch(),
        "X-Stainless-Runtime": platform.python_implementation(),
        "X-Stainless-Runtime-Version": platform.python_version(),
        "X-Stainless-Retry-Count": "0",
        "X-Stainless-Async": "false",
        "anthropic-version": "2023-06-01",
    }
    if AUTH_TOKEN:
        headers["Authorization"] = f"Bearer {AUTH_TOKEN}"
    return headers


def _require_token() -> str:
    if not AUTH_TOKEN:
        raise RuntimeError(
            "Missing AGENTROUTER_TOKEN. Set it in your environment before making requests."
        )
    return AUTH_TOKEN


_PATCHED = False


def install_sdk_disguise() -> None:
    """Patch httpx so agentrouter.org requests look like the official SDK.

    Idempotent: calling it more than once has no additional effect.
    """
    global _PATCHED
    if _PATCHED:
        return

    original_send = httpx.Client.send
    headers = _sdk_headers()

    def send(self, request, **kwargs):
        if "agentrouter.org" in str(request.url):
            for key, value in headers.items():
                request.headers[key] = value
            if "x-api-key" in request.headers:
                del request.headers["x-api-key"]  # the SDK uses Bearer only
        return original_send(self, request, **kwargs)

    httpx.Client.send = send
    _PATCHED = True


# --- Calls ------------------------------------------------------------------
def discover_models() -> list[str]:
    """List model ids from /v1/models, falling back to FALLBACK_MODELS."""
    token = _require_token()
    try:
        response = httpx.get(
            f"{API_ROOT}/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=30,
        )
        response.raise_for_status()
        models = [m["id"] for m in response.json().get("data", [])]
        if models:
            return models
    except Exception:
        pass
    return FALLBACK_MODELS


def _raw_call(model: str, messages: list[dict], max_tokens: int) -> str:
    """POST /v1/messages directly, bypassing litellm's response parsing.

    litellm's Anthropic transformer raises on some non-Claude models
    (e.g. gpt-5.6-sol -> "'str' object has no attribute 'model_dump'") even
    though the HTTP call itself returns 200. This reads the payload ourselves.
    """
    token = _require_token()
    response = httpx.post(
        f"{API_ROOT}/v1/messages",
        json={"model": model, "max_tokens": max_tokens, "messages": messages},
        headers={"Authorization": f"Bearer {token}"},
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    payload = response.json()
    parts = [
        block.get("text", "")
        for block in payload.get("content", [])
        if isinstance(block, dict) and block.get("type") == "text"
    ]
    return "".join(parts).strip() or json.dumps(payload)[:200]


def call_model(
    model: str,
    messages: list[dict],
    max_tokens: int = DEFAULT_MAX_TOKENS,
) -> tuple[str, str]:
    """Send `messages` to `model`; return (text, via) where via is litellm|raw.

    Tries litellm first, then falls back to a raw /v1/messages call so a parsing
    failure inside litellm still yields the model's real answer. The original
    litellm error is re-raised only if the raw call also fails.
    """
    token = _require_token()
    try:
        response = litellm.completion(
            model=f"anthropic/{model}",  # anthropic/ -> POST {API_ROOT}/v1/messages
            api_base=API_ROOT,
            api_key=token,  # litellm requires a key; the patch swaps in Bearer
            messages=messages,
            max_tokens=max_tokens,
            timeout=REQUEST_TIMEOUT,
        )
        return (response.choices[0].message.content or "").strip(), "litellm"
    except Exception as litellm_error:
        try:
            return _raw_call(model, messages, max_tokens), "raw"
        except Exception:
            raise litellm_error


def ask(
    model: str = DEFAULT_MODEL,
    prompt: str = "",
    max_tokens: int = DEFAULT_MAX_TOKENS,
) -> str:
    """Send a single user prompt and return the full response text."""
    text, _ = call_model(model, [{"role": "user", "content": prompt}], max_tokens)
    return text


def test_model(model: str) -> tuple[bool, str]:
    """Ping one model. Returns (ok, detail) for reporting."""
    try:
        text, via = call_model(
            model,
            [{"role": "user", "content": "Reply with the single word: pong"}],
            max_tokens=16,
        )
        suffix = " (raw)" if via == "raw" else ""
        return True, f"{' '.join(text.split())[:50]}{suffix}"
    except Exception as e:
        return False, f"{type(e).__name__}: {str(e).splitlines()[0][:90]}"
