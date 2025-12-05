import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as mticker

# Example data: number of shards and corresponding performance metrics
shards = ['', 's=2', 
          's=4', 's=8']
# Example: Transaction confirmation latency (in seconds)
tps = [63.77, 79.79, 160.77, 226.86]
latencies = [7999.23, 4461.43, 3267.52, 1911.86]

plt.figure(figsize=(5, 5))
# Create a bar plot
bars = plt.bar(shards, tps, color=['lightcoral', 'cornflowerblue', 'cornflowerblue', 'cornflowerblue'], edgecolor='black', width=0.5, alpha=0.7)

plt.ylabel("Average TPS (Tx/s)")
plt.grid(color='gray', which='both', linewidth=0.09)

ref_patch = mpatches.Patch(color='lightcoral', label='Non-Sharded [37-39]')
our_patch = mpatches.Patch(color='cornflowerblue', label='Our Scheme')
plt.legend(handles=[ref_patch, our_patch])

import numpy as np
import matplotlib.pyplot as plt

# 1) Define your categories and data
labels = ['s=2', 's=4', 's=8']
singh_tps      = [24.98, 49.96, 99.92]      # Singh et al. [33]
our_scheme_tps = [79.79, 160.77, 226.86]    # your scheme

# 1) choose bar width and compute group spacing
width = 0.25
x = np.arange(len(labels))  # the label locations

fig, ax = plt.subplots(figsize=(7,5))

# 2) Draw each series offset from the center of each group
ax.bar(x - width/2, singh_tps, width, label='Sharded Scheme [33]', color='mediumpurple', alpha=0.7, edgecolor='black')
ax.bar(x + width/2, our_scheme_tps, width, label='Our Scheme', color='cornflowerblue', hatch='\\', alpha=0.7, edgecolor='black')

# 3) Tidy up
ax.set_ylabel('Average TPS (Tx/s)')
ax.set_xticks(x)
ax.set_xticklabels(labels)
plt.grid(color='gray', which='both', linewidth=0.09)
ax.legend()

plt.tight_layout()
plt.savefig('Sharded.png', dpi=300)


# # --- Plot 2: Average TPS ---
# plt.figure(figsize=(5, 5))
# # Plot the linear blockchain (s=1) as a highlighted red marker.
# bars = plt.bar(shards, latencies, color=['darkorange', 'cornflowerblue', 'cornflowerblue', 'cornflowerblue'], edgecolor='black', width=0.5, alpha=0.7)
# plt.ylim(1000, 8100)

# # Format y-axis tick labels in scientific notation (e.g., 1.0e3, 2.0e3, etc.)

# plt.ylabel("Transaction Confirmation Latency (ms)")
# plt.grid(color='gray', which='both', linewidth=0.09)
# ref_patch = mpatches.Patch(color='darkorange', label='[14, 15, 16]')
# our_patch = mpatches.Patch(color='cornflowerblue', label='Our Scheme')
# plt.legend(handles=[ref_patch, our_patch])
# plt.tight_layout()
# plt.savefig('Transaction Confirmation Latency.png', dpi=300)

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# Data
shards = ['', 's=2', 's=4', 's=8']
x = np.arange(len(shards))

tps = [63.77, 79.79, 160.77, 226.86]
latencies = [7.52984, 4.151, 3.69452, 3.07945]

# Create combined bar plot
fig, ax1 = plt.subplots(figsize=(5, 5))

tps_bars = ax1.bar(x, tps, label='TPS (Tx/s)', edgecolor='black', color=['silver', 'cornflowerblue', 'cornflowerblue', 'cornflowerblue'], hatch=['', '\\', '\\', '\\'],width=0.5, alpha=0.7)
ax1.set_ylabel('Average TPS (Tx/s)')
ax1.tick_params(axis='y')
ax1.set_xticks(x)
ax1.set_xticklabels(shards)
ax1.grid(color='gray', which='both', linewidth=0.09)

# # Secondary axis for latency line
# ax2 = ax1.twinx()
# lat_line = ax2.plot(x, latencies, marker='o', color='mediumpurple', label='Latency (s)', linewidth=1)
# ax2.set_ylabel('Transaction Confirmation Latency (s)', color='mediumpurple')
# ax2.tick_params(axis='y', labelcolor='mediumpurple')

# Legends
tps_patch = mpatches.Patch(facecolor='silver', edgecolor='black', label='Non-Sharded Scheme [37, 38]')
tpsour_patch = mpatches.Patch(facecolor='cornflowerblue', edgecolor='black', hatch='\\', label='Our Scheme')
plt.legend(handles=[tps_patch, tpsour_patch], loc='upper left')

plt.tight_layout()
plt.savefig('Non-sharded.png', dpi=300)
