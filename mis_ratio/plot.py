# import json
# import glob
# import re
# import os
# import matplotlib.pyplot as plt

# # List of folders corresponding to different malicious rates.
# folders = ['mis_ratio/100_20%']

# # Function to extract the simulation step number from the filename.
# def extract_step(filename):
#     match = re.search(r"vehicles_state_step_(\d+)\.json", filename)
#     return int(match.group(1)) if match else 0

# # Iterate over each folder and plot its data on the same plot.
# for folder in folders:
#     # Get list of JSON files in the current folder.
#     files = glob.glob(os.path.join(folder, "vehicles_state_step_*.json"))
#     files = sorted(files, key=extract_step)
    
#     steps = []
#     avg_trust_genuine = []
#     avg_trust_malicious = []
    
#     for f in files:
#         step = extract_step(f)
#         steps.append(step)
        
#         with open(f, "r") as fp:
#             data = json.load(fp)
        
#         genuine_trusts = []
#         malicious_trusts = []
#         # Data format is assumed to be:
#         # { "veh0": {"trust_level": 0.5, "is_misbehaving": false, "is_malicious": true}, ... }
#         for vehicle_id, state in data.items():
#             if state.get("is_malicious"):
#                 malicious_trusts.append(state.get("trust_level", 0))
#             else:
#                 genuine_trusts.append(state.get("trust_level", 0))
        
#         if genuine_trusts:
#             avg_trust_genuine.append(sum(genuine_trusts) / len(genuine_trusts))
#         else:
#             avg_trust_genuine.append(0)
        
#         if malicious_trusts:
#             avg_trust_malicious.append(sum(malicious_trusts) / len(malicious_trusts))
#         else:
#             avg_trust_malicious.append(0)
    
   
#     # Plot curves for genuine and malicious vehicles.
#     plt.figure(figsize=(10, 6))
#     plt.plot(steps, avg_trust_genuine, label="Genuine Vehicles", marker='o')
#     plt.plot(steps, avg_trust_malicious, label="Malicious Vehicles", marker='o')
#     plt.xlabel("Simulation Step")
#     plt.ylabel("Average Trust Level")
#     plt.title("Trust Evolution Over Time")
#     plt.legend()
#     plt.grid(True)
#     plt.savefig('Average_Tscore.png', dpi=300)

# import json
# import glob
# import re
# import os
# import matplotlib.pyplot as plt

# # List of folders corresponding to different malicious rates.
# folders = ['mis_ratio/100_20%', 'mis_ratio/100_30%', 'mis_ratio/100_50%']

# # Function to extract the simulation step number from the filename.
# def extract_step(filename):
#     match = re.search(r"vehicles_state_step_(\d+)\.json", filename)
#     return int(match.group(1)) if match else 0

# # Define a threshold for the trust level.
# # Vehicles with a trust level below this threshold are considered detected as malicious.
# threshold = 0.6

# plt.figure(figsize=(10, 6))

# # Process each folder and compute detection rates per simulation step.
# for folder in folders:
#     # Get list of JSON files in the current folder.
#     files = glob.glob(os.path.join(folder, "vehicles_state_step_*.json"))
#     files = sorted(files, key=extract_step)
    
#     steps = []
#     detection_rates = []
    
#     for f in files:
#         step = extract_step(f)
#         steps.append(step)
        
#         with open(f, "r") as fp:
#             data = json.load(fp)
        
#         total_malicious = 0
#         correctly_detected = 0
        
#         # For each vehicle, if it is malicious (ground truth),
#         # check if its trust level is below the threshold.
#         for vehicle_id, state in data.items():
#             if state.get("is_malicious"):
#                 total_malicious += 1
#                 if state.get("trust_level", 0) < threshold:
#                     correctly_detected += 1
        
#         # Compute detection rate for this step.
#         if total_malicious > 0:
#             detection_rate = correctly_detected / total_malicious
#         else:
#             detection_rate = 0
#         detection_rates.append(detection_rate)
    
#     # Extract a label from the folder name, e.g., "100_20%" -> "20%"
#     folder_rate = folder.split(os.sep)[-1].split('_')[1]
#     plt.plot(steps, detection_rates, label=f"{folder_rate}")

# plt.xlabel("Simulation Step")
# plt.ylabel("Detection Rate")
# plt.title("Detection Rate Over Time for Each Malicious Behavior")
# plt.legend(title="Malicious Rate")
# plt.grid(True)
# plt.tight_layout()
# plt.savefig('Detection_Rate.png', dpi=300)

import json
import glob
import re
import os
import matplotlib.pyplot as plt

# --- USER SETTINGS ---
folder = 'mis_ratio/400_30%'  # Folder with your JSON files
file_pattern = "vehicles_state_step_*.json"
step_interval = 50
# ---------------------

def extract_step(filename):
    """Extract the simulation step number from the filename."""
    match = re.search(r"vehicles_state_step_(\d+)\.json", filename)
    return int(match.group(1)) if match else 0

# Collect all relevant JSON files in the folder
files = glob.glob(os.path.join(folder, file_pattern))
files.sort(key=extract_step)

files = [f for f in files if extract_step(f) % step_interval == 0]

if not files:
    print(f"No JSON files found in '{folder}' with pattern '{file_pattern}'.")
    exit(1)

# Read the first file to define a "baseline" (total trust at the first step)
with open(files[0], 'r') as fp:
    first_data = json.load(fp)
baseline_value = sum(v.get('trust_level', 0) for v in first_data.values())/len(first_data)

# Loop through all JSON files
steps = []
avg_trust_genuine = []
avg_trust_malicious = []

for f in files:
    step = extract_step(f)
    steps.append(step)
    
    with open(f, "r") as fp:
        data = json.load(fp)
    
    genuine_trusts = []
    malicious_trusts = []
    # Data format is assumed to be:
    # { "veh0": {"trust_level": 0.5, "is_misbehaving": false, "is_malicious": true}, ... }
    for vehicle_id, state in data.items():
        if state.get("is_malicious"):
            malicious_trusts.append(state.get("trust_level", 0))
        else:
            genuine_trusts.append(state.get("trust_level", 0))
    
    if genuine_trusts:
        avg_trust_genuine.append(sum(genuine_trusts) / len(genuine_trusts))
    else:
        avg_trust_genuine.append(0)
    
    if malicious_trusts:
        avg_trust_malicious.append(sum(malicious_trusts) / len(malicious_trusts))
    else:
        avg_trust_malicious.append(0)

# Build the baseline as a constant line
baseline = [baseline_value] * len(steps)
intervals = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]

# --- Plotting ---
plt.figure(figsize=(8, 6))

# Benign (green, 'x' marker)
plt.plot(intervals, avg_trust_genuine, color='cornflowerblue', alpha=0.7, marker='o', label='Benign vehicles')

# Baseline (orange, square marker)
plt.plot(intervals, baseline, linestyle='--', color='silver', marker='x', label='Baseline')

# Malicious (red, '^' marker)
plt.plot(intervals, avg_trust_malicious, color='mediumpurple', marker='s', alpha=0.7, label='Malicious vehicles')
plt.margins(x=0.02)
plt.xlabel("Time (mn)")
plt.ylabel("Average Trust Value")
plt.grid(color='gray', which='both', linewidth=0.09)
plt.legend()
plt.tight_layout()
plt.savefig('Trust_Evolution.png', dpi=300)

# import json
# import glob
# import re
# import os
# import matplotlib.pyplot as plt

# # --- USER SETTINGS ---
# folders = ['mis_ratio/400_20%', 'mis_ratio/00_30%', 'mis_ratio/400_50%']  # Folder with your JSON files
# file_pattern = "vehicles_state_step_*.json"
# step_interval = 50
# n = 0
# avg = {0: [], 1: [], 2: []}
# # ---------------------

# def extract_step(filename):
#     """Extract the simulation step number from the filename."""
#     match = re.search(r"vehicles_state_step_(\d+)\.json", filename)
#     return int(match.group(1)) if match else 0

# for folder in folders:
#         # Collect all relevant JSON files in the folder
#     files = glob.glob(os.path.join(folder, file_pattern))
#     files.sort(key=extract_step)

#     files = [f for f in files if extract_step(f) % step_interval == 0]

#     if not files:
#         print(f"No JSON files found in '{folder}' with pattern '{file_pattern}'.")
#         exit(1)

#     # Read the first file to define a "baseline" (total trust at the first step)
#     with open(files[0], 'r') as fp:
#         first_data = json.load(fp)

#     for f in files:       
#         with open(f, "r") as fp:
#             data = json.load(fp)
        
#         malicious_trusts = []
#         # Data format is assumed to be:
#         # { "veh0": {"trust_level": 0.5, "is_misbehaving": false, "is_malicious": true}, ... }
#         for vehicle_id, state in data.items():
#             if state.get("is_malicious"):
#                 malicious_trusts.append(state.get("trust_level", 0))
    
#         if malicious_trusts:
#             avg[n].append(sum(malicious_trusts) / len(malicious_trusts))
#         else:
#             avg[n].append(0)
#     n += 1

# # Build the baseline as a constant line
# intervals = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]

# # --- Plotting ---
# plt.figure(figsize=(8, 6))

# # Benign (green, 'x' marker)
# plt.plot(intervals, avg[0], color='cornflowerblue', alpha=0.7, marker='o', label='20% misbehavior')

# # Baseline (orange, square marker)
# plt.plot(intervals, avg[1], linestyle='--', color='darkorange', alpha=0.7, marker='x', label='30% misbehavior')

# # Malicious (red, '^' marker)
# plt.plot(intervals, avg[2], color='lightcoral', marker='s', alpha=0.7, label='50% misbehavior')
# plt.margins(x=0.02)
# plt.xlabel("Time (mn)")
# plt.ylabel("Average Trust Value")
# plt.grid(color='gray', which='both', linewidth=0.09)
# plt.legend()
# plt.tight_layout()
# plt.savefig('Behavior_ratio.png', dpi=300)
