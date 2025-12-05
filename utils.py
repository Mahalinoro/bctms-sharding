from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.backends import default_backend

def verify_certificate(signature_hex, certificate, ta_public_key):
    # to be modified later as we add more details
    try:
        ta_public_key.verify(
            bytes.fromhex(signature_hex),
            certificate.encode(),
            ec.ECDSA(hashes.SHA256())
        )
        return True
    except InvalidSignature:
        return False

def verify_message(signature_hex, message, certificate, sender_public_key):
    sender_public_key_pem = certificate.get("public_key").encode()
    sender_public_key = serialization.load_pem_public_key(sender_public_key_pem, default_backend())
    
    try:
        sender_public_key.verify(
            bytes.fromhex(signature_hex),
                message.encode(),
                ec.ECDSA(hashes.SHA256())
            )
        return True
    except InvalidSignature:
        return False

