from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# ✅ Import routers
from backend.routers import chat, search, recommend, itinerary

app = FastAPI(
    title="AI Travel Intelligence API",
    version="1.0"
)

# ✅ CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Health check
@app.get("/health")
def health():
    return {"status": "ok"}


# =========================
# ✅ ROUTERS (PREFIX ONLY HERE)
# =========================
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])
app.include_router(search.router, prefix="/api/search", tags=["Travel"])
app.include_router(itinerary.router, prefix="/api/itinerary", tags=["Travel"])
app.include_router(recommend.router, prefix="/api/recommend", tags=["Travel"])
