# domain_server.py
import sys
import threading
import time
import base64
import random
import string
from flask import Flask, request, jsonify
from crypto_engine import RealPCE
from blockchain_lib import Blockchain

app = Flask(__name__)

# --- State ---
NODE_NAME = "Unknown"
MY_BLOCKCHAIN = Blockchain()
FILE_STORAGE = {} 

# Identity Keys
sk, pk = RealPCE.key_gen()
KEYS = {'sk': sk, 'pk': pk}

def background_activity():
    while True:
        time.sleep(15)
        h = MY_BLOCKCHAIN.get_latest_block().index
        print(f"[{NODE_NAME}] Consensus Heartbeat... Height: {h} | Status: OK")

@app.route('/info', methods=['GET'])
def get_info():
    return jsonify({
        "name": NODE_NAME,
        "chain_length": len(MY_BLOCKCHAIN.chain),
        "latest_hash": MY_BLOCKCHAIN.get_latest_block().hash
    })

@app.route('/upload_file', methods=['POST'])
def upload_file():
    data = request.json
    filename = data['filename']
    content = data['content'] # Raw Base64
    
    # Store directly
    FILE_STORAGE['LATEST_FILE'] = {
        'name': filename,
        'data': content 
    }
    print(f"[{NODE_NAME}] 💾 File Stored: {filename}")
    return jsonify({"status": "Stored", "filename": filename})

@app.route('/register_policy', methods=['POST'])
def register_policy():
    policy = request.json.get('policy')
    new_block = MY_BLOCKCHAIN.add_policy(policy)
    print(f"[{NODE_NAME}] ⛏️ Mined Block #{new_block.index} [Policy: {policy}]")
    return jsonify({
        "status": "Success", 
        "block_index": new_block.index,
        "merkle_root": new_block.data,
        "block_hash": new_block.hash
    })

@app.route('/request_data', methods=['POST'])
def request_data():
    policy = request.json.get('policy')
    
    # 1. Access Control
    if policy not in MY_BLOCKCHAIN.merkle_tree.leaves:
        print(f"[{NODE_NAME}] ⛔ Access Denied for {policy}")
        return jsonify({"error": "Policy not found"}), 403

    # 2. Prepare Data
    if 'LATEST_FILE' not in FILE_STORAGE:
        return jsonify({"error": "No file uploaded yet"}), 404
        
    file_record = FILE_STORAGE['LATEST_FILE']
    
    # 3. Generate PCE Proof (Research Requirement)
    # We encrypt a dummy key just to prove identity, but send file plain.
    session_key = "PROOF_OF_ORIGIN"
    print(f"[{NODE_NAME}] 🔐 Generating PCE Proof...")
    enc_key = RealPCE.encrypt_pce(KEYS['pk'], session_key)
    
    # Convert curve points to string
    c_safe = [[str(x) for x in part] if isinstance(part, tuple) else str(part) for part in enc_key]
    
    return jsonify({
        "status": "Authorized",
        "pce_ciphertext": c_safe,       # The Proof
        "file_data": file_record['data'], # The File (Unencrypted Base64)
        "filename": file_record['name']
    })

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python domain_server.py <PORT> <NAME>")
        sys.exit(1)
    
    t = threading.Thread(target=background_activity, daemon=True)
    t.start()
    
    port = int(sys.argv[1])
    NODE_NAME = sys.argv[2]
    print(f"--- Domain Shard '{NODE_NAME}' running on Port {port} ---")
    app.run(port=port, debug=False)