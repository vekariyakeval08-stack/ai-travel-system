from fastapi import APIRouter, HTTPException
import weaviate
import requests
import time
import os
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from backend.schemas import TravelQuery, AIResponse
from langchain_openai import ChatOpenAI

load_dotenv()

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")

router = APIRouter()

print("🔌 Loading AI Brain (Meta LLaMA) and Database...")

client = weaviate.Client("http://localhost:8080")
embed_model = SentenceTransformer('all-MiniLM-L6-v2')

# 🧠 Memory
session_memory = {}

# ✅ NVIDIA LLM
llm = ChatOpenAI(
    model="meta/llama-3-70b-instruct",
    openai_api_key=NVIDIA_API_KEY,
    openai_api_base="https://integrate.api.nvidia.com/v1",
    temperature=0.7
)

# ✈️ Flight API
def get_real_flight_prices(origin="BOM", destination="DEL"):
    if not RAPIDAPI_KEY:
        return "Error: RAPIDAPI_KEY missing."

    url = "https://skyscanner44.p.rapidapi.com/search-extended"

    querystring = {
        "adults": "1",
        "origin": origin,
        "destination": destination,
        "departureDate": "2026-05-20"
    }

    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": "skyscanner44.p.rapidapi.com"
    }

    try:
        response = requests.get(url, headers=headers, params=querystring)
        if response.status_code == 200:
            return str(response.json())[:500]
        return f"Flight API Error: {response.status_code}"
    except Exception as e:
        return f"API Error: {e}"

# 🚀 MAIN API
@router.post("/", response_model=AIResponse)
async def search_destinations(query: TravelQuery):
    try:
        start_time = time.time()

        question = query.question
        session_id = query.session_id
        question_lower = question.lower()

        if session_id not in session_memory:
            session_memory[session_id] = []

        past_chat = "\n".join(session_memory[session_id][-4:])

        # ✈️ Flight route
        if "flight" in question_lower or "price" in question_lower:

            flight_data = get_real_flight_prices()

            prompt = f"""
You are a travel assistant.

Previous Chat:
{past_chat}

Flight Data:
{flight_data}

Question:
{question}

Answer clearly.
"""

            response = llm.invoke(prompt)
            answer = response.content
            sources = [{"name": "Flight API", "country": "Global"}]

        # 🔍 RAG route
        else:
            vector = embed_model.encode(question).tolist()

            results = (
                client.query.get("Destination", ["name", "country", "description"])
                .with_near_vector({"vector": vector})
                .with_limit(3)
                .do()
            )

            docs = results.get("data", {}).get("Get", {}).get("Destination", [])

            context = "\n".join([
                f"{d['name']} ({d['country']}): {d['description']}"
                for d in docs
            ])

            prompt = f"""
You are a travel assistant.

Previous Chat:
{past_chat}

Context:
{context}

Question:
{question}

Answer properly.
"""

            response = llm.invoke(prompt)
            answer = response.content
            sources = [{"name": d["name"], "country": d["country"]} for d in docs]

        # 💾 Save memory
        session_memory[session_id].append(f"User: {question}")
        session_memory[session_id].append(f"AI: {answer}")

        return {
            "status": "success",
            "answer": answer,
            "sources": sources,
            "time_seconds": round(time.time() - start_time, 2)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))