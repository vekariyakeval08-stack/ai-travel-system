import requests
import os
from dotenv import load_dotenv

load_dotenv()

def search_places(query: str):
    try:
        url = "https://travel-advisor.p.rapidapi.com/locations/search"

        headers = {
            "X-RapidAPI-Key": os.getenv("RAPIDAPI_KEY"),
            "X-RapidAPI-Host": "travel-advisor.p.rapidapi.com"
        }

        params = {
            "query": query,
            "limit": "5"
        }

        response = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=5  # ✅ prevents hanging
        )

        # ✅ Handle response
        if response.status_code == 200:
            data = response.json()

            results = []
            for item in data.get("data", []):
                name = item.get("result_object", {}).get("name")
                if name:
                    results.append(name)

            if results:
                return "Top places:\n" + "\n".join(results)

        # ❌ API failed but no exception
        return fallback_search(query)

    except requests.exceptions.Timeout:
        return "⏱️ API timeout. Showing fallback results:\n" + fallback_search(query)

    except requests.exceptions.RequestException as e:
        print("❌ API request failed:", e)
        return fallback_search(query)

    except Exception as e:
        print("❌ Unexpected error:", e)
        return fallback_search(query)


# 🔁 Fallback data
def fallback_search(query: str):
    query = query.lower()

    if "goa" in query:
        return """Top places in Goa:
- Baga Beach
- Calangute Beach
- Fort Aguada"""

    if "manali" in query:
        return """Top places in Manali:
- Solang Valley
- Rohtang Pass"""

    if "delhi" in query:
        return """Top places in Delhi:
- Red Fort
- India Gate
- Qutub Minar"""

    return "No travel data found."