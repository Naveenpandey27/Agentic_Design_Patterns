# Reflection Agents in Python — with LangGraph & Groq

Runnable companion code for the article **"Reflection Agents: Teaching AI to Critique and Improve Its Own Work."**

A **reflection agent** doesn't just answer once and stop. It writes a draft, *criticizes
its own work*, and rewrites it — looping until the result is actually good. It's the
closest thing agents have to "proofreading before hitting send," and it's a simple
pattern that noticeably lifts output quality. This repo builds it from a plain-Python
loop up to a self-improving writer, using the **generator → critic → refiner** loop.

These examples run on **[Groq](https://console.groq.com)** — it's fast and free to start,
which suits reflection loops that call the model several times per task.

> 📝 Companion article: *(add your Medium link here once published)*

---

## What's inside

| File | Topic | Needs a key? |
|------|-------|:---:|
| [`src/01_basic_reflection.py`](src/01_basic_reflection.py) | The whole loop in plain Python | yes |
| [`src/02_critic_design.py`](src/02_critic_design.py) | Designing the critic (structured `Critique`) | yes |
| [`src/03_langgraph_reflection.py`](src/03_langgraph_reflection.py) | The reflection loop as a LangGraph graph | yes |
| [`src/04_state_iterations.py`](src/04_state_iterations.py) | State across iterations (+ score history) | **no** |
| [`src/05_iterative_refinement.py`](src/05_iterative_refinement.py) | Feeding the critic's issues back in | yes |
| [`src/06_quality_scores.py`](src/06_quality_scores.py) | Scoring on weighted criteria | **no** |
| [`src/07_stopping_conditions.py`](src/07_stopping_conditions.py) | When to stop (3 conditions) | **no** |
| [`src/08_real_reflection_agent.py`](src/08_real_reflection_agent.py) | A **real** self-improving writer | yes |
| [`src/09_failed_reflections.py`](src/09_failed_reflections.py) | Infinite loops, oscillation, keeping the best | **no** |
| [`src/10_evaluate.py`](src/10_evaluate.py) | Measuring lift vs. cost | **no** |
| [`src/llm.py`](src/llm.py) | Groq model setup (swap providers here) | — |
| [`src/schemas.py`](src/schemas.py) | The `Critique` Pydantic schema | — |

Five examples (04, 06, 07, 09, 10) run with **no API key** — start there to see the
loop mechanics instantly.

---

## Quickstart

You'll need **Python 3.10+** and a free **Groq API key** ([get one here](https://console.groq.com/keys)).

```bash
git clone https://github.com/<your-username>/reflection-agents-langgraph.git
cd reflection-agents-langgraph

python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env             # then paste your Groq key
```

Run the no-key examples first, then the rest:

```bash
python src/07_stopping_conditions.py   # no key — when to stop
python src/09_failed_reflections.py    # no key — avoiding infinite loops
python src/08_real_reflection_agent.py # needs key — the full agent
```

---

## A note on Groq models

Groq occasionally retires older models. If you hit a "model decommissioned" error, open
[Groq's model list](https://console.groq.com/docs/models) and set a current one in
`src/llm.py` (the `MODEL` line). The default is `groq:llama-3.3-70b-versatile`.

### Prefer OpenAI or Claude?

Everything routes through `src/llm.py`. Change one line:

```python
MODEL = "openai:gpt-4o-mini"          # pip install langchain-openai
# MODEL = "anthropic:claude-haiku-4-5"  # pip install langchain-anthropic
```

…and set the matching key in `.env`.

---

## The core idea in one picture

```
  task ─► GENERATOR ─► draft ─► CRITIC ─► good enough? ──yes──► done
                          ▲                   │
                          └──── REFINER ◄──────┘  no: fix the issues, try again
```

- The **generator** writes a first draft.
- The **critic** scores it and lists specific problems.
- The **refiner** rewrites, fixing those exact problems.
- The loop stops when the draft passes, the round cap is hit, or it stops improving.

---

## License

[MIT](LICENSE) — free to use, learn from, and build on.
