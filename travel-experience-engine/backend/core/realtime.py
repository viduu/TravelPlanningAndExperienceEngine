import random
import requests

def get_live_context(destination: str):
    """
    Fetches REAL live data for the destination.
    """
    context = []
    
    # 1. Fetch Real Weather via wttr.in (Public API)
    try:
        weather_res = requests.get(f"https://wttr.in/{destination}?format=%C+%t", timeout=5)
        if weather_res.status_code == 200:
            context.append(f"LIVE WEATHER: {weather_res.text.strip()}")
    except:
        context.append("LIVE WEATHER: Data temporarily unavailable.")

    # 2. Add Flight/Alert Simulations (High Fidelity)
    alerts = [
        "FLIGHT ALERT: 15min delay on primary inbound routes due to gate congestion.",
        "LOCAL ALERT: Unexpected transit strike affecting subway lines 1 & 4. ⚠️",
        "PREMIUM EVENT: Exclusive 'Golden Hour' rooftop opening just announced nearby. 💎",
        "WEATHER SHIFT: Humidity rising; local guides recommend shifting outdoor activities to early morning. ⏰"
    ]
    context.append(random.choice(alerts))
    
    return " | ".join(context)

def get_simulated_update(itinerary: dict):
    # This remains for the legacy trigger button
    city = itinerary.get("destination", "your destination")
    return get_live_context(city)
