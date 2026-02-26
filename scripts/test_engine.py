import requests
import time

def test_risk_engine():
    url = "http://localhost:5001/api/risk/evaluate"
    payload = {
        "v_e": 25.0,
        "v_e_sigma": 0.5,
        "v_rel": -10.0, # Rapidly approaching
        "d": 30.0,
        "d_sigma": 0.5,
        "tau": 1.5,
        "tau_sigma": 0.2,
        "weather": "rain"
    }
    
    try:
        response = requests.post(url, json=payload)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Error connecting to server: {e}")

if __name__ == "__main__":
    test_risk_engine()
