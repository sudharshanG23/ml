import requests

url = "http://127.0.0.1:8000/customer"

payload = {
    "customer_id": "18074",
    "timestamp": "2025-10-01T10:00:00"
}

response = requests.post(url, json=payload)

print("Status:", response.status_code)
print(response.json())
