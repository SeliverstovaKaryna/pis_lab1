from pathlib import Path

import matplotlib.pyplot as plt


tasks = [
    ("A", "Постановка задачі",        2, []),
    ("B", "Аналіз вимог",             3, ["A"]),
    ("C", "Проєктування архітектури", 4, ["B"]),
    ("D", "Проєктування UI",          3, ["B"]),
    ("E", "Реалізація бекенду",       6, ["C"]),
    ("F", "Реалізація фронтенду",     5, ["C", "D"]),
    ("G", "Написання тестів",         2, ["D"]),
    ("H", "Інтеграція",               3, ["E", "F"]),
    ("I", "Тестування",               4, ["G", "H"]),
    ("J", "Рев'ю та здача",           2, ["I"]),
]

by_id = {t[0]: t for t in tasks}


ES, EF = {}, {}
for tid, name, dur, preds in tasks:
    es = max((EF[p] for p in preds), default=0)
    ES[tid] = es
    EF[tid] = es + dur


project_end = max(EF.values())
successors = {t[0]: [] for t in tasks}
for tid, _, _, preds in tasks:
    for p in preds:
        successors[p].append(tid)

LF, LS = {}, {}
for tid, name, dur, preds in reversed(tasks):
    lf = min((LS[s] for s in successors[tid]), default=project_end)
    LF[tid] = lf
    LS[tid] = lf - dur

slack = {tid: LS[tid] - ES[tid] for tid in by_id}
critical = [tid for tid in by_id if slack[tid] == 0]


fig, ax = plt.subplots(figsize=(12, 6))

y_positions = {tid: i for i, tid in enumerate(by_id)}

for tid, name, dur, preds in tasks:
    y = y_positions[tid]
    ax.barh(y, dur, left=ES[tid], height=0.5, color="#d9534f",
            edgecolor="black", linewidth=0.7)
    ax.text(ES[tid] + dur / 2, y, f"{dur}",
            ha="center", va="center", color="white",
            fontsize=9, fontweight="bold")

labels = [f"{t[0]}. {t[1]}" for t in tasks]
ax.set_yticks(range(len(tasks)))
ax.set_yticklabels(labels)
ax.invert_yaxis()

ax.set_xlabel("Час, днів")
ax.set_title("Діаграма Ганта: життєвий цикл задачі")
ax.grid(axis="x", linestyle="--", alpha=0.5)
ax.set_xlim(0, project_end + 1)

fig.tight_layout()

out = Path(__file__).parent / "ganta_task_lifecycle_parallel.png"
fig.savefig(out, dpi=180, bbox_inches="tight")

print("Критичний шлях:", " → ".join(critical))
print("Тривалість проєкту:", project_end, "днів")
print("Збережено:", out)