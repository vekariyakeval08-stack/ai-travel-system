from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.memory_service import get_chat_response, get_memory

router = APIRouter(tags=["Chat"])


class ChatQuery(BaseModel):
    session_id: str
    question: str


class ChatResponse(BaseModel):
    answer: str
    is_new_session: bool


@router.post("", response_model=ChatResponse)
def chat(query: ChatQuery):
    try:
        return get_chat_response(
            session_id=query.session_id,
            question=query.question
        )
    except Exception as e:
        print("🔥 ERROR IN CHAT:", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/memory")
def memory(session_id: str):
    try:
        return {
            "session_id": session_id,
            "history": get_memory(session_id)
        }
    except Exception as e:
        print("🔥 MEMORY ERROR:", e)
        raise HTTPException(status_code=500, detail=str(e))