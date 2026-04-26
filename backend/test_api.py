import requests, os, time
from dotenv import load_dotenv
load_dotenv("../.env")
key = os.getenv("API_KEY")

for model in ["meta/llama-3.2-1b-instruct", "meta/llama-3.2-3b-instruct", "google/gemma-3n-e2b-it"]:
    start = time.time()
    try:
        r = requests.post(
            "https://integrate.api.nvidia.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json={"model": model, "messages": [{"role": "user", "content": "Say hello"}], "temperature": 0.1, "max_tokens": 20},
            timeout=30
        )
        elapsed = round(time.time() - start, 2)
        print(f"{model}: {r.status_code} in {elapsed}s")
        if r.status_code == 200:
            content = r.json()["choices"][0]["message"]["content"]
            print(f"  Reply: {content[:60]}")
            break
    except Exception as e:
        print(f"{model}: FAILED - {e}")
