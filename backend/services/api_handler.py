import requests
import os
from dotenv import load_dotenv

load_dotenv()


class TravelAPIHandler:

    def __init__(self):
        self.api_key = os.getenv("RAPIDAPI_KEY")

        if not self.api_key:
            raise Exception("RAPIDAPI_KEY not found in .env")

    # ✅ Common request handler (clean + safe)
    def _make_request(self, url, host, params):
        try:
            headers = {
                "X-RapidAPI-Key": self.api_key,
                "X-RapidAPI-Host": host,
                "Content-Type": "application/json"
            }

            response = requests.get(
                url,
                headers=headers,
                params=params,
                timeout=10
            )

            if response.status_code != 200:
                return {"error": f"API Error {response.status_code}"}

            return response.json()

        except Exception as e:
            return {"error": str(e)}

    # 🔵 1. CITY SEARCH
    def get_city_details(self, query: str):
        url = f"https://{os.getenv('RAPIDAPI_HOST_CITIES')}/search"
        host = os.getenv("RAPIDAPI_HOST_CITIES")

        params = {"q": query}

        return self._make_request(url, host, params)

    # 🔴 2. FLIGHTS
    def get_flights(self, origin: str, destination: str, date: str):
        url = f"https://{os.getenv('RAPIDAPI_HOST_SKYSCANNER')}/api/v3/flights/search"
        host = os.getenv("RAPIDAPI_HOST_SKYSCANNER")

        params = {
            "adults": "1",
            "origin": origin,
            "destination": destination,
            "departureDate": date
        }

        return self._make_request(url, host, params)

    # 🟢 3. HOTELS
    def get_hotels(self, city_id: str):
        url = f"https://{os.getenv('RAPIDAPI_HOST_AGODA')}/api/v1/hotels/search"
        host = os.getenv("RAPIDAPI_HOST_AGODA")

        params = {
            "cityId": city_id,
            "checkIn": "2026-05-01",
            "checkOut": "2026-05-05"
        }

        return self._make_request(url, host, params)