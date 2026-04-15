from fastapi import APIRouter, HTTPException
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os

from backend.schemas import RecommendQuery, RecommendResponse

router = APIRouter()

load_dotenv()

# ✅ NVIDIA LLM
def get_llm():
    return ChatOpenAI(
        model="deepseek-ai/deepseek-v3",
        openai_api_key=os.getenv("NVIDIA_API_KEY"),
        openai_api_base="https://integrate.api.nvidia.com/v1",
        temperature=0.5
    )


@router.post("/", response_model=RecommendResponse)
async def get_recommendations(query: RecommendQuery):
    try:
        llm = get_llm()

        interests = ", ".join(query.interests)

        prompt = f"""
Suggest 3 travel destinations.

User Interests: {interests}
Budget: {query.budget}

Give:
- Destination name
- Why it's suitable
- Estimated cost level
"""

        result = llm.invoke(prompt)

        return {
            "recommendations": result.content
        }

    except Exception as e:
        print("❌ Recommendation Error:", str(e))
        raise HTTPException(status_code=500, detail=str(e))