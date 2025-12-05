import datetime
import json
import random
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.backends import default_backend

from shard import Shard

import uuid
import random

class BLS:
    """
    Mock BLS library for demonstration.
    In reality, you'd use a real BLS implementation that can:
      - generate keys
      - produce partial signatures
      - aggregate partial signatures
      - verify aggregated signatures
    """
    @staticmethod
    def sign(private_key, message):
        """
        Return a mock partial signature string: "BLS_PARTIAL_SIG(...)".
        """
        return f"BLS_PARTIAL_SIG({private_key}:{message})"
    
    @staticmethod
    def aggregate_signatures(partial_sigs, signers_trust, trust_threshold):
        """
        In a real threshold-BLS scheme, you'd combine partial sigs if
        signers >= threshold. Here, we do a simple check:
        
        - If the sum of trust of signers >= trust_threshold, 
          return "BLS_AGGREGATED_SIG(...)".
        - Otherwise, return None.
        
        :param partial_sigs: list of (rsu_id, partial_sig, trust_score)
        :param signers_trust: sum of trust scores from partial signers
        :param trust_threshold: required trust sum for a valid aggregated sig
        """
        if signers_trust >= trust_threshold:
            # Return a single aggregated signature
            return f"BLS_AGGREGATED_SIG({len(partial_sigs)}_shares)"
        else:
            return None

class RoadsideUnit:
    def __init__(self, rid, validator, shard):
        self.rid = rid
        self.validator = validator
        self.private_key = ec.generate_private_key(ec.SECP256R1(), default_backend())
        self.public_key = self.private_key.public_key()
        self.shard = shard
        self.position_x = self.position_x
        self.position_y = self.position_y
    
    def bls_sign_cst(self, cst_id):
        """
        Return a mock partial BLS signature for this CST.
        """
        message = f"CST:{cst_id}"
        return BLS.sign(self.private_key, message)

        
class ShardManager(RoadsideUnit):
    def __init__(self):
        self.shards = []
        self.shard_count = 0
        self.name = ''

    def create_shard(self, shard_size: int, shard_data: bytes, xmin: int, xmax: int, ymin: int, ymax: int):
        shard = Shard(self.shard_count, shard_size, shard_data)
        shard.xmin = xmin
        shard.xmax = xmax
        shard.ymin = ymin
        shard.ymax = ymax
        self.shards.append(shard)
        self.shard_count += 1
        return shard

    def get_shard(self, shard_id: int):
        for shard in self.shards:
            if shard.sid == shard_id:
                return shard
        return None

    def get_shard_by_location(self, x, y):
        for shard in self.shards:
            if shard.xmin <= x <= shard.xmax and shard.ymin <= y <= shard.ymax:
                return shard.sid
        return None
    
    def assign_rsu_to_shard(self, rsu):
        x, y = rsu.position
        shard_id = self.get_shard_by_location(x, y)
        rsu.shard = shard_id
        assignment_record = {
            "rid": rsu.rid,
            "shard_assigned": rsu.shard,
            "timestamp": datetime.datetime.now().timestamp(),
        }
        assign_data_str = json.dumps(assignment_record, sort_keys=True)
        return assign_data_str

    def monitor_shard_split(self, node_threshold, load_threshold):
        shards_to_split = []
        for shard in self.shards:
            if shard.shard_size > node_threshold or shard.load > load_threshold:
                shards_to_split.append(shard)
        return shards_to_split

    def monitor_shard_merge(self, node_threshold, load_threshold):
        shards_to_merge = []
        for i in range(len(self.shards)):
            for j in range(i+1, len(self.shards)):
                sA = self.shards[i]
                sB = self.shards[j]

                overlap_x = not (sA.xmax < sB.xmin or sB.xmax < sA.xmin)
                overlap_y = not (sA.ymax < sB.ymin or sB.ymax < sA.ymin)
                if overlap_x and overlap_y:
                    if (sA.shard_size < node_threshold and sB.shard_size < node_threshold) and (sA.load < load_threshold and sB.load < load_threshold):
                        shards_to_merge.append((sA.sid, sB.sid))
        return shards_to_merge

class PBFTNode(RoadsideUnit):
    def __init__(self, rid, validator, shard):
        super().__init__(rid, validator, shard)
        self.node_id = self.node_id
        self.is_primary = self.is_primary # Random selection [every node can be primary]
        self.preprepare_received = False
        self.prepare_messages = set()
        self.commit_messages = set()
        self.block_in_consensus = None

    def reset_round(self):
        """Reset message state for a new consensus round."""
        self.preprepare_received = False
        self.prepare_messages.clear()
        self.commit_messages.clear()
        self.block_in_consensus = None
    
    def receive_preprepare(self, block, primary_id):
        """
        Phase 1: Pre-Prepare
        If this node is not the primary, it receives the pre-prepare from the primary.
        """
        # Validate that the message is from the recognized primary
        if self.is_primary:
            # A primary normally doesn't "receive" pre-prepare from itself, 
            # but we'll skip logic for that in this minimal example
            return
        
        # Accept the pre-prepare (in a real system, you'd check signatures, view numbers, etc.)
        self.preprepare_received = True
        self.block_in_consensus = block
        
    def receive_prepare(self, from_node_id, block):
        """
        Phase 2: Prepare
        Each node collects PREPARE messages. 
        Once it has 2f+1 matching PREPARE messages for the same block, it can move to COMMIT.
        """
        # Check that the block matches the block_in_consensus (in real PBFT, also check view, sequence, etc.)
        if block == self.block_in_consensus:
            self.prepare_messages.add(from_node_id)


    def receive_commit(self, from_node_id, block):
        """
        Phase 3: Commit
        Each node collects COMMIT messages. 
        Once it has 2f+1 matching COMMIT messages, it finalizes the block.
        """
        if block == self.block_in_consensus:
            self.commit_messages.add(from_node_id)

    def has_enough_prepares(self, f, total_nodes):
        """
        Check if this node has at least 2f+1 PREPARE messages (including itself).
        """
        return len(self.prepare_messages) >= (2*f + 1)

    def has_enough_commits(self, f, total_nodes):
        """
        Check if this node has at least 2f+1 COMMIT messages.
        """
        return len(self.commit_messages) >= (2*f + 1)

def run_pbft_round(nodes, block, f):
    """
    Runs one round of PBFT among the given 'nodes' (a list of PBFTNode objects).
    'f' is the maximum number of faulty nodes PBFT can tolerate.
    
    Steps:
      1) Pre-Prepare from primary
      2) Prepare phase
      3) Commit phase
    Returns True if block is committed by all correct nodes, False otherwise.
    """
    n = len(nodes)
    primary_node = next((node for node in nodes if node.is_primary), None)
    if not primary_node:
        raise ValueError("No primary node found!")
    
    # --- Phase 1: Pre-Prepare ---
    # Primary broadcasts a pre-prepare message with the block
    for node in nodes:
        if node != primary_node:
            node.receive_preprepare(block, primary_node.node_id)
            node.block_in_consensus = block
    
    # --- Phase 2: Prepare ---
    # Each node that received the pre-prepare now sends a PREPARE to all others
    for sender in nodes:
        if sender.preprepare_received or sender.is_primary:
            # In real PBFT, the primary also sends a PREPARE for its own block
            for receiver in nodes:
                # The sender sends a PREPARE message to the receiver
                receiver.receive_prepare(sender.node_id, block)
    
    # Now each node checks if it has 2f+1 PREPARE messages
    # Those that do will send COMMIT
    for node in nodes:
        if node.has_enough_prepares(f, n):
            # broadcast COMMIT
            for receiver in nodes:
                receiver.receive_commit(node.node_id, block)
    
    # --- Phase 3: Commit ---
    # Each node that gets 2f+1 COMMIT messages finalizes the block
    all_committed = True
    for node in nodes:
        if not node.has_enough_commits(f, n):
            all_committed = False
    
    return all_committed