

from langchain_community.chat_message_histories import RedisChatMessageHistory
from langchain_openai import ChatOpenAI
from backend.services.search_service import search_places
import os
from dotenv import load_dotenv

# ✅ Load environment variables
load_dotenv()

REDIS_URL = os.getenv("REDIS_URL")
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")

if not NVIDIA_API_KEY:
    raise Exception("❌ NVIDIA_API_KEY not found in .env")

if not REDIS_URL:
    raise Exception("❌ REDIS_URL not found in .env")


# ✅ LLM Setup (NVIDIA Mixtral)
def get_llm():
    return ChatOpenAI(
        model="meta/llama3-70b-instruct",
        openai_api_key=NVIDIA_API_KEY,
        openai_api_base="https://integrate.api.nvidia.com/v1",
        temperature=0.7
    )


# ✅ MAIN CHAT FUNCTION
def get_chat_response(session_id: str, question: str):
    try:
        llm = get_llm()

        # 🔥 Redis memory
        chat_history = RedisChatMessageHistory(
            session_id=session_id,
            url=REDIS_URL
        )

        # ✅ Convert history to text
        history = "\n".join([msg.content for msg in chat_history.messages])

        # ✅ Get travel data
        search_results = search_places(question)

        # 🔥 FINAL PROMPT
        prompt = f"""
You are an AI travel assistant.

Use the conversation history and travel data to give helpful, friendly, and structured responses.

Previous Conversation:
{history}

User Question:
{question}

Travel Data:
{search_results}

Answer in this format:
- 🌍 Places to Visit
- 🏨 Hotels
- 💡 Tips (if relevant)
"""

        # ✅ LLM response
        response = llm.invoke(prompt)

        # ✅ Save conversation to Redis
        chat_history.add_user_message(question)
        chat_history.add_ai_message(response.content)

        return {
            "answer": response.content,
            "is_new_session": len(chat_history.messages) <= 2
        }

    except Exception as e:
        print("🔥 ERROR in get_chat_response:", e)
        raise Exception(str(e))


# ✅ MEMORY FETCH API
def get_memory(session_id: str):
    try:
        chat_history = RedisChatMessageHistory(
            session_id=session_id,
            url=REDIS_URL
        )

        return [msg.content for msg in chat_history.messages]

    except Exception as e:
        print("🔥 ERROR in get_memory:", e)
        return []