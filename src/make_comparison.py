import csv
import matplotlib.pyplot as plt


def load(name):
    with open(f"results/{name}_results.csv") as f:
        return list(csv.DictReader(f))


base, clus = load("baseline"), load("cluster")
clients = [int(r["clients"]) for r in base]
x = range(len(clients))

header = ["clients", "baseline_ops_sec", "cluster_ops_sec", "baseline_avg_ms",
          "cluster_avg_ms", "baseline_p95_ms", "cluster_p95_ms"]
rows = [[b["clients"], b["throughput"], c["throughput"], b["avg_latency"],
         c["avg_latency"], b["p95_latency"], c["p95_latency"]] for b, c in zip(base, clus)]

with open("results/comparison_table.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(rows)

print("".join(f"{h:<18}" for h in header))
for r in rows:
    print("".join(f"{v:<18}" for v in r))

fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.9), dpi=220)
for ax, key, title, unit in [(axes[0], "throughput", "Throughput", "ops/sec"),
                             (axes[1], "p95_latency", "P95 latency", "ms")]:
    series = [(base, "Baseline", "#1F3A5F", "o"), (clus, "Cluster", "#C8661D", "s")]
    values = [[float(r[key]) for r in data] for data, *_ in series]
    for (data, label, color, marker), y in zip(series, values):
        ax.plot(x, y, color=color, marker=marker, lw=2, ms=6, label=label)
        for i, v in enumerate(y):
            is_higher = v >= min(vals[i] for vals in values) and v == max(vals[i] for vals in values)
            ax.annotate(f"{v:.0f}", (i, v), textcoords="offset points", xytext=(0, 8 if is_higher else -14),
                        ha="center", fontsize=8, color=color)
    ax.set_title(title, fontsize=10, fontweight="bold", loc="left")
    ax.set_ylabel(unit)
    ax.set_xticks(list(x))
    ax.set_xticklabels(clients)
    ax.set_xlabel("Concurrent clients")
    ax.margins(y=0.25)
    ax.legend(frameon=False, fontsize=8.5)
    ax.grid(axis="y", color="#DDDDDD")
    ax.spines[["top", "right"]].set_visible(False)

fig.tight_layout(w_pad=2.5)
fig.savefig("results/comparison_chart.png")
print("\nSaved results/comparison_table.csv and results/comparison_chart.png")
