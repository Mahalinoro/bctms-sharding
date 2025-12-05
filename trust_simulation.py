import json
import math
import traci
import traci.constants as tc
import time
from random import *
from vehicle import Vehicle
from trust import global_message_credibility_evaluation, update_rater_credibility

# Simulation Logic 
# Trust Computation Performance
# 0. Event E occur or not [True/False]
# 1. A vehicle v_i sends a query message to another vehicles v_j (usually surrounding vehicles) to get feedback on an event E
# 2. Vehicles v_j receive the query message and verify the signature of the message [OPTIONAL]
# 3. Vehicles v_j generate a credibility rating for the message based on the trust level of v_j and the distance between v_j and event E
# 4. Vehicles v_j send the credibility rating back to v_i 
# 5. Vehicle v_i aggregates the credibility ratings from all vehicles v_j and calculates the posterior probability of event E
# 6. Vehicle v_i generates a feedback rating of vehicles based on the posterior probability and a predefined threshold for each v_j
# 7. Vehicle v_i send these feedback ratings, posterior probability, credibility ratings to RSU nearby -> [WE ARE HERE]
# 8. RSU aggregates the feedback ratings from all vehicles and calculates the global credibility evaluation + event/message credibility
# 9. RSU updates the trust level of each vehicle based on the global credibility evaluation
# 10. RSU sends the updated trust levels back to each vehicle
# 11. Vehicles update their trust levels based on the feedback from RSU
# N.B: Add misbehaving vehicles to the simulation to test the trust computation performance

def euclidean_distance(pos1, pos2):
    # pos1 and pos2 are tuples (x, y)
    x1, y1 = pos1
    x2, y2 = pos2
    return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)

def select_neighbors(vehicles, r_vehicle, n_neighbors = 10):    
    distances = []
    for vehicle_id, vehicle_info in vehicles.items():
        if vehicle_id != r_vehicle.vid:
            d = euclidean_distance((r_vehicle.position_x, r_vehicle.position_y), (vehicle_info.position_x, vehicle_info.position_y))
            distances.append((vehicle_id, d))
    distances.sort(key=lambda x: x[1])

    neighbors = []
    for i in distances[:n_neighbors]:
        neighbors.append((i[0], vehicles[i[0]]))
    return neighbors

def generate_event(): 
    event_id = randint(1, 1000) 
    event_position = (uniform(0, 2500), uniform(0, 2500))
    state = choice([True, False])
    return {'id': event_id, 'pos': event_position,'state': state}

# Helper function to log vehicles dictionary to a JSON file.
def log_vehicles_state(vehicles, step):
    # Create a serializable version of the vehicles dictionary.
    vehicles_state = {}
    for vehicle_id, vehicle in vehicles.items():
        vehicles_state[vehicle_id] = {
            'trust_level': vehicle.trust_level,
            'is_misbehaving': vehicle.is_misbehaving,
            'is_malicious': vehicle.is_malicious,
        }
    filename = f"vehicles_state_step_{step}.json"
    with open(filename, 'w') as f:
        json.dump(vehicles_state, f, indent=4)
    print(f"Vehicle state logged in {filename}")

# Global variables
vehicles = {}
misbehaving_ratio = 0.5
malicious_ratio = 0.2
num_vehicles = 400

# --- Simulation Function ---
def run_simulation(simulation_steps=1):
    sumoBinary = "sumo-gui"  
    sumoConfig = "2025-03-11-15-26-35/osm.sumocfg" 
    sumoCmd = [sumoBinary, "-c", sumoConfig]

    # Start SUMO simulation via TraCI
    traci.start(sumoCmd)

    for step in range(simulation_steps):
        if step >= num_vehicles and step % 10 == 0:
            log_vehicles_state(vehicles, step)
        traci.simulationStep()
        for vehicle_id in traci.vehicle.getIDList():
            if vehicle_id not in vehicles and len(vehicles) < num_vehicles:
                vehicles[vehicle_id] = Vehicle(vehicle_id, traci.vehicle.getPosition(vehicle_id)[0], traci.vehicle.getPosition(vehicle_id)[1], traci.vehicle.getSpeed(vehicle_id))
                vehicles[vehicle_id].is_malicious = random() < malicious_ratio
                if vehicles[vehicle_id].is_malicious:
                    vehicles[vehicle_id].is_misbehaving = random() < misbehaving_ratio
            elif vehicle_id in vehicles:
                vehicles[vehicle_id].position_x = traci.vehicle.getPosition(vehicle_id)[0]
                vehicles[vehicle_id].position_y = traci.vehicle.getPosition(vehicle_id)[1]
                vehicles[vehicle_id].speed = traci.vehicle.getSpeed(vehicle_id)
                if vehicles[vehicle_id].is_malicious:
                    vehicles[vehicle_id].is_misbehaving = random() < misbehaving_ratio
                
        print(f"Step {step}: Vehicles in simulation: {vehicles.items()}")

        events_data = []
        vehicles_ratings = []
        messages_collection = []

        if step >= num_vehicles and step % 10 == 0:
            event = generate_event()
            print(f"Event State: {event['state']}")
            event_sources = sample(list(vehicles.items()), 10)
            for source in event_sources:
                vehicle_id, vehicle_info = source
                print(f"\nEvent Source: {vehicle_id} sends query: {vehicle_info.send_query_message()}")

                neighbors = select_neighbors(vehicles, vehicle_info)
                print(f"Neighbors for {vehicle_id}: {[n for n in neighbors]}")
                
                credibility_ratings = []
                message_from_neigbors = []

                for neighbor_id, neighbor_info in neighbors:
                    if neighbor_info.is_malicious or neighbor_info.is_misbehaving:
                        mess = -1 if event['state'] else 1
                    else:
                        mess = 1 if event['state'] else -1
                    message_from_neigbors.append((neighbor_id, mess))
                    messages_collection.append((neighbor_id, mess))
                    
                    cred_rating = neighbor_info.generate_message_credibility_rating(euclidean_distance((event['pos'][0], event['pos'][1]), (neighbor_info.position_x, neighbor_info.position_y)), 0.0008)
                    credibility_ratings.append((neighbor_id, cred_rating))
                
                print(f"Message from neighbors: {message_from_neigbors}")
                print(f"Send ratings to vehicle {vehicle_id}: {credibility_ratings}")

                message_prod_cred = vehicle_info.summarize_feedback(credibility_ratings, 0.5)
                print(f"Posterior probability: {message_prod_cred}")

                feedback_ratings = []
                for n in range(len(neighbors)):
                    feedback_ratings.append((neighbors[n][0], vehicle_info.generate_feedback_rating(message_prod_cred, credibility_ratings[n][1], message_from_neigbors[n][1])))
                print(f"Feedback ratings: {feedback_ratings}")

                events_data.append((event['id'], message_prod_cred, vehicle_info))
                vehicles_ratings.append((event['id'], vehicle_info, feedback_ratings))
                
            print(vehicles_ratings)
            
            print("\n--- Global Aggregation ---")
            aggregated_results = global_message_credibility_evaluation(events_data, event['state'])
            print("Aggregated event results:", aggregated_results)
            
            # Update trust for querying vehicles based on their feedback.
            updated_trust = update_rater_credibility(aggregated_results, vehicles_ratings)
            print("Updated querying vehicle trust levels:", updated_trust)
            
            # Apply the trust updates to the vehicles.
            for vid, new_trust in updated_trust.items():
                vehicles[vid].trust_level = new_trust

        time.sleep(0.1)
    
    traci.close()


if __name__ == "__main__":
    run_simulation(simulation_steps=900)





