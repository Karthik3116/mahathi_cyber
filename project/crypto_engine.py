# crypto_engine.py
import sys
import hashlib
from secrets import randbelow
from py_ecc.bn128 import G1, G2, multiply, add, pairing, neg, Z1

# FIX: Increase recursion limit for Bilinear Pairings
sys.setrecursionlimit(5000)
ORDER = 21888242871839275222246405745257275088548364400416034343698204186575808495617

class RealPCE:
    """
    Implements ECC-ElGamal PCE for Authentication only.
    No file encryption happens here anymore.
    """
    
    @staticmethod
    def key_gen():
        sk = randbelow(ORDER)
        pk = multiply(G1, sk)
        return sk, pk

    @staticmethod
    def map_to_point(message_string):
        h = int.from_bytes(hashlib.sha256(message_string.encode()).digest(), 'big')
        return multiply(G1, h % ORDER)

    @staticmethod
    def encrypt_pce(pk, message_string):
        """
        Generates a Zero-Knowledge Proof (Ciphertext) verifying the sender.
        Returns (C1, C2, C3, C4) tuple.
        """
        Pm = RealPCE.map_to_point(message_string)
        r = randbelow(ORDER)
        a = randbelow(ORDER)
        
        # C1 = Pm + rP
        C1 = add(Pm, multiply(pk, r))
        # C2 = rG
        C2 = multiply(G1, r)
        # C3 = aH
        C3 = multiply(G2, a)
        # C4 = arH
        C4 = multiply(G2, (a * r) % ORDER)
        
        return (C1, C2, C3, C4)