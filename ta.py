import json
import hashlib
import datetime
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.backends import default_backend

from shard import get_shard_location

class TrafficAuthority:
    def __init__(self, name: str):
        self.name = name
        self.private_key = ec.generate_private_key(ec.SECP256R1(), default_backend())
        self.public_key = self.private_key.public_key()
    
    def issue_certificate(self, vehicle, shards, trust_level = 0.5):
        x, y = vehicle.position
        shard_assigned = get_shard_location(x, y, shards)
        vehicle.shard = shard_assigned

        cert_data = {
            "vid": vehicle.vid,
            "issuer_name": self.name,
            "trust_score": trust_level,
            "shard_assigned": vehicle.shard,
            "timestamp": datetime.datetime.now().timestamp(),
            "public_key": vehicle.get_public_key_pem().decode()
        }

        cert_data_str = json.dumps(cert_data, sort_keys=True)
        # # add transaction id simulatin blockchain transaction hash [to be added later once blockchain is implemented]
        # # transaction_id = hashlib.sha256(cert_data_str.encode()).hexdigest()
        # # cert_data["transaction_id"] = transaction_id
        # # vehicle.cert_ref = transaction_id
        # vehicle.trust_level = trust_level

        # cert_data["signature"] = signature.hex()
        # vehicle.cert = cert_data

        return cert_data_str

    def sign_certificate(self, certificate):
        return self.private_key.sign(
            certificate.encode(),
            ec.ECDSA(hashes.SHA256())
        ).hex()


    