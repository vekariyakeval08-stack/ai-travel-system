import os
import sys
import wikipediaapi
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Import your DB setup
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.db.database import SQLALCHEMY_DATABASE_URL
from backend.db.models import RegulatoryRule, Base

# --- DB SETUP ---
engine = create_engine(SQLALCHEMY_DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

def scrape_country_visa(country):
    """Fetches structured visa policy data."""
    wiki = wikipediaapi.Wikipedia(
        user_agent="TravelAgentAI/1.0 (contact:your-email@example.com)",
        language='en'
    )
    
    # Target the specific visa policy page
    page = wiki.page(f"Visa policy of {country}")
    
    if not page.exists():
        print(f"❌ No specific visa page for {country}. Using general summary.")
        page = wiki.page(country)
        return page.summary[:2000], "See general embassy guidelines."

    # Extracting sections specifically for RAG
    visa_text = ""
    entry_text = ""
    
    for section in page.sections:
        title = section.title.lower()
        if any(word in title for word in ['exempt', 'policy', 'map', 'on arrival']):
            visa_text += f"\n[{section.title}]\n{section.text}"
        if any(word in title for word in ['passport', 'validity', 'documents', 'fingerprint']):
            entry_text += f"\n[{section.title}]\n{section.text}"

    return visa_text if visa_text else page.summary, entry_text

def run_visa_pipeline(country_list):
    print("🚀 Starting Visa Intelligence Scraping...")
    
    for country in country_list:
        try:
            visa_info, entry_info = scrape_country_visa(country)
            
            # Save to PostgreSQL
            new_rule = RegulatoryRule(
                country=country,
                visa_policy=visa_info,
                entry_requirements=entry_info
            )
            session.add(new_rule)
            session.commit()
            print(f"✅ Data for {country} stored in DB.")
            
        except Exception as e:
            session.rollback()
            print(f"⚠️ Error with {country}: {e}")

if __name__ == "__main__":
    # Top destinations for Indian travelers to build your initial 'Brain'
    target_countries = [
        "United Arab Emirates", "Thailand", "Vietnam", 
        "Singapore", "Indonesia", "Schengen Area", 
        "United Kingdom", "United States", "Japan"
    ]
    run_visa_pipeline(target_countries)
    print("\n🎉 Visa Intelligence Scraping Complete!")