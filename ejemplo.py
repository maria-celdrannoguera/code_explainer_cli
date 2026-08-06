import requests
import json
from datetime import datetime


def fetch_weather(city: str, api_key: str) -> dict:
    url = f"https://api.weatherapi.com/v1/current.json?key={api_key}&q={city}"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()


def format_temperature(data: dict) -> str:
    temp_c = data["current"]["temp_c"]
    feels_like = data["current"]["feelslike_c"]
    return f"{temp_c}°C (sensacion: {feels_like}°C)"


def log_weather(city: str, temp: str) -> None:
    timestamp = datetime.now().isoformat()
    entry = {"city": city, "temperature": temp, "timestamp": timestamp}
    with open("weather_log.json", "a") as f:
        f.write(json.dumps(entry) + "\n")


if __name__ == "__main__":
    API_KEY = "demo_key"
    cities = ["Madrid", "Buenos Aires", "Tokyo"]

    for city in cities:
        try:
            data = fetch_weather(city, API_KEY)
            temp = format_temperature(data)
            log_weather(city, temp)
            print(f"{city}: {temp}")
        except requests.RequestException as e:
            print(f"Error consultando {city}: {e}")
