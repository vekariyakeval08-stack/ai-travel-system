from fastapi import APIRouter, HTTPException
import weaviate
from sentence_transformers import SentenceTransformer
from backend.schemas import SearchQuery, SearchResponse, SourceDocument

router = APIRouter()

# ✅ Connect Weaviate
try:
    client = weaviate.Client(url="http://localhost:8080")
except Exception as e:
    print("❌ Weaviate connection failed:", e)

# ✅ Load embedding model
model = SentenceTransformer('all-MiniLM-L6-v2')


@router.post("/", response_model=SearchResponse)
async def search_destinations(query: SearchQuery):
    try:
        # ✅ Convert query → vector
        vector = model.encode(query.query).tolist()

        # ✅ Query Weaviate
        result = (
            client.query
            .get("Destination", ["name", "country"])
            .with_near_vector({"vector": vector})
            .with_limit(5)
            .do()
        )

        # ✅ Extract data safely
        docs = result.get("data", {}).get("Get", {}).get("Destination", [])

        # ✅ Convert to schema format
        sources = [
            SourceDocument(
                name=d.get("name", "Unknown"),
                country=d.get("country", "Unknown")
            )
            for d in docs
        ]

        return SearchResponse(results=sources)

    except Exception as e:
        print("❌ Search Error:", str(e))
        raise HTTPException(status_code=500, detail=str(e))