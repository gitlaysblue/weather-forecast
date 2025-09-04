from flask import Flask, render_template, request, jsonify
import requests
import os
from dotenv import load_dotenv

# Load API key
load_dotenv()
API_KEY = os.getenv("OPENWEATHER_API_KEY")

app = Flask(__name__)

# OpenWeather API URLs
CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
GEOCODING_URL = "http://api.openweathermap.org/geo/1.0/direct"

# Weather icons mapping
weather_icons = {
    '01d': '☀️', '01n': '🌙',
    '02d': '⛅', '02n': '☁️',
    '03d': '☁️', '03n': '☁️',
    '04d': '☁️', '04n': '☁️',
    '09d': '🌧️', '09n': '🌧️',
    '10d': '🌦️', '10n': '🌧️',
    '11d': '⛈️', '11n': '⛈️',
    '13d': '🌨️', '13n': '❄️',
    '50d': '🌫️', '50n': '🌫️'
}

def get_coordinates(city):
    params = {"q": city, "limit": 3, "appid": API_KEY}
    response = requests.get(GEOCODING_URL, params=params)
    if response.status_code == 200:
        data = response.json()
        return data
    return []

def get_current_weather(lat, lon):
    params = {"lat": lat, "lon": lon, "appid": API_KEY, "units": "metric"}
    response = requests.get(CURRENT_URL, params=params)
    if response.status_code == 200:
        return response.json()
    return None

def get_forecast(lat, lon):
    params = {"lat": lat, "lon": lon, "appid": API_KEY, "units": "metric"}
    response = requests.get(FORECAST_URL, params=params)
    if response.status_code == 200:
        return response.json()
    return None

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/get_weather", methods=["POST"])
def get_weather():
    city_input = request.json.get("city")
    city_data = get_coordinates(city_input)

    if not city_data:
        return jsonify({
            "success": False,
            "message": f"⚠️ Couldn't find '{city_input}'",
            "suggestions": []
        })

    # Pick first match for now
    city = city_data[0]
    lat, lon = city["lat"], city["lon"]
    name, country = city["name"], city.get("country", "")

    current = get_current_weather(lat, lon)
    forecast = get_forecast(lat, lon)

    # Suggested nearby cities
    suggestions = [f"{c['name']}, {c.get('country','')}" for c in city_data[1:]]

    return jsonify({
        "success": True,
        "city": f"{name}, {country}",
        "current": current,
        "forecast": forecast,
        "icons": weather_icons,
        "suggestions": suggestions
    })

if __name__ == "__main__":
    app.run(debug=True)
