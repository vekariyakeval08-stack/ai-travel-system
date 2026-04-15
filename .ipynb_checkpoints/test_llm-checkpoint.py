import requests
import json
import time

print("🧠 Waking up Mistral LLM (checking Ollama server)...")

url = "http://localhost:11434/api/generate"
payload = {
    "model": "mistral",
    "prompt": "You are a travel assistant. Give me one quick, one-sentence travel tip for visiting Japan.",
    "stream": False # We want the whole response at once, not streamed word-by-word
}

start_time = time.time()

try:
    response = requests.post(url, json=payload)
    response.raise_for_status() # Check for HTTP errors
    
    data = response.json()
    end_time = time.time()
    
    print("\n✅ SUCCESS! Mistral is online and talking.")
    print(f"⏱️ Time to generate: {round(end_time - start_time, 2)} seconds\n")
    print("🤖 Mistral says:")
    print(f'"{data["response"]}"\n')

except requests.exceptions.ConnectionError:
    print("\n❌ ERROR: Could not connect to Ollama.")
    print("Please make sure the Ollama app is open and running in the background!")
except Exception as e:
    print(f"\n❌ Unexpected error: {e}")