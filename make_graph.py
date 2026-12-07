import matplotlib.pyplot as plt

clients = [1, 4, 8, 16]
throughput = [20.79, 61.33, 61.76, 59.32]

plt.figure(figsize=(10, 6), dpi=150)

plt.plot(clients, throughput, marker='o', color='#2E86C1', linewidth=3, markersize=10, markerfacecolor='#E74C3C')

plt.title('Baseline Throughput vs. Concurrent Clients', fontsize=16, fontweight='bold', pad=15)
plt.xlabel('Number of Concurrent Clients', fontsize=12)
plt.ylabel('Throughput (ops/sec)', fontsize=12)

plt.xticks(clients)

plt.grid(True, linestyle='--', alpha=0.7)

for i, txt in enumerate(throughput):
    plt.annotate(f"{txt} ops/sec", (clients[i], throughput[i]), 
                 textcoords="offset points", xytext=(0,12), ha='center', fontsize=10, fontweight='bold', color='#2C3E50')


plt.tight_layout()
plt.savefig('Baseline_Graph_Updated.png', dpi=300, bbox_inches='tight')
print("Graph saved as 'Baseline_Graph_Updated.png'")