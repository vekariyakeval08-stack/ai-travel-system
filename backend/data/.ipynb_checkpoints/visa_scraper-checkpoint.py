import os
import sys
import wikipediaapi
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

# Import your database tools
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.db.database import SQLALCHEMY_DATABASE_URL
from backend.db.models import Base

# --- SETUP DATABASE ---
engine = create_engine(SQLALCHEMY_DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

def scrape_visa_rules(country_name):
    """
    Scrapes structured visa and entry rules for a specific country.
    """
    print(f"🔍 Scraping regulatory data for: {country_name}...")
    
    # Initialize Wikipedia API with a custom user agent (required)
    wiki = wikipediaapi.Wikipedia(
        user_agent="TravelAIProject/1.0 (krishna@example.com)",
        language='en'
    )
    
    # Target the 'Visa policy of [Country]' page
    page_name = f"Visa policy of {country_name}"
    page = wiki.page(page_name)
    
    if not page.exists():
        print(f"⚠️ Could not find specific visa page for {country_name}. Checking general page...")
        page = wiki.page(country_name)
    
    # Extract sections like 'Visa requirements', 'Entry rules', or 'Reciprocity'
    content = ""
    target_sections = ['Visa policy', 'Entry requirements', 'Exemptions', 'Visa on arrival']
    
    for section in page.sections:
        if any(target in section.title for target in target_sections):
            content += f"--- {section.title} ---\n{section.text[:1000]}\n\n"
            
    if not content:
        content = page.summary[:1500] # Fallback to summary if no specific sections found

    return content

def save_rules_to_db(country, rule_text):
    """
    Saves the scraped text into your PostgreSQL.
    Note: Ensure you have the 'RegulatoryRule' table in models.py
    """
    # If you haven't added the RegulatoryRule model yet, 
    # we can temporarily save to a text file for your RAG pipeline.
    file_path = f"data/raw/visa_{country.lower()}.txt"
    os.makedirs("data/raw", exist_ok=True)
    
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(rule_text)
    
    print(f"✅ Rules for {country} saved to {file_path}")

if __name__ == "__main__":
    # List of high-priority locations for Indian travelers
    locations = ["United Arab Emirates", "Thailand", "Vietnam", "Singapore", "Indonesia"]
    
    for loc in locations:
        rules = scrape_visa_rules(loc)
        save_rules_to_db(loc, rules)
        
    print("\n🎉 Scraping Task Complete. Ready for Vector Indexing!")