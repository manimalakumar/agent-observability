# See an agent’s work with Hermes and NeMo Relay

An agent’s final answer does not explain how it got there. This hands-on notebook uses **Hermes Agent, a local Ollama model, and NeMo Relay** to fix a real [dateutil midnight-rollover bug](https://github.com/dateutil/dateutil/issues/658), verify the patch independently, and inspect the recorded model/tool execution.

The trace reveals a test-environment detour and motivates a follow-up experiment. **This demo establishes visibility; no optimization has yet been measured.**

## What you’ll learn

- Run a coding task through Hermes Agent with a local model.
- Pair Relay ATOF scope start/end events and follow parent relationships.
- Inspect prompts, context, model/tool calls, results, and timing.
- Turn trace evidence into a testable workflow-improvement hypothesis.

## The task and recorded result

The affected parser treats `2007-04-05T24:00` as April 5 at midnight. It should return **April 6 at midnight**.

The notebook includes outputs from one recorded attempt:

| Evidence | Result |
| --- | --- |
| Model calls | 27 |
| Tool calls | 32 |
| Deterministic behavioral checks | 149 passed |
| Agent’s focused parser tests | 581 passed, 4 xfailed |
| Broader repository suite | Incomplete: optional test dependencies were missing |

The independent checks cover rollover boundaries, timezone offsets, ordinary-time controls, invalid times, and bare-time behavior. They evaluate the patched code rather than relying on the agent’s claim of success.

Results can vary; a new attempt may produce a different patch, execution path, or result.

## Follow the notebook

1. Reproduce the bug in a disposable source snapshot.
2. Give Hermes the coding task and invoke the local model.
3. Inspect the patch and run independent verification.
4. Read the ordinary Hermes output.
5. Explore Relay evidence: milestones, recorded calls, accumulated context, and timing.
6. Identify one opportunity for the next experiment.

**Relay records the execution evidence.** The notebook supplies milestone grouping, interpretation, and visualization. Model-request duration includes more than generation time and does not represent GPU utilization.

## Stack

- **Hermes Agent:** v1.0.1, commit `1432f26bd6df5474ce36fb3c77acf4555de283c7`
- **NeMo Relay:** 0.11.0
- **Notebook and Hermes environments:** Python 3.14
- **Independent verifier environment:** Python 3.11
- **Local inference:** Ollama with `qwen3.8:27b`
- **Presentation:** Jupyter and Matplotlib
- **Affected dateutil commit:** `fa3faf36d0c4e1dcd16f133d8c6d63d3a3cf7055`

This uses a historical affected revision, not current dateutil.

## Run it

Requirements: Git, [uv](https://docs.astral.sh/uv/getting-started/installation/), [Ollama](https://ollama.com/download), and sufficient memory and disk for the model. The tested checkpoint is approximately 18 GB.

Commands assume a Unix-like shell, starting in this repository.

```bash
# Notebook environment
uv venv --python 3.14 .venv
uv pip install --python .venv/bin/python jupyterlab ipykernel matplotlib

# Pinned Hermes and Relay environment
mkdir -p .runtime
git clone https://github.com/NousResearch/hermes-agent.git .runtime/hermes
git -C .runtime/hermes checkout 1432f26bd6df5474ce36fb3c77acf4555de283c7
uv sync --project .runtime/hermes --locked --no-dev --python 3.14

# Historical affected source
git clone https://github.com/dateutil/dateutil.git .runtime/dateutil
git -C .runtime/dateutil cat-file -e fa3faf36d0c4e1dcd16f133d8c6d63d3a3cf7055^{commit}

# Separate behavioral-verifier environment
uv venv --python 3.11 .runtime/test
uv pip install --python .runtime/test/bin/python pytest==9.0.1 six==1.17.0

# Download the model
ollama pull qwen3.8:27b

# Ensure Ollama is running, then open Jupyter
.venv/bin/jupyter lab
```

Open [`00_hermes_relay_demo.ipynb`](00_hermes_relay_demo.ipynb).

**To review the demonstration:** read the saved notebook outputs. Opening the notebook does not start inference.

**To make a new attempt:** execute the preparation, configuration, and invocation cells in order, then continue through verification and trace inspection. The invocation has a three-hour limit. Afterward, rerun analysis cells without invoking the agent again.

Each live attempt creates a unique, ignored `.runs/` directory. The agent works on a disposable source copy but can use local tools. Hermes may inherit machine-level Relay policy; check the effective configuration before running.

## Recorded evidence

[`artifacts/dateutil.atof.jsonl`](artifacts/dateutil.atof.jsonl) is a sanitized copy of the recorded Relay export. It preserves event relationships, scope IDs, and timestamps. Personal identifiers, credential fields, and reasoning fields were removed or redacted. The raw local trace is not included.

**Reading the event count:** The export contains **22,413 events**, including **22,111 `llm.chunk` streaming updates**. These are fine-grained pieces of streamed responses—not separate actions or tokens. The run contains **27 model calls and 32 tool calls**. Other events include scope boundaries and telemetry.

The independent verifier lives in [`trusted/oracle.py`](trusted/oracle.py), outside the disposable task workspace. It uses deterministic checks, not an LLM judge.

Trace payloads can contain prompts, code, and tool outputs. Review new exports before sharing them.

## Next experiment

The recorded run encountered missing test dependencies and prepared another environment before continuing. A candidate improvement is to provide a verified test environment before invocation, then measure the change in task completion while preserving correctness.

The current launcher already places the prepared test environment on `PATH`; a new attempt therefore differs from the recorded run in this respect. Any comparison should document that change and account for variation between agent attempts.
