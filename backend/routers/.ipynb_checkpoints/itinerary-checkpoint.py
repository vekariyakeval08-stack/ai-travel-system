from fastapi import APIRouter, HTTPException
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os

from backend.schemas import ItineraryQuery, ItineraryResponse

router = APIRouter()

load_dotenv()

# ✅ NVIDIA LLM
def get_llm():
    return ChatOpenAI(
        model="deepseek-ai/deepseek-v3",
        openai_api_key=os.getenv("NVIDIA_API_KEY"),
        openai_api_base="https://integrate.api.nvidia.com/v1",
        temperature=0.4
    )


@router.post("/", response_model=ItineraryResponse)
async def generate_itinerary(query: ItineraryQuery):
    try:
        llm = get_llm()

        prompt = f"""
Create a detailed {query.days}-day travel itinerary for {query.destination}.

Rules:
- Day-wise plan
- Include places, food, activities
- Keep it clear and structured
"""

        result = llm.invoke(prompt)

        return {
            "itinerary_plan": result.content
        }

    except Exception as e:
        print("❌ Itinerary Error:", str(e))
        raise HTTPException(status_code=500, detail=str(e))