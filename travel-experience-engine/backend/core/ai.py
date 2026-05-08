import os
import json
import vertexai
from vertexai.generative_models import GenerativeModel
from api.models.itinerary import ItineraryRequest
from core.persona_prompts import FULL_PERSONA_MAP
from core.real_data import get_destination_real_data
from dotenv import load_dotenv

load_dotenv()

PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT", "global-catcher-476104-u2")
LOCATION = "us-central1"

print(f"Initializing Vertex AI with Project: {PROJECT_ID} in {LOCATION}")
vertexai.init(project=PROJECT_ID, location=LOCATION)

model = GenerativeModel("gemini-1.5-flash")

GENERATION_PROMPT = """
You are a world-class travel itinerary planner. Generate a detailed, accurate, publication-quality itinerary for a real trip.

TRIP REQUEST:
- Destination: {destination}
- Duration: {duration} days
- Travel Style: {preferences}
- Budget & Constraints: {constraints}
- Live Conditions: {live_context}

VERIFIED DESTINATION FACTS (use these — do not invent anything):
- Country: {country} | Currency: {currency} | Timezone: {timezone} | Language: {language}
- Real Neighborhoods: {neighborhoods}
- Verified Top Venues:
{top_venues}
- Food & Dining Districts: {food_districts}
- Realistic Meal Costs: {avg_meal_cost}
- Realistic Hotel Costs: {avg_hotel_cost}
- Real Transport Options: {transport}
- Additional Real Nearby Places: {wiki_places}
- Live Weather Forecast: {weather}
- City Center Coordinates: lat {lat}, lon {lon}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
QUALITY STANDARD — MATCH THIS EXACTLY:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

MODEL ACTIVITY (follow this format for every single activity):
  time: "08:30"
  location: "Café de Flore, 172 Boulevard Saint-Germain, Saint-Germain-des-Prés"
  description: "☕ Begin your first morning at one of Paris's most iconic literary cafés, a haunt of Sartre, Simone de Beauvoir, and Picasso since 1885. Order a café crème and fresh croissant at a terrace table and watch the boulevard come alive. Arrive before 9 AM to beat the queues. Cost: EUR 18–22 / $20–24. Hours: 7:30 AM–1:30 AM daily."
  transit_to_next: "🚇 Walk 12 min south to Musée d'Orsay, or take Metro Line 12 (Solférino, 2 stops, EUR 1.90 / $2.10)"
  duration: "1 hour"
  estimated_cost: 22.0
  maps_url: "https://maps.google.com/?q=Café+de+Flore+Paris"
  lat: 48.8540
  lng: 2.3328

MANDATORY RULES — VIOLATIONS RESULT IN REJECTION:
1. REAL places only. Every location must be a real, named, visitable venue. NEVER write "Local Market", "Historic Area", "Gourmet Street", "Cultural District", or any fictional name.
2. NARRATIVE descriptions: Each description must be 50–100 words. Explain what the place IS, what to DO there, WHY it matters, what it COSTS (in {currency} + USD), and HOURS when relevant.
3. TRANSIT between activities: Every activity except the last of the day must have transit_to_next showing HOW to get to the next stop (metro line name + stops + fare, OR walking time and direction, OR taxi cost).
4. ACCURATE PRICING: Use the cost anchors provided. Never invent prices.
5. REAL coordinates: Every activity needs accurate lat/lng for its specific {destination} location, not the city centre.
6. TIMING: Plan 5–6 activities per day from ~08:00 to ~22:00. Include breakfast, 2 attractions/experiences, lunch, afternoon activity, dinner.
7. GEOGRAPHIC LOGIC: Cluster nearby activities on the same day to minimize transit. Name the neighbourhood for each day.
8. 💎 HIDDEN GEM: At least one activity per trip must be tagged 💎 and explain why locals love it over the tourist version.
9. ⏰ TIME TIPS: Flag any time-sensitive activity (early opening, sunset-only, limited tickets) with ⏰.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
OUTPUT — Return ONLY valid JSON, zero extra text:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{{
  "destination": "{destination}",
  "reasoning": {{
    "constraint_analysis": "⚠️ Budget analysis. Reference actual {currency} costs. Table: | Category | Budget | Actual |",
    "preference_scoring": "🎯 How this plan matches travel style. Name specific venues and why chosen.",
    "optimization": "🚀 Day-by-day neighbourhood clustering logic. Which areas on which days and why."
  }},
  "days": [
    {{
      "day": 1,
      "theme": "Neighbourhood name or day theme",
      "activities": [
        {{
          "time": "08:30",
          "location": "Exact venue name, exact address, Neighbourhood",
          "description": "50-100 word narrative. Emoji anchor. Cost in {currency} + USD. Hours. At least one actionable tip.",
          "transit_to_next": "Metro/bus/walk/taxi directions to next activity with cost and time",
          "duration": "X hours",
          "estimated_cost": 0.0,
          "maps_url": "https://maps.google.com/?q=Exact+Venue+Name+{destination}",
          "lat": {lat},
          "lng": {lon}
        }}
      ]
    }}
  ],
  "packages": [
    {{
      "name": "Real experience name with emoji",
      "description": "Real description with actual venue, real price in {currency} + USD",
      "price": 0.0
    }}
  ],
  "budget_breakdown": [
    {{
      "category": "🏨 Accommodation",
      "description": "Specific recommended hotel/area with nightly rate in {currency} + USD",
      "local_cost": 0.0,
      "usd_cost": 0.0
    }}
  ],
  "total_cost_usd": 0.0,
  "currency": "{currency}"
}}

Generate EXACTLY {duration} days. 5–6 activities per day. Every activity fully detailed.
"""

REFINE_PROMPT = """
You are an expert travel planner. Refine this itinerary based on new real-time context.
All venue names, locations, and prices must remain accurate and real.

Current Itinerary:
{current_itinerary}

New Context:
{update_context}

Update the itinerary to accommodate this change. Return valid JSON in the exact same structure.
Keep all real venue names. Only modify what the context requires.
"""


def _build_real_data_context(destination: str) -> dict:
    """Fetch verified real data for any destination and flatten for prompt injection."""
    data = get_destination_real_data(destination)

    # Build rich venue list with categories and opening hours from Overpass
    venues = data.get("top_venues") or []
    if not venues:
        venues = ["Research current top tourist attractions for this destination"]
    top_venues_str = "\n  - " + "\n  - ".join(venues[:18])

    # Build neighborhood string — prefer Overpass OSM results, fall back to empty
    hoods = data.get("neighborhoods") or []
    neighborhoods_str = ", ".join(hoods[:12]) if hoods else "City centre and surrounding districts"

    # Build food section: restaurant names + wiki food places
    restaurants = data.get("restaurants") or []
    food_str = (
        ", ".join(restaurants[:8]) if restaurants
        else data.get("food_districts") or "Local markets and dining areas"
    )

    # Supplemental wiki places (filter duplicates from venue list already included)
    venue_names_lower = {v.split("[")[0].strip().lower() for v in venues}
    wiki = [
        p for p in (data.get("wiki_places") or [])
        if p.lower() not in venue_names_lower
    ][:15]
    wiki_str = ", ".join(wiki) if wiki else "See venue list above"

    # Weather context
    weather = data.get("weather") or "Check local forecast before each day"

    return {
        "country":        data.get("country") or "Unknown",
        "currency":       data.get("currency") or "USD",
        "timezone":       data.get("timezone") or "Local time",
        "language":       data.get("language") or "Local language",
        "neighborhoods":  neighborhoods_str,
        "top_venues":     top_venues_str,
        "food_districts": food_str,
        "avg_meal_cost":  data.get("avg_meal_cost") or "Varies by category",
        "avg_hotel_cost": data.get("avg_hotel_cost") or "Varies by category",
        "transport":      data.get("transport") or "Local transport — check on arrival",
        "wiki_places":    wiki_str,
        "weather":        weather,
        "lat":            data.get("lat") or 0.0,
        "lon":            data.get("lon") or 0.0,
    }


async def generate_itinerary(req: ItineraryRequest, live_context: str = ""):
    real_ctx = _build_real_data_context(req.destination)

    prompt = GENERATION_PROMPT.format(
        destination=req.destination,
        duration=req.duration_days,
        preferences=req.preferences.model_dump(),
        constraints=req.constraints.model_dump(),
        live_context=live_context,
        **real_ctx,
    )

    try:
        response = model.generate_content(prompt)
        text = response.text.strip()
        # Strip markdown code fences if present
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0]
        elif "```" in text:
            text = text.split("```")[1].split("```")[0]
        result = json.loads(text.strip())
        # Ensure destination key is present
        result.setdefault("destination", req.destination)
        return result
    except Exception as e:
        print(f"Vertex AI generation failed: {e}")
        return _build_accurate_fallback(req, real_ctx, live_context)


def _build_accurate_fallback(req: ItineraryRequest, real_ctx: dict, _live_context: str) -> dict:
    """Fallback itinerary built from real Overpass/Wikipedia venue data. No fictional names."""
    dest = req.destination
    currency = real_ctx.get("currency", "USD")
    city_lat = float(real_ctx.get("lat") or 0.0)
    city_lon = float(real_ctx.get("lon") or 0.0)
    transport = real_ctx.get("transport", "local transport")
    meal_cost = real_ctx.get("avg_meal_cost", "varies")
    neighborhoods = [n.strip() for n in real_ctx.get("neighborhoods", "").split(",") if n.strip()]

    # Parse real venue names from the formatted top_venues string
    raw_venues = real_ctx.get("top_venues", "")
    venue_lines = [v.strip().lstrip("- ").strip() for v in raw_venues.split("\n") if v.strip().lstrip("- ").strip()]
    # Strip category tags like "[Museum]" and opening hours to get clean names
    clean_venues = []
    for v in venue_lines:
        name = v.split("[")[0].strip().rstrip(" —–-")
        if name and len(name) > 3:
            clean_venues.append(name)

    # Also pull restaurant names
    restaurants = [r.strip() for r in real_ctx.get("food_districts", "").split(",") if r.strip()]

    # Interleave attractions + restaurants across days
    all_venues = clean_venues + restaurants

    time_slots = [
        ("08:30", "🌅 Breakfast", "☕ Start the day with a local breakfast near your hotel.", 12.0, "1 hour"),
        ("10:00", "🏛️ Morning",   "Explore this iconic site — allow time to soak in the atmosphere.", 18.0, "2 hours"),
        ("13:00", "🍽️ Lunch",     f"🍽️ Lunch at a neighbourhood spot. Avg cost: {meal_cost}.", 22.0, "1 hour"),
        ("15:00", "🏛️ Afternoon", "Afternoon visit — ideal lighting for photos and fewer crowds.", 15.0, "2 hours"),
        ("18:30", "🌆 Evening",   "Golden-hour stroll through the area before dinner.", 0.0,  "1 hour"),
        ("20:00", "🍷 Dinner",    f"🍷 Dinner at a local restaurant. Avg: {meal_cost}.", 35.0, "1.5 hours"),
    ]

    def pick_venue(idx: int) -> str:
        if not all_venues:
            return dest
        return all_venues[idx % len(all_venues)]

    def make_day(day_num: int):
        activities = []
        hood = neighborhoods[(day_num - 1) % len(neighborhoods)] if neighborhoods else dest
        venue_offset = (day_num - 1) * 3
        for slot_i, (time, anchor, desc_tpl, cost, duration) in enumerate(time_slots):
            venue = pick_venue(venue_offset + slot_i)
            venue_q = venue.replace(" ", "+").replace(",", "")
            maps_url = f"https://maps.google.com/?q={venue_q}+{dest.replace(' ', '+')}"
            # Small coordinate offset per activity so they're spread on the map
            a_lat = round(city_lat + (slot_i * 0.004) - 0.01, 5)
            a_lon = round(city_lon + (slot_i * 0.004) - 0.01, 5)
            is_transit = slot_i < len(time_slots) - 1
            next_venue = pick_venue(venue_offset + slot_i + 1) if is_transit else ""
            transit = f"🚌 Make your way to {next_venue} — {transport.split(',')[0]}." if is_transit and next_venue else ""
            activities.append({
                "time": time,
                "location": f"{venue}, {hood}",
                "description": f"{anchor}: {desc_tpl}",
                "transit_to_next": transit,
                "duration": duration,
                "estimated_cost": cost,
                "maps_url": maps_url,
                "lat": a_lat,
                "lng": a_lon,
            })
        return {"day": day_num, "theme": hood, "activities": activities}

    days = [make_day(d + 1) for d in range(min(req.duration_days, 7))]
    act_total = sum(a["estimated_cost"] for day in days for a in day["activities"])
    hotel_daily = 120.0
    meal_daily = 60.0
    transport_daily = 15.0

    return {
        "destination": dest,
        "reasoning": {
            "constraint_analysis": (
                f"⚠️ Budget for {dest} ({currency}). Hotels: {real_ctx.get('avg_hotel_cost', 'varies')}. "
                f"Meals: {meal_cost}. Activities included below."
            ),
            "preference_scoring": (
                f"🎯 Plan covers {', '.join(neighborhoods[:4] or [dest])}. "
                f"Real venues from OpenStreetMap data. Adapted to your travel style."
            ),
            "optimization": (
                f"🚀 Days clustered by neighbourhood to reduce transit. "
                f"Transport: {transport}."
            ),
        },
        "days": days,
        "packages": [
            {
                "name": f"🎟️ {clean_venues[0] if clean_venues else dest} Guided Tour",
                "description": f"Skip-the-line guided tour of the top attraction. {currency} pricing.",
                "price": 85.0,
            },
            {
                "name": f"🍽️ {restaurants[0] if restaurants else dest} Food Experience",
                "description": f"Curated tasting experience at top local restaurants. Avg: {meal_cost}.",
                "price": 60.0,
            },
        ],
        "budget_breakdown": [
            {"category": "🏨 Accommodation", "description": f"Mid-range hotel: {real_ctx.get('avg_hotel_cost', 'varies')}", "local_cost": hotel_daily * req.duration_days, "usd_cost": hotel_daily * req.duration_days},
            {"category": "🍽️ Dining",        "description": f"Local restaurants: {meal_cost}", "local_cost": meal_daily * req.duration_days,  "usd_cost": meal_daily * req.duration_days},
            {"category": "🚌 Transport",      "description": transport, "local_cost": transport_daily * req.duration_days, "usd_cost": transport_daily * req.duration_days},
            {"category": "🎭 Activities",     "description": "Entrance fees and experiences", "local_cost": act_total, "usd_cost": act_total},
        ],
        "total_cost_usd": round((hotel_daily + meal_daily + transport_daily) * req.duration_days + act_total, 2),
        "currency": currency,
    }


async def refine_itinerary(current: dict, context: str):
    prompt = REFINE_PROMPT.format(
        current_itinerary=json.dumps(current),
        update_context=context
    )
    try:
        response = model.generate_content(prompt)
        text = response.text.strip()
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0]
        elif "```" in text:
            text = text.split("```")[1].split("```")[0]
        return json.loads(text.strip())
    except Exception as e:
        print(f"Vertex AI refinement failed: {e}")
        new_itinerary = current.copy()
        if new_itinerary.get("days"):
            new_itinerary["days"][0]["activities"].insert(0, {
                "time": "NOW",
                "description": f"✨ REAL-TIME UPDATE: {context}",
                "location": "Trip Update",
                "maps_url": "https://maps.google.com/",
                "lat": current["days"][0]["activities"][0].get("lat", 0),
                "lng": current["days"][0]["activities"][0].get("lng", 0),
                "estimated_cost": 0.0,
            })
        return new_itinerary


async def chat_with_persona(persona: str, message: str, history: list, destination: str = ""):
    system_prompt = FULL_PERSONA_MAP.get(persona, "You are a helpful travel assistant.")

    # Inject real destination data into system prompt when destination is known
    if destination:
        real_ctx = _build_real_data_context(destination)
        system_prompt += f"""

CURRENT TRIP CONTEXT:
- Destination: {destination}
- Country: {real_ctx['country']}
- Local Currency: {real_ctx['currency']} (always give prices in local currency + USD)
- Timezone: {real_ctx['timezone']}
- Real Neighborhoods: {real_ctx['neighborhoods']}
- Top Real Venues: {real_ctx['top_venues']}
- Real Food Districts: {real_ctx['food_districts']}
- Actual Meal Costs: {real_ctx['avg_meal_cost']}
- Actual Hotel Costs: {real_ctx['avg_hotel_cost']}
- Real Transport Options: {real_ctx['transport']}

Use these REAL facts when answering questions about {destination}. Never invent fictional place names.
"""

    try:
        persona_model = GenerativeModel("gemini-1.5-flash", system_instruction=system_prompt)

        # Build proper multi-turn chat history for Gemini
        chat_history = []
        for turn in history:
            role = turn.get("role", "user")
            parts_data = turn.get("parts", [])
            text = parts_data[0].get("text", "") if parts_data else ""
            if text and role in ("user", "model"):
                from vertexai.generative_models import Content, Part
                chat_history.append(Content(role=role, parts=[Part.from_text(text)]))

        if chat_history:
            chat = persona_model.start_chat(history=chat_history)
            response = chat.send_message(message)
        else:
            response = persona_model.generate_content(message)

        return response.text
    except Exception as e:
        print(f"Chat error for persona {persona}: {e}")
        return _chat_fallback(persona, message, destination)


def _chat_fallback(_persona: str, message: str, destination: str = "") -> str:
    """Rich offline fallback that incorporates real destination data when available."""
    msg = message.lower()
    dest = destination or "your destination"

    # Pull real data for destination-specific answers
    ctx = {}
    if destination:
        try:
            ctx = _build_real_data_context(destination)
        except Exception:
            pass

    transport = ctx.get("transport", "local transport options")
    meal_cost = ctx.get("avg_meal_cost", "varies by location")
    hotel_cost = ctx.get("avg_hotel_cost", "varies by category")
    neighborhoods = ctx.get("neighborhoods", "")
    food_districts = ctx.get("food_districts", "local markets and food streets")
    venues_raw = ctx.get("top_venues", "")
    top_venues = [v.strip().lstrip("- ") for v in venues_raw.split("\n") if v.strip().lstrip("- ")] if venues_raw else []

    if any(w in msg for w in ["flight", "plane", "airline", "fly", "book flight"]):
        return (
            f"✈️ **Flight tips for {dest}:**\n\n"
            "**Best booking windows:**\n"
            "- International routes: 6–8 weeks ahead\n"
            "- Domestic routes: 3–4 weeks ahead\n"
            "- Avoid Fridays & Sundays — prices peak\n\n"
            "**Save money:**\n"
            "- Search in incognito mode\n"
            "- Tuesday/Wednesday departures are cheapest\n"
            "- Set fare alerts on Google Flights or Skyscanner\n"
            "- Check nearby airports for cheaper options\n\n"
            f"**Cabin classes:** Economy → Business adds ~40% more legroom on long hauls to {dest}.\n\n"
            "Want me to help narrow down airlines or departure times? 🌍"
        )

    if any(w in msg for w in ["hotel", "stay", "accommodation", "hostel", "resort", "where to stay"]):
        hoods = neighborhoods.split(", ")[:3] if neighborhoods else [dest]
        hood_str = ", ".join(hoods)
        return (
            f"🏨 **Where to stay in {dest}:**\n\n"
            f"**Best neighbourhoods:** {hood_str}\n\n"
            f"**Actual cost range:** {hotel_cost}\n\n"
            "**Booking tips:**\n"
            "- Book directly with the hotel for best rate + possible upgrade\n"
            "- Read cancellation policy before confirming\n"
            "- Rating 8.5+ on Booking.com = genuinely excellent\n\n"
            "**Star rating reality:**\n"
            "- ⭐⭐⭐ = Clean, comfortable, good value\n"
            "- ⭐⭐⭐⭐ = Great amenities, reliable service\n"
            "- ⭐⭐⭐⭐⭐ = World-class experience\n\n"
            f"Want a specific neighbourhood recommendation in {dest}? 🗺️"
        )

    if any(w in msg for w in ["food", "eat", "restaurant", "cuisine", "dining", "street food", "local food"]):
        food_str = food_districts.split(",")[0].strip() if food_districts else dest
        venues_str = f" Try **{top_venues[1].split(',')[0]}** for an iconic local experience." if len(top_venues) > 1 else ""
        return (
            f"🍽️ **Food guide for {dest}:**\n\n"
            f"**Best food areas:** {food_districts}\n\n"
            f"**Realistic meal costs:** {meal_cost}\n\n"
            "**How to eat like a local:**\n"
            "- Eat where you see locals queuing, not tourists\n"
            f"- Head to **{food_str}** for the most authentic options\n"
            "- Lunch is almost always cheaper than dinner for the same quality\n"
            "- Ask for the 'daily special' — freshest and best value\n"
            f"{venues_str}\n\n"
            f"Want dish recommendations specific to {dest}? 🌶️"
        )

    if any(w in msg for w in ["transport", "getting around", "metro", "bus", "taxi", "uber", "train", "transit"]):
        return (
            f"🚌 **Getting around {dest}:**\n\n"
            f"**Your options:** {transport}\n\n"
            "**General tips:**\n"
            "- Get a local SIM or eSIM on arrival — saves 80% vs roaming\n"
            "- Download the offline map (Google Maps or Maps.me) before you land\n"
            "- Public transport is almost always cheaper and faster than taxis in city centres\n"
            "- Rideshare apps (Uber/Grab/Bolt depending on region) beat street taxis for pricing\n\n"
            f"Want a specific route or timing advice for {dest}? 🗺️"
        )

    if any(w in msg for w in ["visa", "passport", "document", "entry", "requirement"]):
        return (
            f"🛂 **Visa & entry for {dest}:**\n\n"
            "**Always verify on the official embassy website** — rules change frequently.\n\n"
            "**Common entry types:**\n"
            "- **Visa-Free:** Just your passport (check 6-month validity rule)\n"
            "- **Visa on Arrival:** Get it at the airport, have $30–50 USD cash ready\n"
            "- **eVisa:** Apply online 24–72 hours before travel\n"
            "- **Embassy Visa:** Apply weeks or months in advance\n\n"
            "**Documents to carry:**\n"
            "- Return flight ticket + hotel booking confirmation\n"
            "- Travel insurance documents\n"
            "- Bank statement showing sufficient funds\n\n"
            "⚠️ Always check your specific country's requirements on the official foreign affairs website. 🌍"
        )

    if any(w in msg for w in ["budget", "cost", "money", "cheap", "save", "expensive", "afford", "price"]):
        return (
            f"💰 **Budget breakdown for {dest}:**\n\n"
            f"**Meals:** {meal_cost}\n"
            f"**Hotels:** {hotel_cost}\n"
            f"**Transport:** {transport}\n\n"
            "**Top money-saving tips:**\n"
            "1. Eat at local neighbourhood spots, not the tourist zone\n"
            "2. Use public transport with a day/week pass\n"
            "3. Buy a local SIM card (saves ~$50+ on roaming)\n"
            "4. Book activities directly — avoid hotel concierge markup\n"
            "5. Travel shoulder season (May–Jun, Sep–Oct) for 20–40% savings\n\n"
            "**Currency:** Always pay in local currency — decline Dynamic Currency Conversion (DCC).\n\n"
            f"Want a day-by-day budget estimate for {dest}? 🎯"
        )

    if any(w in msg for w in ["see", "visit", "attraction", "things to do", "sightseeing", "must", "recommend"]):
        if top_venues:
            venue_list = "\n".join(f"- {v}" for v in top_venues[:6])
            return (
                f"🗺️ **Top things to see in {dest}:**\n\n"
                f"{venue_list}\n\n"
                f"**Food & nightlife:** {food_districts}\n\n"
                f"**Neighbourhoods to explore:** {neighborhoods}\n\n"
                f"These are real, verified attractions in {dest}. Want me to build a day-by-day plan around them? 📅"
            )

    if any(w in msg for w in ["pack", "luggage", "bag", "bring", "carry", "suitcase"]):
        return (
            f"🎒 **Packing for {dest}:**\n\n"
            "**Essential documents:**\n"
            "- Passport + 2 photocopies (store one digitally)\n"
            "- Travel insurance certificate\n"
            "- Emergency contacts card\n\n"
            "**Tech:**\n"
            "- Universal power adapter\n"
            "- 10,000mAh+ power bank\n"
            "- Noise-cancelling headphones for flights\n\n"
            "**Clothing rule:** Lay out everything you want to pack — then put half back. 😄\n\n"
            "**Liquids (carry-on):** Max 100ml per container in 1L clear bag.\n\n"
            "**Pro tip:** Pack one empty foldable bag for shopping — you'll thank yourself later. 🛍️"
        )

    # Default helpful response
    venue_teaser = f"\n\nFor {dest} specifically, top spots include: **{top_venues[0].split(',')[0]}**, **{top_venues[1].split(',')[0]}**." if len(top_venues) >= 2 else ""
    return (
        f"Hey! I'm ARIA, your AI travel concierge. 🌍\n\n"
        f"I'm here to help you plan the perfect trip to **{dest}**. Ask me about:\n\n"
        "- ✈️ Flights — booking timing, airlines, seat tips\n"
        "- 🏨 Hotels — neighbourhoods, star ratings, booking strategy\n"
        "- 🍽️ Food — where locals actually eat, real costs\n"
        "- 🚌 Transport — how to get around efficiently\n"
        "- 💰 Budget — real cost breakdowns, saving tips\n"
        "- 🛂 Visas — entry requirements and documents\n"
        "- 🗺️ Attractions — verified real places to visit\n"
        f"{venue_teaser}\n\n"
        "What would you like to know? 🎯"
    )
