# AgentRouter Toolkit

Talk to AgentRouter (https://agentrouter.org) models from Python.

## 🎁 Free Credit

AgentRouter is free to try with **$200 lifetime credit**.

Invitation link:
https://agentrouter.org/register?aff=7lUt

## ✨ What This Toolkit Does

AgentRouter exposes an Anthropic-Messages-compatible API at `/v1/messages` and
authenticates with `Authorization: Bearer <token>`.

The gateway fingerprints clients. Official Anthropic SDK requests are accepted,
while many third-party clients (for example litellm or raw requests) can be
rejected with `unauthorized client detected` unless they send SDK-like headers.

This toolkit patches `httpx` on import so compatible headers are attached for
AgentRouter requests.

## 🚀 Quick Start

### 1. Install

```bash
pip install -r requirements.txt
```

### 2. Configure environment

```bash
copy .env.example .env
```

Then set your token in `.env`:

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

## 🔌 Using the AgentRouter Gateway

Gateway details:

```text
Base URL:  https://agentrouter.org
Endpoint:  POST /v1/messages
Auth:      Authorization: Bearer <token>
Models:    GET /v1/models (verified: claude-opus-4-8, claude-opus-5, gpt-5.6-sol)
```

### 1. Claude Code or tools using `ANTHROPIC_*` vars (no disguise needed)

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

`ANTHROPIC_AUTH_TOKEN` ensures a Bearer auth header (instead of `x-api-key`).

### 2. Official Anthropic SDK in Python (no disguise needed)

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

### 3. litellm and other third-party clients (disguise required)

```bash
python -m agentrouter "your prompt"
python -m agentrouter --test
```

## 🖥️ CLI Usage

```bash
python -m agentrouter "Write a 500-word essay on renewable energy"
python -m agentrouter -m claude-opus-5 "Explain neural networks"
python -m agentrouter -m gpt-5.6-sol "Write a short story about a robot"
python -m agentrouter --test
python -m agentrouter --test opus
```

## 📚 Library Usage

```python
from agentrouter import ask, call_model

print(ask("claude-opus-4-8", "In one sentence, what is AgentRouter?"))
text, via = call_model("gpt-5.6-sol", [{"role": "user", "content": "Hi"}], 256)
```

## ⚙️ Configuration

```text
AGENTROUTER_TOKEN     required (loaded from .env)
AGENTROUTER_BASE_URL  optional (default: https://agentrouter.org)
CLI model             optional via -m/--model (default: claude-opus-4-8)
```