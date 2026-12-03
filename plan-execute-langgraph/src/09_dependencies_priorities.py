"""
Example 9 — Task dependencies and execution priorities (runs offline, no API key).

Real plans aren't always a straight line. Some steps depend on others ("analyze" needs
"gather" done first), and some are more urgent than others. This demo orders steps by
their dependencies (a topological sort) and breaks ties by priority — so the agent runs
things in a valid, sensible order instead of blindly top to bottom.

Run:
    python src/09_dependencies_priorities.py
"""
from dataclasses import dataclass, field


@dataclass
class Task:
    name: str
    depends_on: list = field(default_factory=list)
    priority: int = 1   # higher runs first among ready tasks


TASKS = [
    Task("gather sales data", priority=2),
    Task("gather cost data", priority=1),
    Task("analyze margins", depends_on=["gather sales data", "gather cost data"], priority=3),
    Task("write report", depends_on=["analyze margins"], priority=1),
    Task("make charts", depends_on=["analyze margins"], priority=2),
]


def schedule(tasks: list) -> list:
    """Return a valid execution order: dependencies first, priority breaks ties."""
    by_name = {t.name: t for t in tasks}
    done, order = set(), []
    while len(done) < len(tasks):
        # tasks whose dependencies are all satisfied are 'ready'
        ready = [t for t in tasks
                 if t.name not in done and all(d in done for d in t.depends_on)]
        if not ready:
            raise ValueError("circular dependency!")
        ready.sort(key=lambda t: -t.priority)   # highest priority first
        nxt = ready[0]
        order.append(nxt.name)
        done.add(nxt.name)
    return order


if __name__ == "__main__":
    print("\nTasks with dependencies and priorities:")
    for t in TASKS:
        dep = f" (needs: {', '.join(t.depends_on)})" if t.depends_on else ""
        print(f"  - {t.name}  [priority {t.priority}]{dep}")

    print("\nValid execution order:")
    for i, name in enumerate(schedule(TASKS), 1):
        print(f"  {i}. {name}")
    print("\nDependencies decide WHAT can run; priority decides WHICH ready task runs first.")
