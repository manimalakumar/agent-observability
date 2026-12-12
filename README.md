# See an agent's work with Hermes and NeMo Relay

An agent's answer tells you what it claims; execution evidence shows what happened so that agent can be optimized. This hands-on notebook follows a local coding agent through a real [dateutil midnight-rollover bug](https://github.com/dateutil/dateutil/issues/658), then uses NeMo Relay's ATOF events to connect the request, model and tool calls, the patch, and independent verification. Finally through the trace, you find out where the application has been inefficient.

**Learn to:**

- Run a coding task with Hermes agents and a local Ollama model.
- Pair ATOF scope start/end events and follow their parent relationships.
- Inspect model requests, tool calls, results, and timing without confusing request duration with GPU/system utilization.
- Most importantly, know how to understand where agent can be improved.

The notebook includes outputs from one recorded run: 27 model calls, 32 tool calls, and 149 passing independent checks. Its broader test suite could not complete because optional test dependencies were missing. Agent behavior varies; a new run may produce a different result.

## Stack

Hermes Agent **v1.0.1** (commit `1432f26bd6df5474ce36fb3c77acf4555de283c7`), NeMo Relay **0.11.0**, Python **3.14**, Ollama, `qwen3.8:27b`, Jupyter, and Matplotlib. The disposable dateutil source starts at commit `fa3faf36d0c4e1dcd16f133d8c6d63d3a3cf7055`.

## Run it

Requirements: Git, [uv](https://docs.astral.sh/uv/getting-started/installation/), [Ollama](https://ollama.com/download), and sufficient local memory and disk for the model (the tested checkpoint is about 18 GB). Commands below assume a Unix-like shell and start in this repository.

```bash
# Notebook environment
uv venv --python 3.14 .venv
uv pip install --python .venv/bin/python jupyterlab ipykernel matplotlib

# Pinned Hermes and Relay environment
mkdir -p .runtime
git clone https://github.com/NousResearch/hermes-agent.git .runtime/hermes
git -C .runtime/hermes checkout 1432f26bd6df5474ce36fb3c77acf4555de283c7
uv sync --project .runtime/hermes --locked --no-dev --python 3.14

# Pinned affected source and separate behavioral-verifier environment
git clone https://github.com/dateutil/dateutil.git .runtime/dateutil
git -C .runtime/dateutil cat-file -e fa3faf36d0c4e1dcd16f133d8c6d63d3a3cf7055^{commit}
uv venv --python 3.11 .runtime/test
uv pip install --python .runtime/test/bin/python pytest==9.0.1 six==1.17.0

# Install the model, start Ollama if it is not already running, then open Jupyter.
ollama pull qwen3.8:27b
.venv/bin/jupyter lab
```

Open `00_hermes_relay_demo.ipynb`. Run the preparation and configuration cells, then the invocation cell to start a **new** agent attempt. It can take up to three hours. After an invocation, rerun the result or trace cells without invoking the agent again. Opening the notebook does not start inference.

The agent operates on a fresh disposable source copy but can use local tools. Run it in an environment appropriate for that access. Hermes may also inherit machine-level Relay policy; inspect your local configuration before running. Each live run writes to an ignored `.runs/` directory. Trace payloads can contain prompts, code, and tool outputs; review them before sharing.

## Recorded evidence

[`artifacts/dateutil.atof.jsonl`](artifacts/dateutil.atof.jsonl) is a sanitized copy of the recorded Relay export. It retains the recorded events, scope IDs, relationships, and timestamps; personal identifiers, credential fields, and reasoning fields were removed or redacted for sharing. The notebook's saved outputs are from the same run. The raw local trace is not included.

The independent verifier in `trusted/oracle.py` covers rollover cases, ordinary-time controls, invalid-time cases, and bare-time control. The verifier runs outside the disposable task workspace.
