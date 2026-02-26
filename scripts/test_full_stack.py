import requests

def test_full_stack():
    # Calling the API Gateway instead of the engine directly
    url = "http://localhost:8080/api/risk/evaluate"
    payload = {
        "v_e": 30.0,
        "v_e_sigma": 0.5,
        "v_rel": -15.0, # High risk
        "d": 20.0,
        "d_sigma": 0.5,
        "tau": 1.5,
        "tau_sigma": 0.2,
        "weather": "snow"
    }
    
    try:
        print(f"Testing API Gateway at {url}...")
        response = requests.post(url, json=payload)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_full_stack()
