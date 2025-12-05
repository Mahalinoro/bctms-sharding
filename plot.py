import json
import glob
import re
import matplotlib.pyplot as plt

# Get list of JSON files for each simulation step.
files = glob.glob("vehicles_state_step_*.json")

# Function to extract the simulation step number from the filename.
def extract_step(filename):
    match = re.search(r"vehicles_state_step_(\d+)\.json", filename)
    if match:
        return int(match.group(1))
    else:
        return 0

# Sort the files by simulation step.
files = sorted(files, key=extract_step)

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

# Plot the evolution of average trust over time.
plt.figure(figsize=(10, 6))
plt.plot(steps, avg_trust_genuine, label="Genuine Vehicles", marker='o')
plt.plot(steps, avg_trust_malicious, label="Malicious Vehicles", marker='o')
plt.xlabel("Simulation Step")
plt.ylabel("Average Trust Level")
plt.title("Trust Evolution Over Time")
plt.legend()
plt.grid(True)
plt.savefig('Average_Tscore.png', dpi=300)