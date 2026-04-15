import os
import sys
import weaviate
from sentence_transformers import SentenceTransformer
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Point to your backend folder
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.db.database import SQLALCHEMY_DATABASE_URL
from backend.db.models import Destination

print("🧠 Loading AI Embedding Model (this takes a few seconds the first time)...")
model = SentenceTransformer('all-MiniLM-L6-v2')

# --- CONNECTIONS ---
pg_engine = create_engine(SQLALCHEMY_DATABASE_URL)
Session = sessionmaker(bind=pg_engine)
db = Session()

# Connect to Weaviate
client = weaviate.Client("http://localhost:8080")

def setup_weaviate_schema():
    """Tells Weaviate what our data looks like."""
    class_obj = {
        "class": "Destination",
        "description": "A travel destination",
        "vectorizer": "none",
        "properties": [
            {"name": "name", "dataType": ["text"]},
            {"name": "country", "dataType": ["text"]},
            {"name": "description", "dataType": ["text"]},
        ]
    }
    
    if not client.schema.exists("Destination"):
        client.schema.create_class(class_obj)
        print("✅ Weaviate 'Destination' schema created.")
    else:
        print("ℹ️ Weaviate schema already exists. Clearing old data...")
        client.schema.delete_class("Destination")
        client.schema.create_class(class_obj)

def process_and_upload():
    print("📥 Fetching records from PostgreSQL...")
    destinations = db.query(Destination).limit(500).all()
    
    print(f"🚀 Vectorizing and uploading {len(destinations)} records to Weaviate...")
    client.batch.configure(batch_size=100)
    
    with client.batch as batch:
        for dest in destinations:
            text_to_embed = f"{dest.name} in {dest.country}. {dest.description}"
            vector = model.encode(text_to_embed).tolist()
            
            properties = {
                "name": dest.name,
                "country": dest.country,
                "description": dest.description
            }
            
            batch.add_data_object(
                data_object=properties,
                class_name="Destination",
                vector=vector
            )
            
    print("🎉 Upload complete! Your data is now searchable by meaning.")

if __name__ == "__main__":
    setup_weaviate_schema()
    process_and_upload()