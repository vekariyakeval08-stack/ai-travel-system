import weaviate
import requests
import time
from sentence_transformers import SentenceTransformer

print("🔌 Connecting infrastructure (Pure Python Mode)...")
client = weaviate.Client("http://localhost:8080")
model = SentenceTransformer('all-MiniLM-L6-v2')

def generate_with_ollama(prompt_text):
    """Sends the giant prompt to your local Mistral brain."""
    url = "http://localhost:11434/api/generate"
    payload = {"model": "mistral", "prompt": prompt_text, "stream": False}
    response = requests.post(url, json=payload)
    
    # Get the raw data back from Ollama
    data = response.json()
    
    # If Ollama didn't give us a 'response', print the exact error!
    if "response" not in data:
        print(f"\n❌ OLLAMA ERROR: {data}")
        return "Could not generate answer."
        
    return data["response"]

def evaluate_query(query_text):
    print(f"\n🧪 Testing: '{query_text}'")
    start = time.time()
    
    # 1. RETRIEVE: Convert query to vector and search Weaviate
    query_vector = model.encode(query_text).tolist()
    search_results = (
        client.query
        .get("Destination", ["name", "country", "description"])
        .with_near_vector({"vector": query_vector})
        .with_limit(3)
        .do()
    )
    
    # Extract the documents from the database response
    retrieved_docs = search_results.get('data', {}).get('Get', {}).get('Destination', [])
    
    # 2. AUGMENT: Build the context block from the database records
    context = ""
    for doc in retrieved_docs:
        context += f"- {doc['name']} ({doc['country']}): {doc['description']}\n"
        
    # 3. GENERATE: Build the strict prompt and send to Mistral
    final_prompt = f"""You are an expert AI travel assistant. 
    Use the following pieces of context from our database to answer the user's question. 
    If the answer isn't in the context, strictly say "I don't have enough data to answer that." 
    Do not hallucinate or make up places.

    Database Context: 
    {context}

    User Question: {query_text}

    Answer:"""
    
    answer = generate_with_ollama(final_prompt)
    end = time.time()
    
    # Print the results and the cited sources
    print(f"⏱️ Time: {round(end - start, 2)}s")
    print(f"🤖 Response:\n{answer}")
    print("\n📚 Sources Cited:")
    if not retrieved_docs:
        print("   - No matching database records found.")
    for doc in retrieved_docs:
        print(f"   - {doc['name']} ({doc['country']})")
    print("-" * 50)

# --- Automated Evaluation Batch ---
if __name__ == "__main__":
    test_queries = [
        "I want a warm beach vacation in Southeast Asia.",
        "Do you have any recommendations for a luxury resort on Mars?", # The Trick Question
        "Where is a good place for skiing and winter sports?"
    ]

    print("\n🚀 STARTING DAY 5 STRESS TEST...")
    for q in test_queries:
        evaluate_query(q)