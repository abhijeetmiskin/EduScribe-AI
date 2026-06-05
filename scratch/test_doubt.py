import requests
import json

def test_doubt():
    url = "http://127.0.0.1:8000/ask-doubt"
    payload = {
        "question": "What is a PLL and where is it used?",
        "transcript": "A Phase-Locked Loop (PLL) is a control system that generates an output signal whose phase is related to the phase of an input signal. PLLs are widely used in radio, telecommunications, computers and other electronic applications to stabilize, modulate, demodulate, filter, or recover a signal from a noisy communications channel.",
        "history": []
    }
    
    try:
        response = requests.post(url, json=payload)
        print("Status Code:", response.status_code)
        print("Response JSON:")
        print(json.dumps(response.json(), indent=2))
    except Exception as e:
        print("Error connecting to server:", e)

if __name__ == "__main__":
    test_doubt()
