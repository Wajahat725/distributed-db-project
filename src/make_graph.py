import csv
import matplotlib.pyplot as plt

with open("results/baseline_results.csv") as f:
    rows = list(csv.DictReader(f))

clients = [int(r["clients"]) for r in rows]
thr = [float(r["throughput"]) for r in rows]
avg = [float(r["avg_latency"]) for r in rows]
p95 = [float(r["p95_latency"]) for r in rows]
x = range(len(rows))

fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 2.9), dpi=220)

a.plot(x, thr, color="#1F3A5F", marker="o", lw=2, ms=6)
for i, v in enumerate(thr):
    a.annotate(f"{v:.1f}", (i, v), textcoords="offset points",
               xytext=(14 if i == 0 else 0, 4 if i == 0 else 8), ha="center", fontsize=8.5)
a.set_title("Throughput", fontsize=10, fontweight="bold", loc="left")
a.set_ylabel("ops/sec")
a.set_ylim(0, max(thr) * 1.2)

b.plot(x, avg, color="#1F3A5F", marker="o", lw=2, ms=6, label="Average")
b.plot(x, p95, color="#C8661D", marker="s", lw=2, ms=5.5, label="P95")
for i in x:
    b.annotate(f"{avg[i]:.0f}", (i, avg[i]), textcoords="offset points", xytext=(0, -13), ha="center", fontsize=8)
    b.annotate(f"{p95[i]:.0f}", (i, p95[i]), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8)
b.set_title("Latency", fontsize=10, fontweight="bold", loc="left")
b.set_ylabel("ms")
b.set_ylim(-45, max(p95) * 1.16)
b.legend(frameon=False, loc="upper left")

for ax in (a, b):
    ax.set_xticks(x)
    ax.set_xticklabels(clients)
    ax.set_xlabel("Concurrent clients")
    ax.grid(axis="y", color="#DDDDDD")
    ax.spines[["top", "right"]].set_visible(False)

fig.tight_layout(w_pad=2.5)
fig.savefig("results/baseline_chart.png")