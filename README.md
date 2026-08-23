# AgentRouter Toolkit

Python client and CLI for AgentRouter, a free LLM API gateway compatible with the Anthropic Messages API.

Use this repo if you are searching for: free LLM API, AgentRouter Python client, Anthropic compatible API, litellm AgentRouter setup, or unauthorized client detected fix.

## TOC

- [Free Credit](#free-credit)
- [Why This Repo](#why-this-repo)
- [Quick Start](#quick-start)
- [Gateway Details](#gateway-details)
- [CLI Usage](#cli-usage)
- [Library Usage](#library-usage)
- [Configuration](#configuration)
- [Use Cases](#use-cases)
- [Troubleshooting](#troubleshooting)
- [FAQ](#faq)
- [SEO Docs](#seo-docs)

## Free Credit

AgentRouter is free to try with **$200 lifetime credit**.

Invitation link:
https://agentrouter.org/register?aff=7lUt

## Why This Repo

AgentRouter exposes an Anthropic-Messages-compatible API at `/v1/messages` with Bearer auth.

Some third-party clients are rejected by gateway fingerprinting with `unauthorized client detected` unless SDK-style headers are present.

This toolkit patches `httpx` for AgentRouter requests so popular Python flows keep working, including litellm fallbacks.

## Quick Start

### 1. Install

```bash
pip install -r requirements.txt
```

### 2. Configure environment

```bash
copy .env.example .env
```

Set values in `.env`:

```env
AGENTROUTER_TOKEN=your_token_here
AGENTROUTER_BASE_URL=https://agentrouter.org
ANTHROPIC_MODEL=claude-opus-4-8
```

### 3. Run

```bash
python -m agentrouter "Write a 500-word essay on renewable energy"
python -m agentrouter --test
```

## Gateway Details

```text
Base URL:  https://agentrouter.org
Endpoint:  POST /v1/messages
Auth:      Authorization: Bearer <token>
Models:    GET /v1/models (verified: claude-opus-4-8, claude-opus-5, gpt-5.6-sol)
```

### Claude Code and ANTHROPIC_* tools

PowerShell:

```powershell
$env:ANTHROPIC_BASE_URL = "https://agentrouter.org"
$env:ANTHROPIC_AUTH_TOKEN = "<your_token>"
$env:ANTHROPIC_MODEL = "claude-opus-4-8"
```

cmd:

```bat
set ANTHROPIC_BASE_URL=https://agentrouter.org
set ANTHROPIC_AUTH_TOKEN=<your_token>
set ANTHROPIC_MODEL=claude-opus-4-8
```

### Official Anthropic SDK in Python

```python
import anthropic

client = anthropic.Anthropic(
    base_url="https://agentrouter.org",
    auth_token="<your_token>",
)

msg = client.messages.create(
    model="claude-opus-4-8",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Hello"}],
)

print(msg.content[0].text)
```

### litellm or other third-party clients

```bash
python -m agentrouter "your prompt"
python -m agentrouter --test
```

## CLI Usage

```bash
python -m agentrouter "Write a 500-word essay on renewable energy"
python -m agentrouter -m claude-opus-5 "Explain neural networks"
python -m agentrouter -m gpt-5.6-sol "Write a short story about a robot"
python -m agentrouter --test
python -m agentrouter --test opus
```

## Library Usage

```python
from agentrouter import ask, call_model

print(ask("claude-opus-4-8", "In one sentence, what is AgentRouter?"))
text, via = call_model("gpt-5.6-sol", [{"role": "user", "content": "Hi"}], 256)
```

## Configuration

```text
AGENTROUTER_TOKEN     required (loaded from .env)
AGENTROUTER_BASE_URL  optional (default: https://agentrouter.org)
ANTHROPIC_MODEL       optional (default model when -m is omitted)
```

## Use Cases

- Build a Python app on top of a free LLM API with fast setup.
- Switch between Claude and GPT-style models through one gateway.
- Keep Anthropic-compatible request format while using third-party tooling.
- Test model availability quickly before shipping prompts to production.

## Troubleshooting

- Error `Missing AGENTROUTER_TOKEN`: create `.env` from `.env.example` and set your token.
- Error `unauthorized client detected`: use this toolkit path or official Anthropic SDK headers.
- Authentication failures: verify token value and ensure no stale environment variable overrides `.env`.
- Model mismatch: set `ANTHROPIC_MODEL` or pass `-m MODEL` in CLI.

More details: see `docs/troubleshooting.md`.

## FAQ

### Is this a free LLM API?

AgentRouter offers free starter credit; this toolkit helps you use it from Python quickly.

### Does this support litellm?

Yes. The client attempts litellm first and falls back to a raw call path if needed.

### Can I change default model globally?

Yes. Set `ANTHROPIC_MODEL` in `.env`.

## SEO Docs

- `docs/free-llm-api-python.md`
- `docs/agentrouter-python-guide.md`
- `docs/troubleshooting.md`