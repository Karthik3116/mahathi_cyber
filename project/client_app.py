# client_app.py
import requests
import base64
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

DOMAIN_A = "http://127.0.0.1:5000"
DOMAIN_B = "http://127.0.0.1:5001"
SC = "http://127.0.0.1:5002"

@app.route('/')
def index():
    return render_template('dashboard.html')

@app.route('/api/status', methods=['GET'])
def get_status():
    status = {"a": "Offline", "b": "Offline", "sc": "Offline", "chain_height": 0}
    try: 
        if requests.get(f"{DOMAIN_A}/info", timeout=0.2).ok: status['a'] = "Online"
    except: pass
    try: 
        r = requests.get(f"{DOMAIN_B}/info", timeout=0.2).json()
        status['b'] = "Online"
        status['chain_height'] = r['chain_length']
    except: pass
    try: 
        requests.post(f"{SC}/deposit", json={"domain":"T","amount":0}, timeout=0.2)
        status['sc'] = "Online"
    except: pass
    return jsonify(status)

@app.route('/api/upload', methods=['POST'])
def upload():
    f = request.files['file']
    filename = f.filename
    content = base64.b64encode(f.read()).decode('utf-8')
    
    try:
        requests.post(f"{DOMAIN_B}/upload_file", json={
            "filename": filename, "content": content
        })
        return jsonify({"status": "success", "msg": f"File '{filename}' stored in Domain B Cloud."})
    except Exception as e:
        return jsonify({"status": "error", "msg": str(e)})

@app.route('/api/actions', methods=['POST'])
def actions():
    action = request.json.get('action')
    
    if action == 'deposit':
        try:
            requests.post(f"{SC}/deposit", json={"domain": "DomA", "amount": 100})
            requests.post(f"{SC}/deposit", json={"domain": "DomB", "amount": 100})
            return jsonify({"status": "success", "msg": "Funds Locked (200 Coins)."})
        except: return jsonify({"status": "error", "msg": "Connection Failed"})

    if action == 'register':
        requests.post(f"{DOMAIN_B}/register_policy", json={"policy": "PERMIT_MAP_DOWNLOAD"})
        return jsonify({"status": "success", "msg": "Policy Mined to Blockchain."})

    if action == 'request':
        malicious = request.json.get('malicious')
        if malicious:
            res = requests.post(f"{SC}/arbitrate", json={"claimant": "A"}).json()
            return jsonify({"status": "dispute", "verdict": res})
        else:
            try:
                resp = requests.post(f"{DOMAIN_B}/request_data", json={"policy": "PERMIT_MAP_DOWNLOAD"})
                data = resp.json()
                
                if 'file_data' in data:
                    return jsonify({
                        "status": "success",
                        "file_data": data['file_data'],
                        "filename": data['filename'],
                        "pce_proof": data['pce_ciphertext'][0][0][:20] + "..."
                    })
                else:
                    return jsonify({"status": "error", "msg": data.get("error", "Unknown error")})
            except Exception as e:
                return jsonify({"status": "error", "msg": str(e)})

    return jsonify({"error": "Invalid"})

if __name__ == "__main__":
    print("--- Dashboard running on Port 8000 ---")
    app.run(port=8000, debug=True)