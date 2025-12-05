from collections import defaultdict
import math

def posterior_probability_of_event(c_values, prior_e):
    """
    Calculate P(E|C) given:
      - c_values: list of credibilities [c_1, c_2, ..., c_N]
      - prior_e: P(e), the prior probability that event E is true
      
    Assumes:
      P(c_j|e) = c_j
      P(c_j|not e) = 1 - c_j
      
    Returns:
      P(E|C) as a float in [0, 1].
    """
    # Edge case: if no credibilities given, just return the prior
    if not c_values:
        return prior_e
    
    # Compute products of c_j and (1 - c_j)
    product_if_e = 1.0
    product_if_not_e = 1.0

    for id, c in c_values:
        # clamp c to avoid (1-c) being negative if c>1, etc.
        # though normally c should be in [0,1]
        c_clamped = max(min(c, 1.0), 0.0)
        product_if_e *= c_clamped
        product_if_not_e *= (1 - c_clamped)
    
    # P(e)*product_if_e
    numerator = prior_e * product_if_e
    # denominator = numerator + (1-P(e))*product_if_not_e
    denominator = numerator + (1 - prior_e) * product_if_not_e
    
    # Avoid division by zero
    if denominator == 0.0:
        # If both products are extremely small or prior_e=1 with product_if_e=0, etc.
        # fallback: treat as prior or 0, depending on context
        return 0.0
    
    return numerator / denominator

def weighted_logic_aggregation(probabilities, weights):
    """
    Computes a *mean* log-odds weighted aggregation.
    
    probabilities: list of floats, each p_i in [0, 1]
    weights: list of floats, each w_i >= 0
    returns: float, aggregated probability
    """
    epsilon = 1e-10  # To avoid ln(0) or division by zero
    total_weight = sum(weights)
    if total_weight == 0:
        return 0.0
    
    log_sum = 0.0
    for p, w in zip(probabilities, weights):
        # Clamp p to avoid log(0) or log(∞)
        p_clamped = min(max(p, epsilon), 1 - epsilon)
        # Sum of w_i * ln(p_i/(1-p_i))
        log_sum += w * math.log(p_clamped / (1 - p_clamped))
    
    # Divide by sum of weights to get the *average* weighted log-odds
    L_agg = log_sum / total_weight
    
    # Convert from log-odds back to probability
    p_agg = 1.0 / (1.0 + math.exp(-L_agg))
    return p_agg

   
def weighted_average(ratings, weights):
    total_weight = sum(weights)
    if total_weight == 0:
        return 0.0
    weighted_sum = sum(w * p for w, p in zip(weights, ratings))
    return weighted_sum / total_weight


def global_message_credibility_evaluation(events_data, event_truth, threshold=0.6):
    global_eval = defaultdict(list)
    for event_name, prob, source in events_data:
        global_eval[event_name].append(prob)
    
    aggregated_results = {}
    for event_name, post in global_eval.items():
        agg_prob = sum(post) / len(post)
        if event_truth == True and agg_prob >= threshold:
            aggregated_results[event_name] = {"ground_truth": True}
        elif event_truth == False and agg_prob < threshold:
            aggregated_results[event_name] = {"ground_truth": False}
        else:
            aggregated_results[event_name] = {"ground_truth": event_truth}
    
    return aggregated_results

    # global_credibility_eval = {}

    # for event_name, prob, source in events_data:
    #     if event_name not in global_credibility_eval:
    #         global_credibility_eval[event_name] = {"probabilities": [], "weights": []}

    #     global_credibility_eval[event_name]["probabilities"].append(prob)
    #     global_credibility_eval[event_name]["weights"].append(source.trust_level)
    
    # aggregated_results = {}
    # for event_name, data in global_credibility_eval.items():
    #     agg_prob = weighted_average(data["probabilities"], data["weights"])
    #     aggregated_results[event_name] = {"ground_truth": event_truth, "evaluation": agg_prob > threshold}
    

## Remove this part from trust_simulation.py
def update_rater_credibility(aggregated_results, vehicles_ratings, l=0.05, d=0.05):
    # If a vehicle rating is consistent with the global credibility evaluation, increase its trust level
    # If a vehicle rating is inconsistent with the global credibility evaluation, decrease its trust level
    # Use the l and d to update the trust level
    updated_trust = {}
    for event, source, ratings in vehicles_ratings:
        if event in aggregated_results:
            if source.vid not in updated_trust:
                updated_trust[source.vid] = source.trust_level
            for vehicle, rating in ratings:
                if (aggregated_results[event]['ground_truth'] == True and rating == 1) or (aggregated_results[event]['ground_truth'] == False and rating == -1):
                    updated_trust[source.vid] = min(updated_trust[source.vid] + d, 1)
                else:
                    updated_trust[source.vid] = max(updated_trust[source.vid] * math.exp(-l), 0)
    return updated_trust


# Add function for message check for individual vehicle
def check_message_credibility(aggregated_results, messages, vehicles, l=0.05, d=0.05):
    # Check the credibility of the message received by a vehicle
    # Compare the credibility with the threshold
    # Return the evaluation result
    updated_trust = {}
    for i in range(len(messages)):
        if messages[i][0] not in updated_trust:
            updated_trust[messages[i][0]] = vehicles.get(messages[i][0]).trust_level

        if (aggregated_results[messages[i][0]]['ground_truth'] == True and messages[i][1] == 1) or (aggregated_results[messages[i][0]]['ground_truth'] == False and messages[i][1] == -1):
            updated_trust[messages[i][0]] = min(updated_trust[messages[i][0]] + d, 1)
        else:
            updated_trust[messages[i][0]] = max(updated_trust[messages[i][0]] * math.exp(-l), 0)
    return updated_trust     


# def global_vehicle_credibitility_evaluation(vehicles_messages, aggregated_results, l=0.05, d=0.08):
#     # For each vehicle, aggregate the ratings they got from other vehicles
#     # Using the rate credibility evaluation as weight from other vehicles
#     updated_trust = {}
#     for event, source, ratings in vehicles_messages:
#         if event in aggregated_results:
#             if source.vid not in updated_trust:
#                 updated_trust[source.vid] = source.trust_level
#             for vehicle, rating in ratings:
#                 if (aggregated_results[event]['ground_truth'] == True and rating == 1) or (aggregated_results[event]['ground_truth'] == False and rating == -1):
#                     updated_trust[source.vid] = min(updated_trust[source.vid] + d, 1)
#                 else:
#                     updated_trust[source.vid] = max(updated_trust[source.vid] * math.exp(-l), 0)
#     return updated_trust


    











