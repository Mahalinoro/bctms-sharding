import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches


# data2 = [
#     [2, 100, 100, 45.44907666, 4.620698285, 0.361035174, 6.033249246],
#     [2, 300, 100, 49.12210558, 6.186597202, 0.3784718083, 7.757240957],
#     [2, 500, 100, 44.99373757, 4.480108151, 0.3627992634, 5.819344168],
#     [2, 100, 200, 47.15874017, 5.684691394, 0.3724534433, 7.204192618],
#     [2, 300, 200, 68.56828036, 6.115053413, 0.4189646831, 7.483115453],
#     [2, 500, 200, 71.13817463, 6.857818898, 0.4345006485, 7.769416466],
#     [2, 100, 500, 49.13152241, 7.96294051, 0.3757369615, 10.05866958],
#     [2, 300, 500, 72.01923385, 7.124525424, 0.4310810811, 8.502964516],
#     [2, 500, 500, 78.997634, 7.457091, 0.38621486, 7.824365163],
# ]

# data4 = [
#     [4, 100, 100, 99.59856923, 2.640714665, 0.7472333333, 2.640213033],
#     [4, 300, 100, 99.59602646, 2.60323025, 0.7472333333, 2.602731967],
#     [4, 500, 100, 99.59805192, 2.653275038, 0.7472333333, 2.65277095],
#     [4, 100, 200, 99.57968642, 3.107375162, 0.7472333333, 3.106876983],
#     [4, 300, 200, 107.4674288, 5.108121211, 0.723925335, 5.66344349],
#     [4, 500, 200, 108.5276799, 5.277960277, 0.7243461998, 5.842659052],
#     [4, 100, 500, 99.59395491, 4.641054774, 0.7472333333, 4.6405513],
#     [4, 300, 500, 80.59695621, 6.406641552, 0.70752766, 8.21246315],
#     [4, 500, 500, 61.11452843, 13.50409549, 0.6971361671, 17.87616702],
# ]

data = [
    [8, 100, 100, 99.89842744, 1.507377111, 0.8736666667, 1.5811706],
    [8, 300, 100, 99.93077651, 1.581670933, 0.8736666667, 1.301637583],
    [8, 500, 100, 99.90607553, 1.30213711, 0.8736666667, 1.506873267],
    [8, 100, 200, 99.92906334, 2.009888024, 0.8736666667, 2.009387883],
    [8, 300, 200, 189.4795552, 5.035070482, 0.8736666667, 5.03456705],
    [8, 500, 200, 194.1355853, 4.664640126, 0.8734351378, 4.669452112],
    [8, 100, 500, 99.92658404, 3.435614939, 0.8736666667, 3.43511755],
    [8, 300, 500, 162.3488708, 2.302832983, 0.8694298128, 2.428899922],
    [8, 500, 500, 213.8755469, 27.41209365, 0.8694776282, 28.92009655],
]

df = pd.DataFrame(data, columns=[
    "Shards", "InjectSpeed", "BatchSize", "TPS", "TCL", "CST", "ACL"
])

custom_palette = {
    100: 'silver',
    200: 'cornflowerblue',
    500: 'mediumpurple'
}

p_100 = mpatches.Patch(color='silver', label='100')
p_200 = mpatches.Patch(color='cornflowerblue', label='200')
p_500 = mpatches.Patch(color='mediumpurple', label='500')

# Create horizontal layout for Shard = 2
shard_df = df[df["Shards"] == 8]

fig, axes = plt.subplots(1, 4, figsize=(24, 5))

# Plot 1: TPS (Bar Chart)
sns.barplot(data=shard_df, x="InjectSpeed", y="TPS", hue="BatchSize", palette=custom_palette, ax=axes[0])
axes[0].set_title("Transaction Throughput [Shard = 8]")
axes[0].set_xlabel("Transaction Injection Speed (tx/s)")
axes[0].set_ylabel("TPS (Tx/s)")
axes[0].grid(color='gray', which='both', linewidth=0.09)
axes[0].legend(handles=[p_100, p_200, p_500], title="Batch Size", loc='upper left')

# Plot 2: TCL (Line Chart)
sns.lineplot(data=shard_df, x="InjectSpeed", y="TCL", hue="BatchSize", marker="o", palette=custom_palette, ax=axes[1])
axes[1].set_title("Transaction Confirmation Latency (TCL) [Shard = 8]")
axes[1].set_xlabel("Transaction Injection Speed (tx/s)")
axes[1].set_ylabel("TCL (s)")
# axes[1].set_ylim(4.0, 8.5)
axes[1].grid(color='gray', which='both', linewidth=0.09)
axes[1].legend(handles=[p_100, p_200, p_500], title="Batch Size", loc='upper left')

# Plot 3: ACL (Line Chart)
sns.lineplot(data=shard_df, x="InjectSpeed", y="ACL", hue="BatchSize", marker="o", palette=custom_palette, ax=axes[2])
axes[2].set_title("Average Confirmed Latency (ACL) [Shard = 8]")
axes[2].set_xlabel("Transaction Injection Speed (tx/s)")
axes[2].set_ylabel("ACL (s)")
# axes[2].set_ylim(5.0, 10.5)
axes[2].grid(color='gray', which='both', linewidth=0.09)
axes[2].legend(handles=[p_100, p_200, p_500], title="Batch Size", loc='upper left')

# Plot 3: CST (Line Chart)
sns.lineplot(data=shard_df, x="InjectSpeed", y="CST", hue="BatchSize", marker="o", palette=custom_palette, ax=axes[3])
axes[3].set_title("Cross-Shard Transaction Ratio [Shard = 8]")
axes[3].set_xlabel("Transaction Injection Speed (tx/s)")
axes[3].set_ylabel("CST Ratio (%)")
# axes[3].set_ylim(0.35, 0.45)
axes[3].grid(color='gray', which='both', linewidth=0.09)
axes[3].legend(handles=[p_100, p_200, p_500], title="Batch Size", loc='upper left')

plt.tight_layout()
plt.savefig('shard_8_performance.png', dpi=300)







# # Load CSV
# file_path = 'new_simulation/shard=8/9/result/supervisor_measureOutput/Tx_Details.csv'
# df = pd.read_csv(file_path)

# # Define columns
# latency_column = 'Confirmed latency of this tx (ms)'

# # Clean latency column
# df[latency_column] = pd.to_numeric(df[latency_column], errors='coerce')
# df_valid = df[df[latency_column] > 0]

# # Compute average confirmed latency for all transactions
# average_latency = df_valid[latency_column].mean()
# print(average_latency)

# # Define columns
# latency_column = 'Confirmed latency of this tx (ms)'
# relay_column = 'Relay1 Tx commit timestamp (not a relay tx -> nil)'

# # Clean latency column
# df[latency_column] = pd.to_numeric(df[latency_column], errors='coerce')
# df = df[df[latency_column] > 0]

# # Clean relay column
# df[relay_column] = pd.to_numeric(df[relay_column], errors='coerce')

# # Split by relay presence
# latency_data_all = df[latency_column]
# latency_data_relay = df[df[relay_column].notna()][latency_column]
# latency_data_inner = df[df[relay_column].isna()][latency_column]

# # Plot
# sns.set(style='whitegrid')
# plt.figure(figsize=(10, 6))
# density_kwargs = {'lw': 2, 'alpha': 0.7}

# sns.kdeplot(latency_data_all, color='blue', label='All Txs', **density_kwargs)
# sns.kdeplot(latency_data_relay, color='orange', label='Relay Txs (CTXs)', **density_kwargs)
# sns.kdeplot(latency_data_inner, color='green', label='InnerShard Txs', **density_kwargs)

# plt.legend()
# plt.title('Distribution of Confirmed Latency of This Tx (ms)')
# plt.xlabel('Confirmed Latency (ms)')
# plt.ylabel('Density')
# plt.tight_layout()


# # 显示图表
# plt.savefig('latency_distribution.png', dpi=300)


