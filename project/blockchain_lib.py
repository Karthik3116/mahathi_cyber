# blockchain_lib.py
import hashlib
import time
import json

class MerkleTree:
    def __init__(self):
        self.leaves = []

    def add_leaf(self, data):
        self.leaves.append(data)
        return self.calculate_root()

    def calculate_root(self):
        if not self.leaves: return ""
        temp = [hashlib.sha256(str(x).encode()).hexdigest() for x in self.leaves]
        while len(temp) > 1:
            new_level = []
            for i in range(0, len(temp), 2):
                if i+1 < len(temp):
                    combined = temp[i] + temp[i+1]
                    new_level.append(hashlib.sha256(combined.encode()).hexdigest())
                else:
                    new_level.append(temp[i])
            temp = new_level
        return temp[0]

class Block:
    def __init__(self, index, data, previous_hash):
        self.index = index
        self.timestamp = time.time()
        self.data = data 
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]
        self.merkle_tree = MerkleTree()

    def create_genesis_block(self):
        return Block(0, "GENESIS_BLOCK", "0")

    def get_latest_block(self):
        return self.chain[-1]

    def add_policy(self, policy_text):
        merkle_root = self.merkle_tree.add_leaf(policy_text)
        prev_block = self.get_latest_block()
        new_block = Block(prev_block.index + 1, merkle_root, prev_block.hash)
        self.chain.append(new_block)
        return new_block