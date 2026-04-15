import requests
import os
from dotenv import load_dotenv

load_dotenv()

# Configuration from your .env
API_KEY = os.getenv("RAPIDAPI_KEY")

def test_api_connection(name, url, host, params):
    headers = {
        "X-RapidAPI-Key": API_KEY,
        "X-RapidAPI-Host": host
    }
    
    print(f"Testing {name}...")
    try:
        response = requests.get(url, headers=headers, params=params)
        if response.status_code == 200:
            print(f"✅ {name} is WORKING!")
            # Print a snippet of the data
            print(f"Data Preview: {str(response.json())[:100]}...")
        else:
            print(f"❌ {name} FAILED. Status Code: {response.status_code}")
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"❌ {name} Connection Error: {e}")
    print("-" * 30)

if __name__ == "__main__":
    if not API_KEY:
        print("❌ Error: RAPIDAPI_KEY not found in .env file!")
    else:
        # 1. Test City Search (Used to get City IDs)
        test_api_connection(
            "City Search API",
            "https://city-and-state-search-api.p.rapidapi.com/search",
            "city-and-state-search-api.p.rapidapi.com",
            {"q": "Ahmedabad"}
        )

        # 2. Test Skyscanner (Flights)
        # Note: Replace params with the specific keys for the Skyscanner version you subscribed to
        test_api_connection(
            "Skyscanner API",
            "https://skyscanner44.p.rapidapi.com/search-extended",
            "skyscanner44.p.rapidapi.com",
            {"adults": "1", "origin": "BOM", "destination": "DEL", "departureDate": "2026-05-20"}
        )

        # 3. Test Agoda (Hotels)
        test_api_connection(
            "Agoda API",
            "https://agoda-com.p.rapidapi.com/api/v1/hotels/search",
            "agoda-com.p.rapidapi.com",
            {"cityId": "11304", "checkIn": "2026-05-01", "checkOut": "2026-05-05"}
        )