"""
Generate data-driven charts and GIFs from data/helpdesk_tickets.csv.
Run from the repository root: python src/generate_visuals.py
Requires: pandas, matplotlib, pillow.
"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

ROOT = Path(__file__).resolve().parents[1]
DATA = pd.read_csv(ROOT / "data" / "helpdesk_tickets.csv")
OUT = ROOT / "outputs"
ASSETS = ROOT / "assets"
OUT.mkdir(exist_ok=True)
ASSETS.mkdir(exist_ok=True)

wait = DATA["WaitMinutes"]
daily = DATA.groupby("Day")["WaitMinutes"].mean()
means = DATA.groupby("RequestType")["WaitMinutes"].mean().reindex(
    ["Account", "Network", "Software"]
)

# Histogram animation: actual records are progressively added.
fig, ax = plt.subplots(figsize=(9, 5))
bins = range(0, 56, 3)

def update_hist(frame):
    ax.clear()
    values = wait.iloc[:frame + 1]
    ax.hist(values, bins=bins, edgecolor="black")
    ax.axvline(15, linestyle="--", label="15 min: on-time boundary")
    ax.axvline(25, linestyle=":", label=">25 min: critical")
    ax.axvline(values.mean(), linestyle="-.", label=f"Running mean: {values.mean():.2f}")
    ax.set(xlim=(0, 55), xlabel="Waiting time (minutes)",
           ylabel="Tickets observed so far",
           title=f"Observed waiting-time distribution — {frame + 1}/{len(wait)} tickets")
    ax.legend()
    ax.grid(axis="y", alpha=0.2)

FuncAnimation(fig, update_hist, frames=range(0, len(wait), 4)).save(
    ASSETS / "waiting_distribution_build.gif", writer=PillowWriter(fps=8))
plt.close(fig)

# Daily trend animation: one actual operating-day mean appears at a time.
fig, ax = plt.subplots(figsize=(9, 5))
days, values = daily.index.to_numpy(), daily.values

def update_daily(frame):
    ax.clear()
    end = frame + 1
    ax.plot(days[:end], values[:end], marker="o", linewidth=2)
    ax.axhline(15, linestyle="--", label="15-minute on-time limit")
    ax.axhline(wait.mean(), linestyle=":", label=f"Overall mean: {wait.mean():.2f}")
    ax.set(xlim=(1, 20), ylim=(0, 28), xticks=range(1, 21),
           xlabel="Operating day", ylabel="Mean waiting time (minutes)",
           title=f"Daily waiting-time trend — {end}/20 days revealed")
    ax.legend()
    ax.grid(alpha=0.25)

FuncAnimation(fig, update_daily, frames=range(len(days))).save(
    ASSETS / "daily_wait_trend.gif", writer=PillowWriter(fps=2))
plt.close(fig)


# Category animation: actual category means are revealed in sequence.
category_means = DATA.groupby("RequestType")["WaitMinutes"].mean().reindex(
    ["Account", "Network", "Software"]
)
category_critical = (
    DATA.assign(IsCritical=DATA["WaitMinutes"] > 25)
    .groupby("RequestType")["IsCritical"].mean()
    .reindex(["Account", "Network", "Software"]) * 100
)
fig, ax = plt.subplots(figsize=(8, 5))

def update_category(frame):
    ax.clear()
    visible = category_means.iloc[:frame + 1]
    bars = ax.bar(visible.index, visible.values, edgecolor="black")
    ax.axhline(15, linestyle="--", label="15-minute on-time limit")
    for bar, value in zip(bars, visible.values):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 0.3,
                f"{value:.2f} min", ha="center")
    ax.set(ylim=(0, 27), ylabel="Mean waiting time (minutes)",
           title=f"Category comparison — {frame + 1}/3 categories revealed")
    if frame == 2:
        for position, category in enumerate(category_means.index):
            ax.text(position, 1.0,
                    f"Critical: {category_critical.loc[category]:.0f}%",
                    ha="center", fontsize=9)
    ax.legend()
    ax.grid(axis="y", alpha=0.2)

FuncAnimation(fig, update_category, frames=range(3)).save(
    ASSETS / "category_wait_comparison.gif", writer=PillowWriter(fps=1))
plt.close(fig)

# Static plots.
fig, ax = plt.subplots(figsize=(9, 5))
ax.hist(wait, bins=range(0, 56, 3), edgecolor="black")
ax.axvline(wait.mean(), linestyle="--", label=f"Mean = {wait.mean():.2f}")
ax.axvline(15, linestyle=":", label="15-minute limit")
ax.axvline(25, linestyle=":", label="25-minute boundary")
ax.set(xlabel="Waiting time (minutes)", ylabel="Number of tickets",
       title="Observed waiting-time distribution")
ax.legend()
fig.tight_layout()
fig.savefig(OUT / "waiting_time_distribution.png", dpi=180)
plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(means.index, means.values, edgecolor="black")
ax.axhline(15, linestyle="--", label="15-minute limit")
ax.set(xlabel="Request type", ylabel="Mean waiting time (minutes)",
       title="Mean waiting time by request category")
ax.legend()
fig.tight_layout()
fig.savefig(OUT / "mean_wait_by_category.png", dpi=180)
plt.close(fig)
