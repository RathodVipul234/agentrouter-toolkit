"""Command-line interface for the AgentRouter toolkit.

    python -m agentrouter "your prompt"                 # ask the default model
    python -m agentrouter -m claude-opus-5 "prompt"     # pick a model
    python -m agentrouter --test                        # self-test all models
    python -m agentrouter --test opus                   # filter models by substring
"""

from __future__ import annotations

import sys

from agentrouter.client import API_ROOT, DEFAULT_MODEL, ask, discover_models, test_model


def run_tests(filters: list[str]) -> int:
    filters = [f.lower() for f in filters]
    models = discover_models()
    if filters:
        models = [m for m in models if any(f in m.lower() for f in filters)]
    if not models:
        print("No models matched.", file=sys.stderr)
        return 1

    print(f"Testing {len(models)} model(s) via {API_ROOT}/v1/messages\n")
    ok_count = 0
    for model in models:
        ok, detail = test_model(model)
        mark = "PASS" if ok else "FAIL"
        ok_count += ok
        print(f"  [{mark}] {model:<22} {detail}")
    print(f"\n{ok_count}/{len(models)} models responded successfully.")
    return 0 if ok_count == len(models) else 1


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)

    if argv and argv[0] == "--test":
        try:
            return run_tests(argv[1:])
        except RuntimeError as error:
            print(str(error), file=sys.stderr)
            return 2

    model = DEFAULT_MODEL
    if argv and argv[0] in ("-m", "--model"):
        if len(argv) < 2:
            print('Usage: python -m agentrouter -m MODEL "your prompt"', file=sys.stderr)
            return 2
        model = argv[1]
        argv = argv[2:]

    prompt = " ".join(argv).strip()
    if not prompt:
        try:
            return run_tests([])
        except RuntimeError as error:
            print(str(error), file=sys.stderr)
            return 2

    try:
        print(ask(model, prompt))
        return 0
    except RuntimeError as error:
        print(str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())