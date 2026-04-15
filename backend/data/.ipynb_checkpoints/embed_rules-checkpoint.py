import os
import sys
import weaviate
from sentence_transformers import SentenceTransformer
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Point to your backend folder
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.db.database import SQLALCHEMY_DATABASE_URL
from backend.db.models import RegulatoryRule

print("🧠 Loading AI Model...")
model = SentenceTransformer('all-MiniLM-L6-v2')

# Connections
engine = create_engine(SQLALCHEMY_DATABASE_URL)
Session = sessionmaker(bind=engine)
db = Session()
client = weaviate.Client("http://localhost:8080")

def setup_weaviate():
    schema = {
        "class": "VisaRule",
        "vectorizer": "none",
        "properties": [
            {"name": "country", "dataType": ["text"]},
            {"name": "policy_text", "dataType": ["text"]}
        ]
    }
    if not client.schema.exists("VisaRule"):
        client.schema.create_class(schema)
        print("✅ Weaviate 'VisaRule' schema created.")
    else:
        print("ℹ️ Schema exists. Clearing old rules...")
        client.schema.delete_class("VisaRule")
        client.schema.create_class(schema)

def embed_rules():
    rules = db.query(RegulatoryRule).all()
    print(f"🚀 Vectorizing {len(rules)} regulatory rules...")
    
    with client.batch as batch:
        for rule in rules:
            # Combine the text so the AI understands the full context
            full_text = f"Visa and entry rules for {rule.country}. {rule.visa_policy} {rule.entry_requirements}"
            vector = model.encode(full_text).tolist()
            
            batch.add_data_object(
                data_object={"country": rule.country, "policy_text": full_text},
                class_name="VisaRule",
                vector=vector
            )
    print("🎉 Visa rules successfully embedded into Weaviate!")

if __name__ == "__main__":
    setup_weaviate()
    embed_rules()