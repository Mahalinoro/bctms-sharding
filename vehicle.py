import math
from random import *
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.backends import default_backend
import numpy as np
from trust import posterior_probability_of_event

np.random.seed(42)

class Vehicle:
    def __init__(self, vid, position_x, position_y, speed):
        self.vid = vid
        # self.private_key = ec.generate_private_key(ec.SECP256R1(), default_backend())
        # self.public_key = self.private_key.public_key()
        # self.cert = None
        # self.cert_ref = None
        self.trust_level = np.random.uniform(0.7, 0.8)
        # self.shard = None
        self.position_x = position_x
        self.position_y = position_y
        self.speed = speed
        self.is_misbehaving = False
        self.is_malicious = False

    # def get_public_key_pem(self):
    #     return self.public_key.public_bytes(
    #         encoding=serialization.Encoding.PEM,
    #         format=serialization.PublicFormat.SubjectPublicKeyInfo
    #     )

    # def sign_message(self, message):
    #     return self.private_key.sign(
    #         message.encode(),
    #         ec.ECDSA(hashes.SHA256())
    #     ).hex()

    def send_query_message(self):
        return f"Vehicle {self.vid} querying event."
        # signature = self.sign_message(message)
        # return recipient.receive_query_message(message, signature, self.cert)
    
    def receive_query_message(self):
        return "received query message"

    def generate_message_credibility_rating(self, d, w):
        return self.trust_level * math.exp(-w*d)
       
    def summarize_feedback(self, credibility_ratings, prior_probabilities_event):
        post = posterior_probability_of_event(credibility_ratings, prior_probabilities_event)
        return post
    
    def generate_feedback_rating(self, post, cred, mess):
    # If the vehicle generating feedback is misbehaving, invert the expected outcome.
        if self.is_malicious:
            # Invert the rating logic: if the posterior is high (>=0.6), a "correct" message (mess == 1)
            # would normally yield +1, but since this vehicle is misbehaving, it might deliberately invert it.
            if post >= 0.6:
                return 1 if mess == 1 else -1
            else:
                return -1 if mess == 1 else 1
        else:
            # For genuine behavior, use the original logic.
            if post >= 0.6:
                return -1 if mess == 1 else 1
            else:
                return 1 if mess == 1 else -1
        

    

