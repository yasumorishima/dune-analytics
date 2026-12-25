"""Draw images/jpyc-issuance.png from data/jpyc_monthly.csv.

Usage: python scripts/make_chart.py   (needs matplotlib)
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
CHAINS = {"Polygon": "#7b3fe4", "Ethereum": "#6f9be8", "Avalanche": "#d9443f"}

with open(ROOT / "data" / "jpyc_monthly.csv", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
months = sorted({r["年月"] for r in rows})
# 億円 (100 million yen) -> billion yen
issued = {(r["年月"], r["チェーン"]): float(r["累積発行額 (億円)"]) / 10 for r in rows}
assert {c for _, c in issued} == set(CHAINS), "unknown chain in the CSV"

# The CSV has the exact total on one row per month; summing the rounded chains drifts
whole = {r["年月"]: float(r["全体累積発行額 (億円)"]) / 10 for r in rows if r["全体累積発行額 (億円)"]}
total = [whole[m] for m in months]
assert all(abs(whole[m] - sum(issued[m, c] for c in CHAINS)) < 0.003 for m in months)
share = issued[months[-1], "Polygon"] / total[-1]

fig, ax = plt.subplots(figsize=(11, 6.2))
base = [0.0] * len(months)
for chain, color in CHAINS.items():
    values = [issued[m, chain] for m in months]
    ax.bar(months, values, bottom=base, color=color, width=0.68, label=chain)
    base = [b + v for b, v in zip(base, values)]
for x, t in enumerate(total):
    ax.text(x, t + 0.05, f"{t:.2f}" if t >= 0.1 else f"{t:.3f}", ha="center", fontsize=12)

ax.set_title(f"JPYC issued so far: ¥{total[-1]:.1f} billion, {share:.0%} of it on Polygon",
             fontsize=18, loc="left", pad=16)
ax.set_ylabel("Cumulative issuance (¥ billion)", fontsize=14)
ax.tick_params(labelsize=12)
ax.set_ylim(0, max(total) * 1.12)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(fontsize=13, frameon=False, loc="upper left", reverse=True)
fig.tight_layout()
fig.savefig(ROOT / "images" / "jpyc-issuance.png", dpi=110)
print(months[0], months[-1], f"{total[-1]:.3f}", f"{share:.3f}")
