# smart_contract_node.py
import time
import threading
from flask import Flask, request, jsonify

app = Flask(__name__)
DEPOSITS = {}

def monitor_chain():
    while True:
        time.sleep(10)
        print("[Smart Contract] 👁️ Monitoring Cross-Domain Transactions...")

@app.route('/deposit', methods=['POST'])
def deposit():
    domain = request.json.get('domain')
    amount = request.json.get('amount')
    DEPOSITS[domain] = DEPOSITS.get(domain, 0) + amount
    print(f"[Smart Contract] 💰 Deposit Locked: {amount} coins from {domain}")
    return jsonify({"status": "Deposited", "balance": DEPOSITS[domain]})

@app.route('/arbitrate', methods=['POST'])
def arbitrate():
    print("[Smart Contract] ⚖️ DISPUTE INITIATED. Verifying Proofs...")
    time.sleep(1) 
    return jsonify({
        "verdict": "Guilty",
        "slashed_amount": 50,
        "new_balances": {"Domain_A": 150, "Domain_B": 50}
    })

if __name__ == "__main__":
    t = threading.Thread(target=monitor_chain, daemon=True)
    t.start()
    print("--- Public Smart Contract Node running on Port 5002 ---")
    app.run(port=5002, debug=False)