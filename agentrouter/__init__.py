"""AgentRouter toolkit -- talk to AgentRouter's models from Python."""

from agentrouter.client import (
    API_ROOT,
    DEFAULT_MAX_TOKENS,
    DEFAULT_MODEL,
    FALLBACK_MODELS,
    ask,
    call_model,
    discover_models,
    install_sdk_disguise,
    test_model,
)

__all__ = [
    "API_ROOT", "DEFAULT_MAX_TOKENS", "DEFAULT_MODEL", "FALLBACK_MODELS",
    "ask", "call_model", "discover_models", "install_sdk_disguise", "test_model",
]

__version__ = "0.1.0"
# The disguise must be active before any request goes out, so install on import.
install_sdk_disguise()
