"""Строит пример графика для раздела 4 (figures/example-plot.pdf).

Запуск: python3 figures/make_example_plot.py
Нужен пакет matplotlib. Данные условные и совпадают с таблицей 4.1.
Графики для пояснительной записки сохраняются в векторном формате (PDF),
шрифт и кегль подписей согласуются с основным текстом.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

USERS = [10, 50, 100, 200, 400]
MEAN_MS = [42, 48, 61, 95, 180]
P95_MS = [70, 85, 120, 210, 420]

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"],
    "font.size": 12,
    "pdf.fonttype": 42,
})

fig, ax = plt.subplots(figsize=(6.0, 3.4))
ax.plot(USERS, MEAN_MS, marker="o", color="black", label="среднее")
ax.plot(USERS, P95_MS, marker="s", color="black", linestyle="--",
        label="95-й процентиль")
ax.set_xlabel("Число пользователей")
ax.set_ylabel("Время отклика, мс")
ax.set_xlim(0, 420)
ax.set_ylim(0, 450)
ax.grid(True, linewidth=0.4, color="0.8")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(Path(__file__).with_name("example-plot.pdf"))
