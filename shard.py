import random
import uuid

from rsu import BLS

def get_shard_location(x, y, shards):
    for shard in shards:
        if shard.xmin <= x <= shard.xmax and shard.ymin <= y <= shard.ymax:
            return shard.sid
    return None

class Shard:
    def __init__(self, shard_id: int, shard_size: int, shard_data: bytes): # Revise data structure later
        self.sid = shard_id
        self.shard_size = shard_size
        self.shard_data = shard_data
        self.shard_load = 0
        self.shard_participants = {'RSU': [], 'Vehicles': []}
        self.xmin = None
        self.xmax = None
        self.ymin = None
        self.ymax = None

    def __str__(self):
        return f"Shard ID: {self.id}, Shard Size: {self.shard_size}, Shard Data: {self.shard_data}"
    
    def validate_cst(self, cst):
        """
        Mock validation logic. In reality, you'd do:
         - Check local state
         - Possibly run PBFT among RSUs
         - Return True/False
        Here, we do a random acceptance for demonstration.
        """
        return (random.random() < 0.9)  # 90% chance to approve


########################
# PROCESS: SPLIT SHARDS ALGORITHM
########################
def subgraph_extraction(shards, node_interactions):
    shard_graphs = {}
    node_to_shard = {}
    for shard in shards:
        for node in shard.shard_participants['vehicles']:
            node_to_shard[node] = shard.sid
    
    for shard in shards:
        shard_graphs[shard.sid] = []

    for sender, receiver in node_interactions:
       if sender in node_to_shard and receiver in node_to_shard:
           if node_to_shard[sender] != node_to_shard[receiver]:
               shard_graphs[node_to_shard[sender]].append((sender, receiver))
    
    return shard_graphs

def streaming_graph_partition(shard_graph, k=2, alpha=1, gamma=1.5):
    assignment = {}
    partition_size = [] * k

    nodes_set = set()
    for (sender, receiver) in shard_graph:
        nodes_set.add(sender)
        nodes_set.add(receiver)
    
    nodes_list = list(nodes_set)
    random.shuffle(nodes_list)

    for v in nodes_list:
        best_partition = None
        best_cost = float('inf')

        for p in range(k):
            size_penalty = alpha * (
                (partition_size[p] + 1)**gamma - partition_size[p]**gamma
            )

            cut_count = 0
            for nbr in shard_graph[v]:
                if nbr in assignment and assignment[nbr] != p:
                    cut_count += 1
            
            cost_p = size_penalty + cut_count
            if cost_p < best_cost:
                best_cost = cost_p
                best_partition = p
        
        assignment[v] = best_partition
        partition_size[best_partition] += 1
    
    return assignment

def define_new_bounding_boxes(nodes_subshard):
    # In a real system, you’d have node metadata: node_positions[node_id] -> (x,y)
    node_positions = {n: (random.uniform(0,100), random.uniform(0,100)) for n in nodes_subshard} #change to vehicle positions later
    
    xs = [node_positions[node_id][0] for node_id in nodes_subshard]
    ys = [node_positions[node_id][1] for node_id in nodes_subshard]

    if not xs or not ys:
        return {"xmin":0,"xmax":0,"ymin":0,"ymax":0}
    
    return min(xs), max(xs), min(ys), max(ys)

def redistribute_nodes_txs(shard, subshards_node_sets): # Add transactions redistribution using merkle trees later + global index to map historical transactions to their new shards
    new_shards = []
    for i, node_set in subshards_node_sets: # Need to change later for transaction data structure
        new_shard = Shard(i, 0, b'')
        new_shard.shard_participants['vehicles'] = node_set
        new_shard.xmin, new_shard.xmax, new_shard.ymin, new_shard.ymax = define_new_bounding_boxes(node_set)
        new_shards.append(new_shard)

        txs_to_move = []
        for tx in shard.data:
            if tx.sender in node_set or tx.receiver in node_set:
                txs_to_move.append(tx)
        new_shard.data = txs_to_move
        new_shard.shard_load = len(txs_to_move)
    return new_shards

def reassign_rsus(rsus, new_shards):
    for rsu in rsus:
        x, y = rsu.position
        for shard in new_shards:
            if shard.xmin <= x <= shard.xmax and shard.ymin <= y <= shard.ymax:
                rsu.shard = shard.sid
                break

########################
# PROCESS: MERGE SHARDS ALGORITHM
########################
def merge_two_shards(shardA, shardB):
    new_shard_id = f"{shardA.sid}-{shardB.sid}"
    merged_nodes = list(set(shardA.shard_participants['vehicles']) | set(shardB.shard_participants['vehicles']))
    # Union of transactions [Need to set later once we define the transaction data structure]
    merge_txs = list(set(shardA.shard_data) | set(shardB.shard_data))
    merged_shard = Shard(new_shard_id, 0, b'')
    merged_shard.shard_participants['vehicles'] = merged_nodes
    merged_shard.data = merge_txs
    merged_shard.shard_load = len(merge_txs)
    merged_shard.xmin = min((shardA.xmin,0), (shardB.xmin,0))
    merged_shard.xmax = max((shardA.xmax,0), (shardB.xmax,0))
    merged_shard.ymin = min((shardA.ymin,0), (shardB.ymin,0))
    merged_shard.ymax = max((shardA.ymax,0), (shardB.ymax,0))
    return merged_shard

def merge_adjacent_shards(shards_to_merge):
    new_shards = []
    shard_map = {shard.sid: shard for shard in shards_to_merge}

    use_shard_ids = set()
    for (idA, idB) in shards_to_merge:
        if idA in use_shard_ids or idB in use_shard_ids:
            continue
        shardA = shard_map[idA]
        shardB = shard_map[idB]
        new_shard = merge_two_shards(shardA, shardB)
        new_shards.append(new_shard)
        use_shard_ids.update([idA, idB])
    
    for s in shards_to_merge:
        if s.sid not in use_shard_ids:
            new_shards.append(s)
    
    return new_shards


########################
# PROCESS: Cross-Shard Transactions
########################

class CrossShardTransaction:
    """
    Cross-Shard Transaction with two-phase commit + BLS.
    """
    def __init__(self, from_shard, to_shard, data):
        self.cst_id = str(uuid.uuid4())
        self.from_shard = from_shard
        self.to_shard = to_shard
        self.data = data
        
        self.status = "INIT"  # can be INIT, PREPARED, COMMITTED, ABORTED
        self.aggregated_sig = None

class CSTManager:
    """
    Coordinates cross-shard transactions with 2-phase commit and BLS aggregation.
    
    - shards: dictionary or list of Shard objects
    - trust_threshold_ratio: fraction of total global trust needed for commit
    """
    def __init__(self, shards, trust_threshold_ratio=0.66):
        self.shards = {s.shard_id: s for s in shards}
        
        # Compute global trust sum
        self.global_trust_sum = sum(s.total_trust_score() for s in shards)
        self.trust_threshold = self.global_trust_sum * trust_threshold_ratio
    
    def two_phase_commit(self, cst):
        """
        Perform two-phase commit for the cross-shard transaction:
          1) Prepare
          2) Commit
        """
        involved_shards = [cst.from_shard, cst.to_shard]
        
        # Phase 1: Prepare
        prepare_result, partial_sigs = self._prepare_phase(cst, involved_shards)
        if not prepare_result:
            cst.status = "ABORTED"
            print(f"[CSTManager] CST {cst.cst_id} ABORTED during Prepare phase.")
            return
        
        cst.status = "PREPARED"
        print(f"[CSTManager] CST {cst.cst_id} successfully PREPARED.")
        
        # Phase 2: Commit
        commit_result = self._commit_phase(cst, partial_sigs)
        if commit_result:
            cst.status = "COMMITTED"
            print(f"[CSTManager] CST {cst.cst_id} COMMITTED with aggregated sig: {cst.aggregated_sig}")
        else:
            cst.status = "ABORTED"
            print(f"[CSTManager] CST {cst.cst_id} ABORTED during Commit phase.")
    
    def _prepare_phase(self, cst, involved_shards):
        """
        Ask each shard if it can 'prepare' the CST. If yes, gather partial BLS signatures.
        If any shard fails, the CST is aborted.
        
        returns: (bool success, list of (partial_sig, trust_score))
        """
        partial_sigs = []
        total_signer_trust = 0.0
        
        for shard_id in involved_shards:
            shard = self.shards.get(shard_id)
            if not shard:
                print(f"[CSTManager] Shard {shard_id} not found. Abort.")
                return (False, [])
            
            # Check local validation
            can_prepare = shard.validate_cst(cst)
            if not can_prepare:
                print(f"[CSTManager] Shard {shard_id} REJECTS CST {cst.cst_id}.")
                return (False, [])
            
            # Otherwise, each RSU in this shard produces a partial signature
            for rsu in shard.rsus:
                partial_sig = rsu.bls_sign_cst(cst.cst_id)
                partial_sigs.append((rsu.rsu_id, partial_sig, rsu.trust_score))
                total_signer_trust += rsu.trust_score
        
        # If all shards prepared, we return True + partial sigs
        return (True, partial_sigs)
    
    def _commit_phase(self, cst, partial_sigs):
        """
        Aggregate partial signatures. If total trust >= threshold, commit.
        Otherwise abort.
        
        :param partial_sigs: list of (rsu_id, partial_sig, trust_score)
        """
        # Sum trust of signers
        total_signer_trust = sum(x[2] for x in partial_sigs)
        
        # BLS aggregator
        aggregated = BLS.aggregate_signatures(
            partial_sigs, 
            total_signer_trust, 
            self.trust_threshold
        )
        
        if aggregated:
            cst.aggregated_sig = aggregated
            return True
        else:
            return False