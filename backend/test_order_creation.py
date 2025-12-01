import requests
import json

API_URL = "http://localhost:8000"

def test_create_order():
    print(f"Testing connection to {API_URL}...")
    
    # 1. Check Health
    try:
        resp = requests.get(f"{API_URL}/health")
        print(f"Health Check: {resp.status_code} - {resp.json()}")
    except Exception as e:
        print(f"Health Check Failed: {e}")
        return

    # 2. Test Create Order
    payload = {
        "telegram_id": "123456789",
        "items": [
            {
                "producto": "Test Burger",
                "emoji": "🍔",
                "precio_unitario": 50.0,
                "cantidad": 1,
                "subtotal": 50.0,
                "observaciones": "Test Order"
            }
        ],
        "total": 50.0,
        "metodo_pago": "efectivo",
        "direccion": "Test Address",
        "latitud": -17.3938,
        "longitud": -66.1570
    }

    print("\nSending Create Order Request...")
    try:
        response = requests.post(f"{API_URL}/pedidos/", json=payload)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 201:
            print("SUCCESS: Order created successfully.")
            print(response.json())
        elif response.status_code == 401:
            print("FAILURE: 401 Unauthorized. The endpoint requires authentication.")
        else:
            print(f"FAILURE: Unexpected status code. Response: {response.text}")
    except Exception as e:
        print(f"Request Failed: {e}")

if __name__ == "__main__":
    test_create_order()
