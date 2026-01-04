# run_exact_tech.py
import subprocess
import time
import requests
import sys

# Paths
PYTHON_EXEC = sys.executable
URL_A = "http://127.0.0.1:5000"
URL_B = "http://127.0.0.1:5001"
URL_SC = "http://127.0.0.1:5002"

def start_network():
    print("[1] Booting up Zero-Trust Architecture...")
    p1 = subprocess.Popen([PYTHON_EXEC, "domain_server.py", "5000", "Domain_A"], 
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    p2 = subprocess.Popen([PYTHON_EXEC, "domain_server.py", "5001", "Domain_B"], 
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    p3 = subprocess.Popen([PYTHON_EXEC, "smart_contract_node.py"], 
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    time.sleep(5) # Wait for network init
    return [p1, p2, p3]

def run_zt_protocol():
    print("\n[2] --- Initializing Trust & Deposits ---")
    # Both domains deposit coins into Smart Contract [cite: 511]
    requests.post(f"{URL_SC}/deposit", json={"domain": "Domain_A", "amount": 100})
    requests.post(f"{URL_SC}/deposit", json={"domain": "Domain_B", "amount": 100})
    print("    Deposits Locked in Smart Contract.")

    print("\n[3] --- Phase: Cross-Domain Policy Registration ---")
    policy = "ALLOW_USER_A_ACCESS_DRONE_DATA"
    
    # 1. Register in Local Chains
    resp_b = requests.post(f"{URL_B}/register_policy", json={"policy": policy}).json()
    print(f"    Domain B Mined Block #{resp_b['block_index']} (Hash: {resp_b['block_hash'][:15]}...)")
    
    # In full protocol, they would exchange Merkle Roots here [cite: 514]
    
    print("\n[4] --- Phase: Data Access (PCE) ---")
    # 2. Request Data
    try:
        data_resp = requests.post(f"{URL_B}/request_data", json={"policy": policy})
        
        if data_resp.status_code == 200:
            cipher = data_resp.json()['ciphertext']
            print("    [SUCCESS] PCE Ciphertext Received.")
            print(f"    C1 Component: {str(cipher[0])[:40]}...")
            print("    (This is real BN128 Elliptic Curve Data)")
        else:
            print("    [ERROR] Data Access Failed.")
            
            # --- TRIGGER PASSIVE PATH (Dispute) --- [cite: 518]
            print("\n[!] Data missing! Triggering Smart Contract Arbitration...")
            dispute = requests.post(f"{URL_SC}/arbitrate", json={
                "claimant": "Domain_A",
                "defendant": "Domain_B",
                "proof": "MERKLE_PROOF_XYZ"
            }).json()
            
            print(f"    [ARBITRATION] Verdict: {dispute['verdict']}")
            print(f"    New Balances: {dispute['new_balances']}")

    except Exception as e:
        print(f"    Connection Error: {e}")

def cleanup(procs):
    print("\n[5] Shutting down network nodes...")
    for p in procs:
        p.terminate()

if __name__ == "__main__":
    procs = start_network()
    try:
        run_zt_protocol()
    finally:
        cleanup(procs)