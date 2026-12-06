"""
Regenerate the project's data-driven charts and GIFs.
Run from the repository root: python src/generate_visuals.py
Requires: pandas, matplotlib, pillow.
"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

ROOT = Path(__file__).resolve().parents[1]
DATA = pd.read_csv(ROOT / "data" / "helpdesk_tickets.csv")
OUT, ASSETS = ROOT / "outputs", ROOT / "assets"
OUT.mkdir(exist_ok=True)
ASSETS.mkdir(exist_ok=True)

# Consistent, restrained palette: navy, teal, muted amber and muted red.
NAVY, TEAL = "#243B53", "#2C7A7B"
AMBER, RED, SLATE = "#D69E36", "#B85C5C", "#627D98"
LIGHT = "#E8EEF3"
PALETTE = {"Account": NAVY, "Network": TEAL, "Software": AMBER}

plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white",
    "axes.edgecolor": "#BCCCDC", "axes.labelcolor": NAVY,
    "text.color": NAVY, "xtick.color": SLATE, "ytick.color": SLATE,
    "axes.titleweight": "semibold", "axes.titlesize": 13,
    "grid.color": LIGHT, "grid.linewidth": 0.8,
    "font.family": "DejaVu Sans", "legend.frameon": False,
})

wait = DATA["WaitMinutes"].astype(float)
daily = DATA.groupby("Day")["WaitMinutes"].mean()
means = DATA.groupby("RequestType")["WaitMinutes"].mean().reindex(
    ["Account", "Network", "Software"])
critical = (DATA.assign(Critical=DATA.WaitMinutes > 25)
            .groupby("RequestType")["Critical"].mean()
            .reindex(means.index) * 100)

# GIF 1: actual waiting-time records build the histogram progressively.
fig, ax = plt.subplots(figsize=(9, 5))
def update_hist(frame):
    ax.clear()
    observed = wait.iloc[:frame + 1]
    ax.hist(observed, bins=range(0, 56, 3), color=TEAL, edgecolor="white")
    ax.axvline(observed.mean(), color=NAVY, linestyle="--", linewidth=2,
               label=f"Running mean: {observed.mean():.2f} min")
    ax.axvline(15, color=AMBER, linestyle=":", label="15-min threshold")
    ax.axvline(25, color=RED, linestyle=":", label="25-min threshold")
    ax.set(xlim=(0, 55), ylim=(0, 45), xlabel="Waiting time (minutes)",
           ylabel="Tickets observed",
           title=f"Waiting-time distribution | {frame + 1} of {len(wait)} tickets")
    ax.grid(axis="y"); ax.set_axisbelow(True); ax.legend()
FuncAnimation(fig, update_hist, frames=range(0, len(wait), 4)).save(
    ASSETS / "waiting_distribution_build.gif", writer=PillowWriter(fps=8))
plt.close(fig)

# GIF 2: actual daily means appear in operating-day order.
fig, ax = plt.subplots(figsize=(9, 5))
days, values = daily.index.to_numpy(), daily.values
def update_daily(frame):
    ax.clear()
    end = frame + 1
    ax.plot(days[:end], values[:end], color=TEAL, marker="o", linewidth=2.2)
    ax.axhline(15, color=AMBER, linestyle="--", label="15-min threshold")
    ax.axhline(wait.mean(), color=NAVY, linestyle=":", label=f"Overall mean: {wait.mean():.2f}")
    ax.set(xlim=(1, 20), ylim=(0, 28), xticks=range(1, 21),
           xlabel="Operating day", ylabel="Mean waiting time (minutes)",
           title=f"Daily average waiting time | {end} of 20 days")
    ax.grid(); ax.set_axisbelow(True); ax.legend()
FuncAnimation(fig, update_daily, frames=range(len(days))).save(
    ASSETS / "daily_wait_trend.gif", writer=PillowWriter(fps=2))
plt.close(fig)

# GIF 3: category mean waits and critical-wait shares are revealed.
fig, ax = plt.subplots(figsize=(8, 5))
def update_category(frame):
    ax.clear()
    visible = means.iloc[:frame + 1]
    bars = ax.bar(visible.index, visible.values,
                  color=[PALETTE[c] for c in visible.index], width=0.58)
    ax.axhline(15, color=AMBER, linestyle="--", label="15-min threshold")
    for bar, value, category in zip(bars, visible.values, visible.index):
        ax.text(bar.get_x() + bar.get_width()/2, value + 0.35,
                f"{value:.2f} min", ha="center", fontweight="semibold")
        ax.text(bar.get_x() + bar.get_width()/2, 1.0,
                f"Critical: {critical[category]:.0f}%", ha="center",
                fontsize=9, color="white", fontweight="semibold")
    ax.set(ylim=(0, 27), xlabel="Request category",
           ylabel="Mean waiting time (minutes)",
           title=f"Category comparison | {frame + 1} of 3 categories")
    ax.grid(axis="y"); ax.set_axisbelow(True); ax.legend()
FuncAnimation(fig, update_category, frames=range(3)).save(
    ASSETS / "category_wait_comparison.gif", writer=PillowWriter(fps=1))
plt.close(fig)

# Static plots use the same palette as the animations.
fig, ax = plt.subplots(figsize=(9, 5))
ax.hist(wait, bins=range(0, 56, 3), color=TEAL, edgecolor="white")
ax.axvline(wait.mean(), color=NAVY, linestyle="--", label=f"Mean: {wait.mean():.2f}")
ax.axvline(15, color=AMBER, linestyle=":", label="15-min threshold")
ax.axvline(25, color=RED, linestyle=":", label="25-min threshold")
ax.set(xlabel="Waiting time (minutes)", ylabel="Number of tickets",
       title="Distribution of ticket waiting times")
ax.grid(axis="y"); ax.set_axisbelow(True); ax.legend()
fig.tight_layout(); fig.savefig(OUT / "waiting_time_distribution.png", dpi=200)
plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(means.index, means.values,
              color=[PALETTE[c] for c in means.index], width=0.58)
ax.axhline(15, color=AMBER, linestyle="--", label="15-min threshold")
for bar, value in zip(bars, means.values):
    ax.text(bar.get_x()+bar.get_width()/2, value+0.35, f"{value:.2f}",
            ha="center", fontweight="semibold")
ax.set(xlabel="Request category", ylabel="Mean waiting time (minutes)",
       title="Average waiting time by request category")
ax.grid(axis="y"); ax.set_axisbelow(True); ax.legend()
fig.tight_layout(); fig.savefig(OUT / "mean_wait_by_category.png", dpi=200)
plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(daily.index, daily.values, color=TEAL, marker="o", linewidth=2.2)
ax.axhline(15, color=AMBER, linestyle="--", label="15-min threshold")
ax.axhline(wait.mean(), color=NAVY, linestyle=":", label=f"Overall mean: {wait.mean():.2f}")
ax.set(xticks=range(1, 21), xlabel="Operating day",
       ylabel="Mean waiting time (minutes)", title="Daily average waiting time")
ax.grid(); ax.set_axisbelow(True); ax.legend()
fig.tight_layout(); fig.savefig(OUT / "daily_mean_wait.png", dpi=200)
plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 5))
for category, group in DATA.groupby("RequestType"):
    ax.scatter(group.ServiceMinutes, group.WaitMinutes, s=42, alpha=0.8,
               color=PALETTE[category], label=category,
               edgecolors="white", linewidths=0.5)
ax.set(xlabel="Service time (minutes)", ylabel="Waiting time (minutes)",
       title=f"Waiting time versus service time (r = {DATA.ServiceMinutes.corr(wait):.3f})")
ax.grid(); ax.set_axisbelow(True); ax.legend()
fig.tight_layout(); fig.savefig(OUT / "wait_vs_service.png", dpi=200)
plt.close(fig)
