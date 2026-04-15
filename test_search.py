import weaviate
import json
from sentence_transformers import SentenceTransformer

print("🧠 Loading AI Model...")
model = SentenceTransformer('all-MiniLM-L6-v2')
client = weaviate.Client("http://localhost:8080")

def search_destinations(user_query):
    print(f"\n🔍 Searching Destinations for: '{user_query}'")
    query_vector = model.encode(user_query).tolist()
    
    # Ask Weaviate to find the closest matching vectors
    response = (
        client.query
        .get("Destination", ["name", "country", "description"])
        .with_near_vector({"vector": query_vector})
        .with_limit(2)
        .do()
    )
    
    results = response['data']['Get']['Destination']
    for res in results:
        print(f"📍 {res['name']}, {res['country']}")

def search_visa_rules(user_query):
    print(f"\n🛂 Searching Visa Rules for: '{user_query}'")
    query_vector = model.encode(user_query).tolist()
    
    response = (
        client.query
        .get("VisaRule", ["country", "policy_text"])
        .with_near_vector({"vector": query_vector})
        .with_limit(1)
        .do()
    )
    
    results = response['data']['Get']['VisaRule']
    for res in results:
        print(f"🏛️ Country: {res['country']}")
        # Print just the first 200 characters of the rule
        print(f"📜 Rule Snippet: {res['policy_text'][:200]}...\n")

if __name__ == "__main__":
    # Notice we are NOT using the word "beach" or "ocean" in the first query
    search_destinations("I want to go somewhere with sand and waves to relax")
    
    search_visa_rules("Do I need a visa to enter Thailand?")