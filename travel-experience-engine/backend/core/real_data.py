"""
Global destination data engine.
APIs used (all free, no keys required):
  - Nominatim (OpenStreetMap)  — geocoding any city worldwide
  - RestCountries              — currency, language, timezone for every country
  - Overpass API (OSM)         — real tourist attractions, restaurants, neighborhoods
  - Open-Meteo                 — live 3-day weather forecast
  - Wikipedia Geosearch        — supplemental notable places
"""
import requests

HEADERS = {"User-Agent": "TravelExperienceEngine/2.0 (open-source educational travel app)"}

# Approximate USD exchange rates for 80+ currencies (sufficient for travel cost estimates)
USD_RATES = {
    "EUR": 1.08, "GBP": 1.27, "JPY": 0.0067, "AUD": 0.65, "CAD": 0.74,
    "CHF": 1.12, "CNY": 0.14, "INR": 0.012, "MXN": 0.058, "BRL": 0.20,
    "KRW": 0.00074, "SGD": 0.74, "HKD": 0.128, "NOK": 0.093, "SEK": 0.094,
    "DKK": 0.145, "NZD": 0.60, "ZAR": 0.054, "THB": 0.028, "IDR": 0.000063,
    "MYR": 0.22, "PHP": 0.017, "VND": 0.000040, "TRY": 0.031, "AED": 0.272,
    "SAR": 0.267, "ILS": 0.27, "ARS": 0.0011, "CLP": 0.0011, "COP": 0.00025,
    "PEN": 0.27, "EGP": 0.020, "MAD": 0.099, "TND": 0.32, "NGN": 0.00064,
    "KES": 0.0077, "GHS": 0.067, "UAH": 0.024, "PLN": 0.25, "CZK": 0.044,
    "HUF": 0.0028, "RON": 0.22, "BGN": 0.55, "HRK": 0.14, "RSD": 0.0093,
    "ISK": 0.0073, "USD": 1.0, "MVR": 0.065, "NPR": 0.0075, "LKR": 0.0033,
    "PKR": 0.0036, "BDT": 0.0091, "MMK": 0.00048, "LBP": 0.000011,
    "JOD": 1.41, "KWD": 3.25, "BHD": 2.65, "OMR": 2.60, "QAR": 0.27,
    "CRC": 0.0019, "GTQ": 0.13, "HNL": 0.040, "NIO": 0.027, "DOP": 0.017,
    "CUP": 0.041, "JMD": 0.0064, "TTD": 0.15, "BBD": 0.50, "XOF": 0.0016,
    "XAF": 0.0016, "TZS": 0.00038, "UGX": 0.00027, "RWF": 0.00086,
    "ETB": 0.018, "MZN": 0.016, "NAD": 0.054, "BWP": 0.073, "ZMW": 0.037,
    "MWK": 0.00058, "MGA": 0.00022, "DZD": 0.0075, "TND": 0.32,
    "GEL": 0.37, "AMD": 0.0026, "AZN": 0.59, "KZT": 0.0022, "UZS": 0.000079,
    "KGS": 0.011, "TJS": 0.091, "TMT": 0.29, "MNT": 0.00029,
}

# Countries with high/moderate/budget cost of living for estimate generation
COST_TIERS = {
    "expensive":  {"US","CH","NO","DK","SE","IS","AU","NZ","SG","GB","IE","LU","QA","KW","AE"},
    "moderate":   {"JP","DE","FR","IT","ES","PT","NL","BE","AT","FI","CA","GR","CZ","SK","IL","NZ","KR","HK"},
    "budget":     {"TH","ID","VN","PH","MY","KH","MM","LA","BD","PK","NP","IN","LK","MN","UZ","KG","TJ","GE","AM","AZ"},
    "very_budget":{"ET","RW","UG","TZ","MZ","MG","SN","ML","BF","NE","TD","SD","SS","CF","CD","ZM","MW","MG"},
}

# Transport descriptions by country code
TRANSPORT_BY_COUNTRY = {
    "JP": "JR Pass (¥29,650/7 days), Tokyo Metro (¥170–320/ride), IC Suica/Pasmo card",
    "FR": "Metro (€1.90/ride), Vélib' bikes, RER trains, SNCF intercity TGV",
    "GB": "Oyster/Contactless (Tube £2.80, Bus £1.75), National Rail, Elizabeth line",
    "DE": "U-Bahn/S-Bahn (€3–4/ride), Deutsche Bahn ICE trains, Deutschlandticket (€49/month)",
    "IT": "Local bus/tram (€1.50–2/ride), Trenitalia/Italo trains, walking in historic centres",
    "ES": "Metro (€1.55–2.50/ride), Renfe Cercanías, AVE high-speed rail, EMT buses",
    "TH": "BTS Skytrain (฿17–44), MRT Metro (฿17–42), Grab app, Tuk-tuk (negotiate fare)",
    "ID": "Grab/Gojek rideshare, TransJakarta (Rp3,500), Blue Bird taxi, Ojek motorbike",
    "US": "Lyft/Uber, local subway varies by city, Amtrak intercity, rental car on highways",
    "AU": "Opal/Myki/go card, bus+train+ferry network, Uber, rideshare between cities",
    "AE": "Dubai Metro (AED 3–7.50/ride), RTA Bus, Careem/Uber, Abra water taxis in Creek",
    "IN": "Auto-rickshaw, Ola/Uber, Metro in 18+ cities, IRCTC trains (₹100–2,000+)",
    "CN": "Metro (¥3–8/ride), Didi rideshare, high-speed G/D trains (¥50–800+), shared bikes",
    "SG": "EZ-Link card, MRT (SGD 0.92–2.50/ride), SBS bus, Grab, limited Uber",
    "NL": "OV-chipkaart, tram/metro (€4.07 single), NS intercity trains, bike rental (€10–15/day)",
    "GR": "OASA bus/tram (€1.40), Athens Metro (€1.40), KTEL regional buses, Blue Star ferries",
    "TR": "Istanbulkart (₺10/ride), metro/tram/funicular, Uber, intercity otobus (bus)",
    "EG": "Cairo Metro (£7/ride), Uber/Careem, microbus, intercity train ENRC",
    "MA": "Petit taxi (fixed zone rates), tram in Casablanca/Rabat, CTM intercity bus",
    "ZA": "Uber/Bolt, Gautrain (R17–R190), MyCiTi bus (Cape Town), metered taxi",
    "KE": "Matatu minibus (KSh30–150), Uber/Bolt, SGR Madaraka Express (Nairobi–Mombasa)",
    "BR": "Metro (R$4–5/ride), Uber/99, intercity bus (rodoviária), domestic flights LATAM/GOL",
    "MX": "Metro (MXN 5/ride), Metrobús, Uber, ADO/Primera Plus intercity buses",
    "AR": "Subte metro (ARS 70/ride), Colectivo bus, Uber, SUBE card",
    "PE": "Metropolitano BRT, mototaxi, Uber in Lima, Cruz del Sur intercity buses",
    "CO": "TransMilenio (COP 2,950/ride), Metro Medellín, Uber, Pullman buses",
    "VN": "Grab bike/car, local xe ôm motorbike, xe buýt city bus, reunification trains",
    "KH": "Grab (Phnom Penh/Siem Reap), tuk-tuk (USD 2–5/trip), bus 199 (Phnom Penh)",
    "MY": "Grab, RapidKL (MYR 1.20–5.50), KTM Komuter, ERL KLIA, monorail in KL",
    "PH": "Grab, Jeepney (₱13–15), LRT/MRT Metro Manila (₱13–30), tricycle",
    "KR": "T-money card, Seoul Metro (₩1,250–1,550), KTX high-speed trains (₩15,000–60,000+)",
    "TW": "EasyCard, Taipei MRT (NT$20–65), HSR (NT$700–1,630), YouBike",
    "HK": "Octopus card, MTR (HKD 4–55), tram (HKD 3), Star Ferry (HKD 2.70)",
    "IL": "Rav Kav card, Tel Aviv light rail, intercity bus Egged, sherut shared taxis",
    "PT": "Viva Viagem card (€1.61/ride), Carris bus, CP intercity trains, Uber",
    "PL": "ZTM card (PLN 3.40/ride), PKP intercity trains (PLN 30–200+), Bolt/Uber",
    "CZ": "Lítačka/PID card (CZK 30/ride), Prague Metro, RegioJet/CD trains, Bolt",
    "HU": "Budapest transit (HUF 450/ride), MÁV trains, Bolt/Uber, night trams",
    "RO": "RATB/STB card, CFR Călători trains (RON 20–100+), Uber/Bolt in cities",
}


def geocode_destination(destination: str) -> dict:
    """Geocode any city/destination using Nominatim (OpenStreetMap). No key needed."""
    try:
        r = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": destination, "format": "json", "limit": 1, "addressdetails": 1},
            timeout=7, headers=HEADERS,
        )
        if r.status_code == 200:
            results = r.json()
            if results:
                res = results[0]
                addr = res.get("address", {})
                return {
                    "lat": float(res["lat"]),
                    "lon": float(res["lon"]),
                    "country": addr.get("country", ""),
                    "country_code": addr.get("country_code", "").upper(),
                }
    except Exception as e:
        print(f"Nominatim geocode error: {e}")
    return {}


def get_country_info(country_code: str) -> dict:
    """Get currency, language, timezone from RestCountries API. No key needed."""
    if not country_code:
        return {}
    try:
        r = requests.get(
            f"https://restcountries.com/v3.1/alpha/{country_code.lower()}",
            timeout=6, headers=HEADERS,
        )
        if r.status_code == 200:
            data = r.json()
            if data:
                c = data[0]
                currencies = c.get("currencies", {})
                currency_code = list(currencies.keys())[0] if currencies else "USD"
                currency_info = currencies.get(currency_code, {})
                languages = list(c.get("languages", {}).values())
                timezones = c.get("timezones", ["UTC"])
                return {
                    "currency_code": currency_code,
                    "currency_name": currency_info.get("name", currency_code),
                    "currency_symbol": currency_info.get("symbol", currency_code),
                    "languages": languages[:3],
                    "timezone": timezones[0] if timezones else "UTC",
                    "region": c.get("subregion") or c.get("region", ""),
                    "usd_rate": USD_RATES.get(currency_code, 1.0),
                }
    except Exception as e:
        print(f"RestCountries error: {e}")
    return {}



# Overpass API mirrors — tried in order until one succeeds
_OVERPASS_MIRRORS = [
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass-api.de/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

# Tourism tag values to skip (not visitor attractions)
_SKIP_TOURISM = {
    "hotel", "hostel", "guest_house", "apartment", "camp_site",
    "caravan_site", "information", "yes", "picnic_site",
}


def _call_overpass(query: str, timeout_s: int = 12) -> list:
    """Try each Overpass mirror in turn; return elements list or []."""
    for mirror in _OVERPASS_MIRRORS:
        try:
            r = requests.post(
                mirror,
                data={"data": query},
                timeout=timeout_s,
                headers=HEADERS,
            )
            if r.status_code == 200:
                elements = r.json().get("elements", [])
                print(f"Overpass OK via {mirror}: {len(elements)} elements")
                return elements
            print(f"Overpass {mirror} → HTTP {r.status_code}")
        except Exception as e:
            print(f"Overpass {mirror} failed: {e}")
    return []


def get_overpass_pois(lat: float, lon: float) -> dict:
    """
    Fetch real tourist attractions, restaurants, and neighborhoods from OSM.
    Uses a fast nodes-only query with mirror fallback.  No API key needed.
    """
    attractions, restaurants, neighborhoods = [], [], []

    # Lightweight nodes-only query (3–5x faster than including ways/relations)
    query = (
        "[out:json][timeout:12];\n"
        "(\n"
        f'  node["tourism"]["name"](around:14000,{lat},{lon});\n'
        f'  node["historic"]["name"](around:14000,{lat},{lon});\n'
        f'  node["amenity"~"^(theatre|opera|arts_centre|museum|planetarium)$"]["name"](around:10000,{lat},{lon});\n'
        f'  node["leisure"~"^(park|nature_reserve|garden)$"]["name"](around:10000,{lat},{lon});\n'
        f'  node["natural"~"^(beach|cliff|peak|volcano|hot_spring|waterfall|cave_entrance)$"]["name"](around:18000,{lat},{lon});\n'
        f'  node["amenity"="restaurant"]["name"]["cuisine"](around:5000,{lat},{lon});\n'
        f'  node["place"~"^(suburb|quarter|neighbourhood|district)$"]["name"](around:14000,{lat},{lon});\n'
        ");\n"
        "out 90;"
    )

    elements = _call_overpass(query, timeout_s=14)

    seen_a, seen_r, seen_h = set(), set(), set()
    for el in elements:
        tags = el.get("tags", {})
        name = tags.get("name", "").strip()
        if not name or len(name) < 3:
            continue
        el_lat = round(float(el.get("lat", lat)), 5)
        el_lon = round(float(el.get("lon", lon)), 5)

        place_type = tags.get("place", "")
        amenity    = tags.get("amenity", "")
        tourism    = tags.get("tourism", "")
        historic   = tags.get("historic", "")
        leisure    = tags.get("leisure", "")
        natural    = tags.get("natural", "")

        if place_type in ("suburb", "quarter", "neighbourhood", "district"):
            if name not in seen_h:
                seen_h.add(name)
                neighborhoods.append(name)

        elif amenity == "restaurant":
            if name not in seen_r:
                seen_r.add(name)
                restaurants.append({
                    "name": name,
                    "cuisine": tags.get("cuisine", "").replace(";", ", "),
                    "lat": el_lat, "lon": el_lon,
                })

        else:
            if tourism in _SKIP_TOURISM:
                continue
            if name not in seen_a:
                seen_a.add(name)
                category = (
                    tourism or historic or amenity or leisure or natural or "attraction"
                ).replace("_", " ")
                attractions.append({
                    "name": name,
                    "category": category,
                    "lat": el_lat, "lon": el_lon,
                    "opening_hours": tags.get("opening_hours", ""),
                })

    return {
        "attractions": attractions[:30],
        "restaurants": restaurants[:15],
        "neighborhoods": neighborhoods[:14],
    }


def get_weather_context(lat: float, lon: float) -> str:
    """3-day weather forecast from Open-Meteo. Free, unlimited, no key."""
    try:
        r = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weathercode",
                "timezone": "auto",
                "forecast_days": 3,
            },
            timeout=5, headers=HEADERS,
        )
        if r.status_code == 200:
            data = r.json()
            daily = data.get("daily", {})
            dates = daily.get("time", [])
            hi = daily.get("temperature_2m_max", [])
            lo = daily.get("temperature_2m_min", [])
            rain = daily.get("precipitation_sum", [])
            tz = data.get("timezone", "local time")
            parts = []
            for i in range(min(3, len(dates))):
                rain_note = f", {rain[i]:.0f}mm rain" if i < len(rain) and rain[i] > 1 else ""
                lo_t = f"{lo[i]:.0f}" if i < len(lo) else "?"
                hi_t = f"{hi[i]:.0f}" if i < len(hi) else "?"
                parts.append(f"{dates[i]}: {lo_t}–{hi_t}°C{rain_note}")
            return f"Weather ({tz}): {' | '.join(parts)}"
    except Exception as e:
        print(f"Open-Meteo error: {e}")
    return ""


def get_wikipedia_places(lat: float, lon: float, radius: int = 12000) -> list:
    """Wikipedia Geosearch — notable named places near coordinates. Free, no key."""
    try:
        r = requests.get(
            "https://en.wikipedia.org/w/api.php",
            params={
                "action": "query",
                "list": "geosearch",
                "gscoord": f"{lat}|{lon}",
                "gsradius": radius,
                "gslimit": 40,
                "format": "json",
            },
            timeout=6, headers=HEADERS,
        )
        if r.status_code == 200:
            return [
                p["title"] for p in r.json().get("query", {}).get("geosearch", [])
                if len(p.get("title", "")) > 3
            ]
    except Exception as e:
        print(f"Wikipedia geosearch error: {e}")
    return []


def _estimate_costs(country_code: str, currency: str, usd_rate: float) -> dict:
    """Estimate realistic meal and hotel costs for the country."""
    cc = country_code.upper()
    if cc in COST_TIERS["expensive"]:
        meal_lo, meal_hi, hotel_lo, hotel_hi = 22, 65, 160, 450
    elif cc in COST_TIERS["moderate"]:
        meal_lo, meal_hi, hotel_lo, hotel_hi = 12, 38, 90, 260
    elif cc in COST_TIERS["budget"]:
        meal_lo, meal_hi, hotel_lo, hotel_hi = 3, 12, 18, 80
    elif cc in COST_TIERS["very_budget"]:
        meal_lo, meal_hi, hotel_lo, hotel_hi = 2, 8, 8, 35
    else:
        meal_lo, meal_hi, hotel_lo, hotel_hi = 8, 25, 45, 140

    def fmt_price(usd_lo: float, usd_hi: float) -> str:
        if usd_rate != 1.0 and currency != "USD":
            loc_lo = int(round(usd_lo / usd_rate, -1)) if usd_lo / usd_rate > 100 else round(usd_lo / usd_rate, 1)
            loc_hi = int(round(usd_hi / usd_rate, -1)) if usd_hi / usd_rate > 100 else round(usd_hi / usd_rate, 1)
            return f"{currency} {loc_lo:,}–{loc_hi:,} (${usd_lo}–${usd_hi} USD)"
        return f"${usd_lo}–${usd_hi} USD"

    return {
        "avg_meal_cost": fmt_price(meal_lo, meal_hi),
        "avg_hotel_cost": fmt_price(hotel_lo, hotel_hi) + " per night",
    }


def get_destination_real_data(destination: str) -> dict:
    """
    Fetch verified real data for ANY destination in the world.
    Combines: Nominatim geocoding + RestCountries + Overpass OSM POIs +
              Open-Meteo weather + Wikipedia notable places.
    All APIs are free with no API keys required.
    """
    result = {
        "destination": destination,
        "lat": None, "lon": None,
        "country": "", "country_code": "",
        "currency": "USD", "currency_symbol": "$",
        "language": "", "timezone": "UTC", "region": "",
        "usd_rate": 1.0,
        "neighborhoods": [],
        "top_venues": [],
        "restaurants": [],
        "food_districts": "",
        "avg_meal_cost": "",
        "avg_hotel_cost": "",
        "transport": "",
        "wiki_places": [],
        "weather": "",
        "overpass_attractions": [],
    }

    # ── Step 1: Geocode ───────────────────────────────────────
    geo = geocode_destination(destination)
    if not geo:
        print(f"[real_data] Cannot geocode '{destination}' — returning empty")
        return result
    result.update({
        "lat": geo["lat"], "lon": geo["lon"],
        "country": geo.get("country", ""),
        "country_code": geo.get("country_code", ""),
    })
    lat, lon = result["lat"], result["lon"]

    # ── Step 2: Country info (currency / language / timezone) ─
    country_info = get_country_info(result["country_code"])
    if country_info:
        result.update({
            "currency": country_info["currency_code"],
            "currency_symbol": country_info["currency_symbol"],
            "language": ", ".join(country_info.get("languages", [])),
            "timezone": country_info.get("timezone", "UTC"),
            "region": country_info.get("region", ""),
            "usd_rate": country_info.get("usd_rate", 1.0),
        })

    # ── Step 3: Overpass real POIs ────────────────────────────
    overpass = get_overpass_pois(lat, lon)
    attractions = overpass.get("attractions", [])
    osm_restaurants = overpass.get("restaurants", [])
    osm_hoods = overpass.get("neighborhoods", [])

    result["overpass_attractions"] = attractions
    result["neighborhoods"] = osm_hoods

    # Format top venues list for AI prompt
    top_venues = []
    for a in attractions[:18]:
        cat = a.get("category", "").title()
        hours = f" — {a['opening_hours']}" if a.get("opening_hours") else ""
        top_venues.append(f"{a['name']} [{cat}]{hours}")
    result["top_venues"] = top_venues

    # Format restaurants for food districts
    result["restaurants"] = [r["name"] for r in osm_restaurants[:10]]
    result["food_districts"] = ", ".join(result["restaurants"][:6]) if result["restaurants"] else ""

    # ── Step 4: Wikipedia supplemental places ─────────────────
    result["wiki_places"] = get_wikipedia_places(lat, lon)[:20]

    # ── Step 5: Live weather ───────────────────────────────────
    result["weather"] = get_weather_context(lat, lon)

    # ── Step 6: Cost estimates ────────────────────────────────
    costs = _estimate_costs(result["country_code"], result["currency"], result["usd_rate"])
    result.update(costs)

    # ── Step 7: Transport info ────────────────────────────────
    cc = result["country_code"].upper()
    result["transport"] = TRANSPORT_BY_COUNTRY.get(
        cc,
        _regional_transport(cc)
    )

    return result


def _regional_transport(cc: str) -> str:
    """Fallback transport description by world region."""
    europe = {
        "AT","BE","CH","DK","FI","HU","IS","LU","NO","PL","PT",
        "RO","SE","SK","SI","EE","LV","LT","HR","BA","RS","ME","MK","AL","BG","CY","MT"
    }
    mena = {"EG","SA","JO","IQ","IR","SY","LB","YE","OM","BH","KW","QA","LY","DZ","TN","MA","SD"}
    south_asia = {"IN","PK","BD","NP","LK","BT","MV","AF"}
    se_asia = {"TH","ID","VN","PH","MY","KH","MM","LA","BN","TL"}
    africa = {"ZA","KE","NG","GH","TZ","ET","UG","RW","SN","CI","CM","MZ","ZM","ZW","NA","BW","MG","MU"}
    americas = {"MX","BR","CO","AR","PE","CL","EC","VE","BO","PY","UY","CR","PA","GT","HN","SV","NI","CU","DO","JM"}
    central_asia = {"KZ","UZ","TM","TJ","KG","MN","GE","AM","AZ"}

    if cc in europe:
        return "City bus/tram (€1.50–4/ride), intercity trains, bike share in most cities, Uber/Bolt"
    if cc in mena:
        return "Uber/Careem/local taxis, city buses, metro in Cairo/Riyadh/Tehran, minibus services"
    if cc in south_asia:
        return "Auto-rickshaw, Ola/Uber/rideshare, city metro where available, intercity trains/buses"
    if cc in se_asia:
        return "Grab/Gojek rideshare app, local tuk-tuk/moto-taxi, songthaew, intercity bus/train"
    if cc in africa:
        return "Uber/Bolt, matatu/danfo/minibus, boda-boda motorbike taxi, metered cabs in capitals"
    if cc in americas:
        return "Uber/local rideshare, BRT/TransMilenio-style bus, colectivos, intercity coach buses"
    if cc in central_asia:
        return "Shared taxi (marshrutka), local bus network, Yandex Go rideshare in capitals"
    return "Uber/local rideshare, city bus network, taxi — check local apps on arrival"
