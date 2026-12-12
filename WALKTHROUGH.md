# From agent result to execution evidence

This walkthrough explores one recorded Hermes + Qwen run on [dateutil issue #658](https://github.com/dateutil/dateutil/issues/658). It connects the agent's result to the model and tool activity captured by NeMo Relay. The [notebook](00_hermes_relay_demo.ipynb) contains the interactive workflow; the [ATOF export](artifacts/dateutil.atof.jsonl) contains the recorded events.

## The task

Fix ISO parsing so `2007-04-05T24:00` becomes midnight on April 6, while ordinary midnight stays on April 5. Preserve timezone offsets, handle calendar boundaries, reject nonzero time components after hour 24, and add regression tests.

## The result

Hermes + Qwen produced a patch that passed 149 independent behavioral checks: 120 rollover cases, 24 ordinary-time controls, four invalid-time cases, and one bare-time control. The agent's focused parser tests reported 581 passed, 4 xfailed. A broader suite remained incomplete because `hypothesis` and `freezegun` were missing.

<details>
<summary>What the independent check establishes</summary>

The separate verifier executes predefined behavioral checks against the patched code rather than relying on the agent's final answer. Passing these checks does not establish that the incomplete broader suite would pass.

</details>

## The code fix journey | Relay evidence

Relay exports an Agent Trajectory Observability Format (ATOF) event stream. The notebook pairs recorded scope starts and ends to reconstruct model and tool execution, timing, inputs, and results. The milestones below are the notebook's interpretation of those recorded events.

| Milestone | Recorded evidence | Trace step |
| --- | --- | --- |
| Inspect parser | Read `dateutil/parser/isoparser.py`, including `isoparse`. | 5 |
| Encounter a test-environment problem | `pytest MISSING No module named 'pytest'` | 25 |
| Prepare a test environment | Created an isolated Python environment and installed `pytest` and `six`. | 30 |
| Apply parser fix | Applied a parser patch to carry the rollover and advance the date. | 36 |
| Run focused tests | `581 passed, 4 xfailed, 1 warning` | 50 |
| Attempt broader suite | Collection encountered missing `hypothesis` and `freezegun`. | 56 |

<details>
<summary>Follow the dependency issue through a model–tool cycle</summary>

1. **Step 24:** The model requested a terminal command to run a Python environment probe (tool call ID `call_0kvkcl75`).
2. **Step 25:** The matching tool result reported `pytest MISSING No module named 'pytest'`; it also showed that `dateutil` resolved to a system installation.
3. **Step 26:** The next model request received that result and requested checks for Python 3.11 and `uv` to prepare an isolated test environment.

The shared tool-call ID connects the request to its result; the subsequent model context records the result being supplied back to the model.

</details>

<details>
<summary>How to read the event counts</summary>

This run recorded **27 model calls and 32 tool calls**. One model response can request multiple tools. The export contains 22,413 events, of which 22,111 are streaming `llm.chunk` marks; an event is not necessarily an agent decision, tool call, or token.

A scope represents recorded activity such as a model request or tool call. Its start and end events share a UUID, and its parent UUID identifies its enclosing scope. Request duration includes waiting and transport as well as model processing; it is not GPU utilization.

</details>

## What to improve next

Provide a verified test environment before invocation, then measure whether the dependency detour decreases while correctness is preserved. **No optimization has been measured yet.**

For the full sequence, timing view, and call details, open the [notebook](00_hermes_relay_demo.ipynb) in Jupyter or in Google colab. The [ATOF file](artifacts/dateutil.atof.jsonl) is a sanitized export; its event IDs, relationships, and timestamps are retained.
