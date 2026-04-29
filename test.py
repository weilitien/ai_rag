import requests

url = "http://127.0.0.1:8000/ask"

data = {
    "question": "What is RAG?",
    "top_k": 3
}

res = requests.post(url, json=data)
print(res.json())
