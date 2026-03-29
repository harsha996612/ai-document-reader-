import requests
import json

BASE_URL = "http://127.0.0.1:8000/api"

def run_tests():
    sample_text = "LLaMA is a family of autoregressive large language models released by Meta. RAG stands for Retrieval-Augmented Generation."
    with open("sample.txt", "w") as f:
        f.write(sample_text)
        
    with open("sample.txt", "rb") as f:
        upload_res = requests.post(f"{BASE_URL}/upload/", files={"file": f})
    print(upload_res.json())
    
    query_payload = {"query": "What does RAG stand for?"}
    query_res = requests.post(f"{BASE_URL}/query/", json=query_payload)
    print(json.dumps(query_res.json(), indent=2))
    
if __name__ == "__main__":
    run_tests()
