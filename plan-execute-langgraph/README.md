# Plan-and-Execute Agents in Python — with LangGraph & Groq

Runnable companion code for the article **"Plan-and-Execute Agents: Separating Planning from Doing in AI."**

A **plan-and-execute** agent splits work into two phases: first it makes a **plan**
(a list of steps), then it **executes** each step in order — and after each one it can
**replan** based on what it learned. Unlike a ReAct agent that decides its next move one
step at a time, this one thinks through the whole approach up front, which makes it more
organized, cheaper, and easier to follow for multi-step tasks. This repo builds it from
a plain-Python loop up to a real multi-step research agent.

These examples run on **[Groq](https://console.groq.com)** — fast and free to start.

> 📝 Companion article: *(add your Medium link here once published)*

---

## What's inside

| File | Topic | Needs a key? |
|------|-------|:---:|
| [`src/01_basic_planner.py`](src/01_basic_planner.py) | The whole pattern in plain Python | yes |
| [`src/02_structured_planner.py`](src/02_structured_planner.py) | A structured planner (Pydantic `Plan`) | yes |
| [`src/03_executor.py`](src/03_executor.py) | The executor — a tool-using agent per step | yes |
| [`src/04_langgraph_plan_execute.py`](src/04_langgraph_plan_execute.py) | The full plan → execute → replan graph | yes |
| [`src/05_state_progress.py`](src/05_state_progress.py) | Tracking plan + progress | **no** |
| [`src/06_dynamic_replanning.py`](src/06_dynamic_replanning.py) | Changing the plan mid-run | **no** |
| [`src/07_failure_recovery.py`](src/07_failure_recovery.py) | Retries + recover-and-continue | **no** |
| [`src/08_research_agent.py`](src/08_research_agent.py) | A **real** multi-step research agent | yes |
| [`src/09_dependencies_priorities.py`](src/09_dependencies_priorities.py) | Task dependencies + priorities | **no** |
| [`src/10_evaluate.py`](src/10_evaluate.py) | Plan quality + execution rate | **no** |
| [`src/llm.py`](src/llm.py) | Groq model setup (swap providers here) | — |
| [`src/schemas.py`](src/schemas.py) | `Plan` + `Replan` Pydantic schemas | — |

Five examples (05, 06, 07, 09, 10) run with **no API key** — start there to see the
mechanics instantly.

---

## Quickstart

You'll need **Python 3.10+** and a free **Groq API key** ([get one here](https://console.groq.com/keys)).

```bash
git clone https://github.com/<your-username>/plan-execute-langgraph.git
cd plan-execute-langgraph

python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env             # then paste your Groq key
```

Run the no-key examples first, then the rest:

```bash
python src/05_state_progress.py        # no key — watch progress advance
python src/06_dynamic_replanning.py    # no key — the plan changes mid-run
python src/08_research_agent.py        # needs key — the full agent
```

---

## A note on Groq models

Groq occasionally retires older models. If you hit a "model decommissioned" error, open
[Groq's model list](https://console.groq.com/docs/models) and set a current one in
`src/llm.py` (the `MODEL` line). The default is `groq:llama-3.3-70b-versatile`.

### Prefer OpenAI or Claude?

Change one line in `src/llm.py`:

```python
MODEL = "openai:gpt-4o-mini"          # pip install langchain-openai
# MODEL = "anthropic:claude-haiku-4-5"  # pip install langchain-anthropic
```

…and set the matching key in `.env`.

---

## The core idea in one picture

```
  goal ─► PLANNER ─► [step 1, step 2, step 3]
                           │
                           ▼
                        EXECUTE step ──► REPLAN ──► done?  ──yes──► answer
                           ▲                          │
                           └────────── no ────────────┘  (do the next step)
```

- The **planner** maps out all the steps before any work starts.
- The **executor** carries out one step at a time.
- The **replanner** updates the plan after each step — the adaptive part.
- The loop ends when the goal is met, the plan is empty, or a step cap is hit.

---

## License

[MIT](LICENSE) — free to use, learn from, and build on.
