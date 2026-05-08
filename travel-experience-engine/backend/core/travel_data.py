import random
from datetime import datetime, timedelta

# ---------------------------------------------------------------------------
# Destination-specific curated packages
# Source: real venues, shows, experiences known for each city
# ---------------------------------------------------------------------------
DESTINATION_PACKAGES = {
    "paris": [
        {"name": "🎭 Moulin Rouge Cabaret Show", "category": "Shows & Events", "district": "Montmartre", "venue": "Moulin Rouge", "description": "World-famous cabaret show with champagne, dazzling costumes, and the iconic cancan dance. A Paris institution since 1889.", "price": 185, "duration": "2h", "rating": 4.8, "reviews": 12400, "includes": ["Show ticket", "Half-bottle Champagne", "Priority entry"], "availability": "Nightly 9PM & 11PM", "badge": "Best Seller"},
        {"name": "🗼 Eiffel Tower Summit + Champagne", "category": "Experiences", "district": "Champ de Mars", "venue": "Eiffel Tower", "description": "Skip-the-line access to the summit with a glass of Champagne at the top. Panoramic views of Paris by day or night.", "price": 95, "duration": "2h", "rating": 4.9, "reviews": 28600, "includes": ["Summit ticket", "Glass of Champagne", "Skip-the-line"], "availability": "Daily, multiple slots", "badge": "Top Rated"},
        {"name": "🚤 Seine River Dinner Cruise", "category": "Dining", "district": "Pont de l'Alma", "venue": "Bateaux Parisiens", "description": "Gourmet 3-course dinner while gliding past Notre-Dame, the Louvre and illuminated bridges. Live music included.", "price": 145, "duration": "2.5h", "rating": 4.7, "reviews": 8900, "includes": ["3-course dinner", "Wine pairing", "Live music", "Return transfer"], "availability": "Nightly 7PM & 9:30PM", "badge": ""},
        {"name": "🏛️ Louvre VIP After-Hours Tour", "category": "Tours", "district": "1st Arrondissement", "venue": "Musée du Louvre", "description": "Private access after closing time — no crowds, just you and the Mona Lisa. Expert art historian guide included.", "price": 220, "duration": "3h", "rating": 4.9, "reviews": 3200, "includes": ["After-hours access", "Expert guide", "Small group max 8", "Welcome drink"], "availability": "Tue & Fri 6PM", "badge": "Exclusive"},
        {"name": "🧀 Montmartre Food & Wine District Tour", "category": "Tours", "district": "Montmartre (18th)", "venue": "Various", "description": "Wander hidden streets of Bohemian Montmartre tasting artisan cheese, baguettes, macarons and local Pinot Noir.", "price": 75, "duration": "3h", "rating": 4.8, "reviews": 5600, "includes": ["8+ tastings", "Local guide", "Recipe card"], "availability": "Daily 10AM & 3PM", "badge": ""},
    ],
    "bali": [
        {"name": "🔥 Kecak Fire & Trance Dance", "category": "Shows & Events", "district": "Uluwatu Temple", "venue": "Pura Luhur Uluwatu", "description": "Ancient Hindu fire dance performed at cliff-top Uluwatu temple at sunset. 100+ chanting performers, dramatic flames, ocean backdrop.", "price": 35, "duration": "1.5h", "rating": 4.9, "reviews": 18700, "includes": ["Show ticket", "Temple sarong", "Sunset views"], "availability": "Daily at 6PM", "badge": "Must Do"},
        {"name": "🌋 Mt. Batur Sunrise Trek + Hot Spring", "category": "Adventures", "district": "Kintamani", "venue": "Mount Batur", "description": "3AM departure, summit by sunrise. Breakfast on the volcanic rim with views of Agung and Lombok. Relax in natural hot springs after.", "price": 85, "duration": "Full Day", "rating": 4.8, "reviews": 14200, "includes": ["Guide", "Breakfast at summit", "Hot spring entry", "Transport"], "availability": "Daily, departs 3AM", "badge": "Top Rated"},
        {"name": "🌿 Ubud Monkey Forest & Rice Terrace", "category": "Tours", "district": "Ubud", "venue": "Tegallalang", "description": "Sacred monkey forest sanctuary, Instagram-famous Tegallalang rice terraces, and a traditional Balinese lunch.", "price": 45, "duration": "Full Day", "rating": 4.7, "reviews": 22000, "includes": ["All entrance fees", "Balinese lunch", "Hotel pickup"], "availability": "Daily", "badge": ""},
        {"name": "🧘 Private Balinese Healing Ritual", "category": "Experiences", "district": "Ubud", "venue": "Sacred healing center", "description": "One-on-one with a Balian healer — traditional massage, flower bath, chakra reading, and fire blessing ceremony.", "price": 120, "duration": "3h", "rating": 4.9, "reviews": 2100, "includes": ["Healer session", "Flower bath", "Herbal tea", "Incense ceremony"], "availability": "By appointment", "badge": "Exclusive"},
        {"name": "🤿 Nusa Penida Snorkel & Manta Rays", "category": "Adventures", "district": "Nusa Penida Island", "venue": "Crystal Bay", "description": "Fast boat to Nusa Penida to swim with manta rays, explore Kelingking Beach, and snorkel in crystal water.", "price": 65, "duration": "Full Day", "rating": 4.8, "reviews": 9800, "includes": ["Speedboat", "Snorkel gear", "Lunch", "Guide"], "availability": "Daily 7AM", "badge": ""},
    ],
    "tokyo": [
        {"name": "🎌 TeamLab Borderless Digital Art", "category": "Shows & Events", "district": "Odaiba", "venue": "TeamLab Borderless", "description": "Immersive digital art museum with 70+ interactive exhibits — no maps, get lost in art. Booking weeks ahead recommended.", "price": 38, "duration": "3h+", "rating": 4.9, "reviews": 34500, "includes": ["Entry ticket", "Digital art experience", "Guided zones"], "availability": "Daily, timed entry", "badge": "Sell-Out"},
        {"name": "🍣 Tsukiji Outer Market Food Tour", "category": "Tours", "district": "Tsukiji (Chuo)", "venue": "Tsukiji Market Area", "description": "Early morning food walk through Japan's most famous market — fresh sushi breakfast, tamagoyaki, wagyu skewers, and matcha.", "price": 55, "duration": "2.5h", "rating": 4.9, "reviews": 11200, "includes": ["10+ tastings", "Expert food guide", "Market history"], "availability": "Tue-Sun 7AM", "badge": "Top Rated"},
        {"name": "🎭 Traditional Kabuki Theater", "category": "Shows & Events", "district": "Ginza", "venue": "Kabukiza Theatre", "description": "Kabuki — Japan's most dramatic art form. Watch master performers in elaborate costumes tell ancient samurai tales. English audio guide available.", "price": 80, "duration": "4h", "rating": 4.7, "reviews": 6700, "includes": ["Theatre ticket", "English audio guide", "Programme booklet"], "availability": "Multiple shows daily", "badge": "Cultural Icon"},
        {"name": "🍜 Ramen Masterclass in Shinjuku", "category": "Experiences", "district": "Shinjuku", "venue": "Ramen cooking school", "description": "Learn to make authentic tonkotsu, miso and shoyu ramen from scratch with a professional Japanese chef. Take recipe home.", "price": 70, "duration": "3h", "rating": 4.8, "reviews": 4500, "includes": ["Ingredients", "Chef instruction", "Full meal", "Recipe card", "Sake tasting"], "availability": "Daily 10AM & 3PM", "badge": ""},
        {"name": "🗼 Tokyo Tower Night View + Cocktails", "category": "Experiences", "district": "Minato", "venue": "Tokyo Tower Sky Lounge", "description": "Reserve a spot at the exclusive observation bar. Craft cocktails, panoramic night views over the entire city.", "price": 95, "duration": "2h", "rating": 4.8, "reviews": 3800, "includes": ["Observation deck", "2 cocktails", "Reservation guarantee"], "availability": "Fri-Sun from 7PM", "badge": ""},
    ],
    "new york": [
        {"name": "🎭 Broadway Musical (Priority Seats)", "category": "Shows & Events", "district": "Theater District (Midtown)", "venue": "Broadway", "description": "Front-section seats to the hottest Broadway show this season — Lion King, Hamilton, Wicked, Chicago, and more. Pre-show cocktails included.", "price": 195, "duration": "2.5h", "rating": 4.9, "reviews": 45000, "includes": ["Priority seating", "Pre-show cocktail", "Programme", "No booking fee"], "availability": "Tue-Sun, matinee & evening", "badge": "Must Do"},
        {"name": "🚁 NYC Helicopter Tour", "category": "Adventures", "district": "Midtown", "venue": "VIP Helipad, 30th St", "description": "15-minute helicopter ride over Manhattan — Central Park, Brooklyn Bridge, Statue of Liberty, and the full skyline at once.", "price": 250, "duration": "15-20 min", "rating": 4.9, "reviews": 7800, "includes": ["Flight", "Headset commentary", "Souvenir photo"], "availability": "Daily 9AM-6PM", "badge": "Wow Factor"},
        {"name": "🍕 Brooklyn Neighborhoods Food Tour", "category": "Tours", "district": "DUMBO, Williamsburg", "venue": "Various Brooklyn spots", "description": "Cross the Brooklyn Bridge on foot, explore DUMBO's arts scene, and eat your way through Williamsburg's best food spots.", "price": 65, "duration": "3h", "rating": 4.8, "reviews": 9200, "includes": ["8+ food stops", "Bridge walk guide", "Subway card"], "availability": "Daily 10AM & 2PM", "badge": ""},
        {"name": "🗽 Statue of Liberty Crown Access", "category": "Tours", "district": "Liberty Island", "venue": "Statue of Liberty", "description": "Extremely rare crown access (only 240 people/day). Ferry + pedestal + crown climb + Ellis Island. Must book 3 months ahead.", "price": 140, "duration": "Full Day", "rating": 5.0, "reviews": 1200, "includes": ["Crown access", "Ferry", "Ellis Island", "Ranger guide"], "availability": "Daily, limited", "badge": "Rare Access"},
        {"name": "🎶 Jazz & Blues Harlem Night Tour", "category": "Shows & Events", "district": "Harlem (Upper Manhattan)", "venue": "Multiple jazz clubs", "description": "Evening tour of 3 legendary Harlem jazz clubs with VIP entry, light dinner, and the history of the Harlem Renaissance.", "price": 110, "duration": "4h", "rating": 4.8, "reviews": 3400, "includes": ["3 club entries", "Light dinner", "Music historian guide", "VIP access"], "availability": "Fri & Sat from 7PM", "badge": ""},
    ],
    "dubai": [
        {"name": "🏜️ Desert Safari + Bedouin Dinner", "category": "Adventures", "district": "Dubai Desert Conservation", "venue": "Al Maha Desert", "description": "Dune bashing in 4x4, camel ride at sunset, then a magical Bedouin camp dinner under the stars with live oud music and belly dance.", "price": 95, "duration": "7h", "rating": 4.9, "reviews": 32000, "includes": ["4x4 dune bashing", "Camel ride", "BBQ dinner", "Shows", "Henna", "Hotel transfer"], "availability": "Daily 3PM-10PM", "badge": "Best Seller"},
        {"name": "🌇 Burj Khalifa Top Floors + Sunset", "category": "Experiences", "district": "Downtown Dubai", "venue": "Burj Khalifa 124th & 125th", "description": "Timed-entry sunset slot at the world's tallest building. Watch the city transition from golden hour to neon night.", "price": 75, "duration": "2h", "rating": 4.8, "reviews": 21000, "includes": ["124th & 125th floor access", "At the Top experience", "Sunset time slot"], "availability": "Daily, timed slots", "badge": ""},
        {"name": "🛥️ Dubai Creek Dhow Dinner Cruise", "category": "Dining", "district": "Dubai Creek, Deira", "venue": "Traditional Dhow Cruise", "description": "Float past the gold and spice souks on a traditional wooden dhow. International buffet, unlimited drinks, Tanoura dance show.", "price": 65, "duration": "2h", "rating": 4.7, "reviews": 15600, "includes": ["Buffet dinner", "Soft drinks", "Tanoura show", "Hotel transfer"], "availability": "Nightly 7PM", "badge": ""},
        {"name": "🎢 IMG Worlds of Adventure Pass", "category": "Shows & Events", "district": "City of Arabia", "venue": "IMG Worlds", "description": "World's largest indoor theme park — Marvel, Cartoon Network, Dinosaur, and Lost Valley zones. Unlimited rides all day.", "price": 100, "duration": "Full Day", "rating": 4.6, "reviews": 8900, "includes": ["All rides", "4 zones", "Marvel meets & greets"], "availability": "Daily 11AM-10PM", "badge": ""},
    ],
    "london": [
        {"name": "🎭 West End Musical (Premium Seats)", "category": "Shows & Events", "district": "West End, Covent Garden", "venue": "Various West End Theatres", "description": "Premium stalls or dress circle seats for a West End show — Phantom of the Opera, Mamma Mia, Les Misérables. Programme included.", "price": 150, "duration": "2.5h", "rating": 4.9, "reviews": 38000, "includes": ["Premium seats", "Programme", "No booking fee"], "availability": "Nightly + matinees", "badge": "Must Do"},
        {"name": "🍺 Jack the Ripper Evening Tour", "category": "Tours", "district": "Whitechapel, East London", "venue": "Starting: Whitechapel Station", "description": "Walk the actual streets of the 1888 murders with an expert historian guide. Pubs, dark alleyways, and the full unsolved mystery.", "price": 25, "duration": "2h", "rating": 4.8, "reviews": 22000, "includes": ["Expert guide", "Historic maps", "Pub visit"], "availability": "Nightly 7:30PM", "badge": ""},
        {"name": "🏰 Tower of London Crown Jewels Tour", "category": "Tours", "district": "City of London", "venue": "HM Tower of London", "description": "Skip-the-line entry with a Yeoman Warder ('Beefeater') storytelling tour. See the actual Crown Jewels, Koh-i-Noor diamond, and the ravens.", "price": 55, "duration": "3h", "rating": 4.8, "reviews": 19500, "includes": ["Skip-the-line", "Yeoman guide", "Crown Jewels access"], "availability": "Daily 9AM-4:30PM", "badge": ""},
        {"name": "🍽️ Borough Market Street Food Feast", "category": "Tours", "district": "Southwark, SE1", "venue": "Borough Market", "description": "London's oldest food market with a knowledgeable guide. Sample: Raclette, Scotch eggs, artisan cheese, Ethiopian injera, and more.", "price": 50, "duration": "2.5h", "rating": 4.8, "reviews": 7600, "includes": ["8+ tastings", "Market guide", "Recipes"], "availability": "Thu-Sat 10AM", "badge": ""},
    ],
    "rome": [
        {"name": "🏛️ Colosseum Gladiator Arena Floor", "category": "Experiences", "district": "Celio, Centro Storico", "venue": "Colosseum", "description": "Step onto the actual wooden arena floor where gladiators once fought — exclusive access included in this private VIP tour.", "price": 110, "duration": "2h", "rating": 4.9, "reviews": 14200, "includes": ["Arena floor access", "Expert archaeologist guide", "No waiting"], "availability": "Limited daily slots", "badge": "Exclusive"},
        {"name": "🍕 Trastevere Evening Food Tour", "category": "Tours", "district": "Trastevere", "venue": "Various trattorias", "description": "Rome's most charming neighbourhood at golden hour — taste supplì, cacio e pepe, gelato, and local Frascati wine at 6 stops.", "price": 68, "duration": "3h", "rating": 4.9, "reviews": 8900, "includes": ["6 food stops", "Wine & gelato", "Local guide"], "availability": "Daily 6PM", "badge": "Top Rated"},
        {"name": "🎨 Vatican Museums After-Hours Access", "category": "Experiences", "district": "Vatican City", "venue": "Vatican Museums", "description": "Private evening access after normal closing. Walk empty halls past 7km of art to the Sistine Chapel — just your small group.", "price": 175, "duration": "3h", "rating": 5.0, "reviews": 2800, "includes": ["After-hours entry", "Art historian guide", "Max 10 people", "Welcome reception"], "availability": "Mon & Wed evenings", "badge": "Rare"},
    ],
    "santorini": [
        {"name": "🌅 Oia Sunset Sailing + Volcanic Hot Springs", "category": "Adventures", "district": "Caldera / Oia", "venue": "Catamaran from Ammoudi Bay", "description": "Luxury catamaran around the caldera, swim in volcanic hot springs, snorkel in the Aegean, and watch the famous Oia sunset with cocktails.", "price": 130, "duration": "5h", "rating": 4.9, "reviews": 11000, "includes": ["Catamaran", "BBQ lunch", "Open bar", "Snorkel gear", "Hot springs"], "availability": "Daily 3PM", "badge": "Best Seller"},
        {"name": "🍷 Caldera Wine & Volcanic Tour", "category": "Tours", "district": "Megalochori & Pyrgos", "venue": "Santo Wines & Estate Argyros", "description": "Visit Santorini's two finest wineries, taste Assyrtiko white wines unique to volcanic soil, tour the caldera views between stops.", "price": 85, "duration": "Half Day", "rating": 4.8, "reviews": 5600, "includes": ["2 winery visits", "8 wine tastings", "Meze plate", "Sommelier guide"], "availability": "Daily 10AM & 3PM", "badge": ""},
    ],
    "sydney": [
        {"name": "🎶 Sydney Opera House Backstage Tour", "category": "Experiences", "district": "Sydney CBD, Circular Quay", "venue": "Sydney Opera House", "description": "Access areas closed to the public — dressing rooms, stage, Joan Sutherland Theatre. Combines with a world-class performance ticket.", "price": 140, "duration": "3h", "rating": 4.9, "reviews": 9800, "includes": ["Backstage access", "Performance ticket", "Champagne interval"], "availability": "Select dates, 10AM & 2PM", "badge": ""},
        {"name": "🏄 Bondi to Coogee Coastal Walk + Surf", "category": "Adventures", "district": "Bondi Beach, Eastern Suburbs", "venue": "Bondi Beach", "description": "Epic 6km coastal cliff walk from Bondi to Coogee, then a beginner surf lesson on world-famous Bondi Beach. Iconic Sydney day.", "price": 75, "duration": "Full Day", "rating": 4.8, "reviews": 7200, "includes": ["Surf lesson + board", "Guide", "Lunch"], "availability": "Daily 9AM", "badge": "Top Rated"},
    ],
    "bangkok": [
        {"name": "🛺 Tuk-Tuk Bangkok Night Market Crawl", "category": "Tours", "district": "Ratchada, Chatuchak", "venue": "Train Night Market & Rot Fai", "description": "Ride tuk-tuks between Bangkok's best night markets — Jodd Fairs, Rot Fai, and Ratchada. Eat street food, shop vintage, watch Muay Thai.", "price": 42, "duration": "4h", "rating": 4.8, "reviews": 13400, "includes": ["Tuk-tuk rides", "5 food tastings", "Muay Thai entry", "Local guide"], "availability": "Daily 6PM", "badge": "Best Seller"},
        {"name": "🥊 Muay Thai Evening + Dinner", "category": "Shows & Events", "district": "Ratchadamnoen, Old Bangkok", "venue": "Rajadamnern Stadium", "description": "Ringside seats at Thailand's oldest Muay Thai stadium. Watch 5 championship bouts, then eat pad Thai on Khao San Road.", "price": 78, "duration": "4h", "rating": 4.9, "reviews": 8700, "includes": ["Ringside ticket", "Pad Thai dinner", "Hotel transfer"], "availability": "Mon, Wed, Thu, Sun", "badge": "Iconic"},
        {"name": "🛶 Chao Phraya Long-Tail Boat Tour", "category": "Tours", "district": "Klong Bangkok Noi", "venue": "Chao Phraya River", "description": "Zoom through narrow Bangkok canals in a traditional long-tail boat. Visit floating markets, Wat Arun, and hidden golden temples.", "price": 55, "duration": "3h", "rating": 4.8, "reviews": 11200, "includes": ["Long-tail boat", "All temple entries", "English guide"], "availability": "Daily 7AM & 2PM", "badge": ""},
    ],
    "maldives": [
        {"name": "🦈 Shark & Ray Night Snorkel", "category": "Adventures", "district": "House Reef, North Malé Atoll", "venue": "Open ocean, night dive site", "description": "Snorkel under LED lights as nurse sharks and manta rays glide beneath you. Marine biologist guide explains the ecosystem.", "price": 95, "duration": "2h", "rating": 4.9, "reviews": 3200, "includes": ["Snorkel gear", "LED torch", "Marine biologist", "Boat transfer"], "availability": "Daily 8PM", "badge": "Bucket List"},
        {"name": "🌅 Overwater Bungalow Sunrise Yoga", "category": "Experiences", "district": "Various resort atolls", "venue": "Overwater deck", "description": "Private sunrise yoga session on an overwater deck as the Indian Ocean turns gold. Followed by açaí bowl breakfast.", "price": 80, "duration": "2h", "rating": 5.0, "reviews": 1800, "includes": ["Yoga instructor", "Breakfast", "Ocean views"], "availability": "Daily 6AM", "badge": ""},
        {"name": "🚤 Private Island Picnic & Snorkel", "category": "Experiences", "district": "Uninhabited sandbank island", "venue": "Private sandbank", "description": "Your own private sandbank for 4 hours — hammock, champagne picnic, snorkel equipment, and a chef who comes with you.", "price": 350, "duration": "4h", "rating": 5.0, "reviews": 980, "includes": ["Speedboat", "Private island", "Champagne picnic", "Snorkel gear", "Chef"], "availability": "Daily, booking required", "badge": "Ultra Exclusive"},
    ],
}

# Generic package templates for any destination not in the curated list
GENERIC_PACKAGES = [
    {"name_tpl": "🎭 {dest} Evening Show & Dinner", "category": "Shows & Events", "district_tpl": "Entertainment District, {dest}", "desc_tpl": "Enjoy a premier evening show followed by a curated dinner at a top-rated {dest} restaurant. Immerse yourself in the local entertainment culture.", "price_base": 95, "duration": "3h", "badge": "Popular", "includes": ["Show ticket", "3-course dinner", "Host guide"]},
    {"name_tpl": "🏛️ {dest} Heritage & Hidden Gems Tour", "category": "Tours", "district_tpl": "Old Quarter, {dest}", "desc_tpl": "Walk the most historic streets of {dest} with an expert local historian. Discover hidden courtyards, ancient architecture, and stories no guidebook covers.", "price_base": 55, "duration": "3h", "badge": "", "includes": ["Expert guide", "Hidden site access", "Local refreshments"]},
    {"name_tpl": "🍽️ {dest} Street Food Night Safari", "category": "Tours", "district_tpl": "Night Market District, {dest}", "desc_tpl": "Follow a local foodie through {dest}'s best street food stalls — 8+ tastings covering the most iconic local dishes and drinks.", "price_base": 50, "duration": "2.5h", "badge": "Top Rated", "includes": ["8+ tastings", "Local guide", "Recipes booklet"]},
    {"name_tpl": "📸 {dest} Photography Walk", "category": "Experiences", "district_tpl": "Scenic Quarter, {dest}", "desc_tpl": "A pro photographer takes you to {dest}'s most photogenic hidden spots at golden hour. Editing tips included, receive 10 edited photos.", "price_base": 65, "duration": "2h", "badge": "", "includes": ["Pro photographer guide", "10 edited photos", "Editing tips workshop"]},
    {"name_tpl": "🌿 {dest} Wellness & Spa Day Package", "category": "Experiences", "district_tpl": "Wellness District, {dest}", "desc_tpl": "Full-day spa immersion with signature treatments inspired by local traditions. Include hot springs or hammam depending on local culture.", "price_base": 120, "duration": "Full Day", "badge": "", "includes": ["3 treatments", "Traditional lunch", "Wellness consultation"]},
    {"name_tpl": "⛵ {dest} Scenic Boat / Water Tour", "category": "Adventures", "district_tpl": "Waterfront, {dest}", "desc_tpl": "See {dest} from the water — scenic cruise covering the main landmarks, sunset cocktails, and expert commentary on the city's history from the water.", "price_base": 80, "duration": "2h", "badge": "", "includes": ["Boat ticket", "Drinks", "Sunset slot", "Commentary"]},
    {"name_tpl": "🎊 {dest} Private VIP City Experience", "category": "Experiences", "district_tpl": "City Centre, {dest}", "desc_tpl": "Fully private VIP tour tailored just for you — pick your top 5 must-sees in {dest}, skip all queues, private vehicle, and personal guide all day.", "price_base": 280, "duration": "Full Day", "badge": "Exclusive", "includes": ["Private guide", "Vehicle", "All skip-the-line entries", "Lunch", "Flexible itinerary"]},
]

def generate_packages(destination: str) -> list:
    key = destination.lower().strip()
    # Try exact match first, then partial match
    matched = DESTINATION_PACKAGES.get(key)
    if not matched:
        for k, v in DESTINATION_PACKAGES.items():
            if k in key or key in k:
                matched = v
                break
    if matched:
        packages = []
        for i, pkg in enumerate(matched):
            packages.append({
                "id": f"pkg-{key[:4]}-{i+1}",
                "name": pkg["name"],
                "category": pkg["category"],
                "district": pkg["district"],
                "venue": pkg["venue"],
                "description": pkg["description"],
                "price": pkg["price"],
                "duration": pkg["duration"],
                "rating": pkg["rating"],
                "reviews": pkg["reviews"],
                "includes": pkg["includes"],
                "availability": pkg["availability"],
                "badge": pkg["badge"],
            })
        return packages
    # Generic fallback with destination injected
    dest_title = destination.title()
    packages = []
    for i, tpl in enumerate(GENERIC_PACKAGES):
        packages.append({
            "id": f"pkg-gen-{i+1}",
            "name": tpl["name_tpl"].replace("{dest}", dest_title),
            "category": tpl["category"],
            "district": tpl["district_tpl"].replace("{dest}", dest_title),
            "venue": dest_title,
            "description": tpl["desc_tpl"].replace("{dest}", dest_title),
            "price": tpl["price_base"] + random.randint(-10, 20),
            "duration": tpl["duration"],
            "rating": round(random.uniform(4.5, 4.9), 1),
            "reviews": random.randint(800, 12000),
            "includes": tpl["includes"],
            "availability": "Daily, booking required",
            "badge": tpl["badge"],
        })
    return packages


AIRLINES = [
    {"code": "AA", "name": "American Airlines"},
    {"code": "DL", "name": "Delta Air Lines"},
    {"code": "UA", "name": "United Airlines"},
    {"code": "LH", "name": "Lufthansa"},
    {"code": "EK", "name": "Emirates"},
    {"code": "SQ", "name": "Singapore Airlines"},
    {"code": "QR", "name": "Qatar Airways"},
    {"code": "BA", "name": "British Airways"},
    {"code": "AF", "name": "Air France"},
    {"code": "TK", "name": "Turkish Airlines"},
]

HOTEL_CHAINS = ["Marriott", "Hilton", "Hyatt", "Sheraton", "IHG",
                "Four Seasons", "Ritz-Carlton", "Novotel", "Sofitel", "W Hotels",
                "Radisson", "Wyndham", "AccorHotels", "Mövenpick", "Anantara"]

HOTEL_ADJECTIVES = ["Grand", "Royal", "Imperial", "Elite", "Premium",
                    "Luxe", "Paradise", "Azure", "Golden", "Crystal",
                    "Horizon", "Prestige", "Majestic", "Serenity", "Zenith"]

AMENITIES_POOL = [
    "🏊 Pool", "🧖 Spa", "💪 Gym", "🍳 Free Breakfast", "🅿️ Free Parking",
    "🐾 Pet-Friendly", "📶 Free WiFi", "🚌 Airport Shuttle", "🍸 Rooftop Bar",
    "👔 Business Center", "🎾 Tennis Court", "⛱️ Beach Access", "🍽️ Restaurant",
    "♿ Accessible", "🧺 Laundry", "🔑 24h Concierge",
]

ACTIVITIES_BY_CATEGORY = {
    "beach": [
        ("🏄 Surfing Lesson", 65, "2h"),
        ("🤿 Snorkeling & Reef Tour", 55, "Half Day"),
        ("🚤 Speedboat Island Hop", 90, "Full Day"),
        ("🪸 Coral Restoration Dive", 120, "3h"),
        ("🏖️ Sunset Catamaran Cruise", 80, "2h"),
    ],
    "mountain": [
        ("🧗 Rock Climbing Adventure", 95, "Half Day"),
        ("🥾 Guided Summit Trek", 75, "Full Day"),
        ("🪂 Tandem Paragliding", 180, "1h"),
        ("🚵 Mountain Bike Trail", 60, "3h"),
        ("🌄 Sunrise Hike & Breakfast", 55, "4h"),
    ],
    "city": [
        ("🏛️ Skip-the-Line Museum Pass", 38, "3h"),
        ("🎭 Evening Theater & Dinner", 120, "3h"),
        ("🍜 Street Food Walking Tour", 45, "2h"),
        ("🚴 E-Bike City Exploration", 50, "3h"),
        ("🎨 Art Gallery Private Tour", 70, "2h"),
        ("🚢 River Sightseeing Cruise", 35, "1h"),
        ("📸 Photography Walking Tour", 40, "2h"),
    ],
    "culture": [
        ("🕌 Sacred Temple Tour", 30, "2h"),
        ("🧘 Yoga & Meditation Retreat", 55, "2h"),
        ("🏺 Pottery & Craft Workshop", 65, "2h"),
        ("🍵 Traditional Tea Ceremony", 40, "1h"),
        ("💃 Local Dance Class", 35, "1h"),
        ("🎋 Village Homestay Experience", 150, "Full Day"),
    ],
    "adventure": [
        ("🪂 Skydiving (Tandem)", 280, "Half Day"),
        ("🏎️ Formula Kart Racing", 85, "1h"),
        ("🚣 White Water Rafting", 95, "Half Day"),
        ("🦁 Wildlife Safari Drive", 160, "Full Day"),
        ("🤸 Bungee Jump", 130, "1h"),
        ("🛶 Kayak River Tour", 50, "2h"),
    ],
}

INCLUDES_POOL = ["Expert Guide", "All Equipment", "Transport", "Lunch", "Photos", "Insurance",
                 "Entrance Fees", "Refreshments", "Certificate", "Hotel Pickup"]


def generate_flights(origin: str, destination: str, date: str, passengers: int = 1):
    flights = []
    dest_short = (destination[:3]).upper()
    orig_short = (origin[:3]).upper()
    base_price = random.randint(220, 1100)

    for i in range(6):
        airline = random.choice(AIRLINES)
        dep_h = random.randint(5, 22)
        dep_m = random.choice([0, 10, 20, 30, 40, 50])
        dur_h = random.randint(2, 16)
        dur_m = random.choice([0, 15, 30, 45])
        arr_h = (dep_h + dur_h) % 24
        arr_m = (dep_m + dur_m) % 60
        stops = random.choices([0, 1, 2], weights=[50, 35, 15])[0]
        price_pp = base_price + random.randint(-80, 400)
        cabin = random.choices(
            ["Economy", "Premium Economy", "Business", "First"],
            weights=[55, 25, 15, 5]
        )[0]
        baggage_kg = {"Economy": 23, "Premium Economy": 30, "Business": 40, "First": 50}[cabin]

        flights.append({
            "id": f"FL{random.randint(10000, 99999)}",
            "airline": airline["name"],
            "airline_code": airline["code"],
            "flight_number": f"{airline['code']}{random.randint(100, 999)}",
            "origin": orig_short,
            "origin_full": origin,
            "destination": dest_short,
            "destination_full": destination,
            "departure": f"{dep_h:02d}:{dep_m:02d}",
            "arrival": f"{arr_h:02d}:{arr_m:02d}",
            "duration": f"{dur_h}h {dur_m:02d}m",
            "stops": stops,
            "stop_label": ["Non-stop", "1 Stop", "2 Stops"][stops],
            "price": round(price_pp * passengers, 2),
            "price_per_person": round(price_pp, 2),
            "class": cabin,
            "baggage_kg": baggage_kg,
            "seats_left": random.randint(1, 18),
            "date": date,
            "refundable": random.choice([True, False]),
            "meal": cabin in ["Business", "First"],
        })

    flights.sort(key=lambda x: x["price"])
    return flights


def generate_hotels(destination: str, check_in: str, check_out: str, rooms: int = 1):
    hotels = []
    try:
        ci = datetime.strptime(check_in, "%Y-%m-%d")
        co = datetime.strptime(check_out, "%Y-%m-%d")
        nights = max(1, (co - ci).days)
    except Exception:
        nights = 3

    for i in range(7):
        chain = random.choice(HOTEL_CHAINS)
        adj = random.choice(HOTEL_ADJECTIVES)
        stars = random.choices([3, 4, 5], weights=[25, 45, 30])[0]
        base_price = 70 + (stars - 3) * 110 + random.randint(-20, 60)
        rating = round(random.uniform(7.2, 9.8), 1)
        amenities = random.sample(AMENITIES_POOL, random.randint(4, 8))
        num_reviews = random.randint(120, 4200)

        neighbourhood = random.choice([
            f"City Centre, {destination}", f"Old Town, {destination}",
            f"Beachfront, {destination}", f"Business District, {destination}",
            f"Historic Quarter, {destination}"
        ])

        hotels.append({
            "id": f"HTL{random.randint(10000, 99999)}",
            "name": f"{adj} {chain} {destination}",
            "stars": stars,
            "rating": rating,
            "rating_label": _rating_label(rating),
            "reviews": num_reviews,
            "neighbourhood": neighbourhood,
            "price_per_night": round(base_price, 2),
            "total_price": round(base_price * nights * rooms, 2),
            "nights": nights,
            "rooms": rooms,
            "amenities": amenities,
            "check_in": check_in,
            "check_out": check_out,
            "cancellation": random.choices(
                ["Free cancellation", "Free cancellation 48h before", "Non-refundable"],
                weights=[50, 30, 20]
            )[0],
            "breakfast_included": random.choice([True, True, False]),
            "room_types": random.sample(
                ["Standard Room", "Deluxe Room", "Junior Suite", "Ocean View", "Executive Suite"],
                random.randint(2, 4)
            ),
        })

    hotels.sort(key=lambda x: (-x["stars"], -x["rating"]))
    return hotels


def _rating_label(r: float) -> str:
    if r >= 9.0: return "Exceptional"
    if r >= 8.5: return "Superb"
    if r >= 8.0: return "Very Good"
    if r >= 7.5: return "Good"
    return "Pleasant"


def generate_activities(destination: str):
    dest_lower = destination.lower()
    categories = ["city"]

    if any(k in dest_lower for k in ["bali", "hawaii", "phuket", "maldives", "cancun",
                                      "miami", "sydney", "barcelona", "nice", "ibiza"]):
        categories.append("beach")
    if any(k in dest_lower for k in ["swiss", "nepal", "alps", "iceland", "colorado",
                                      "queenstown", "chamonix", "banff"]):
        categories.append("mountain")
    if any(k in dest_lower for k in ["japan", "tokyo", "kyoto", "bali", "india", "thailand",
                                      "cambodia", "myanmar", "morocco"]):
        categories.append("culture")
    if len(categories) < 3:
        categories.append("adventure")

    activities = []
    for cat in list(dict.fromkeys(categories))[:4]:
        pool = ACTIVITIES_BY_CATEGORY.get(cat, ACTIVITIES_BY_CATEGORY["city"])
        for (name, base_price, duration) in random.sample(pool, min(2, len(pool))):
            price = round(base_price + random.uniform(-10, 30), 2)
            activities.append({
                "id": f"ACT{random.randint(10000, 99999)}",
                "name": name,
                "category": cat.capitalize(),
                "destination": destination,
                "duration": duration,
                "price": price,
                "rating": round(random.uniform(4.1, 5.0), 1),
                "reviews": random.randint(40, 1200),
                "max_group": random.choice([8, 10, 12, 15, 20]),
                "includes": random.sample(INCLUDES_POOL, random.randint(2, 5)),
                "difficulty": random.choices(
                    ["Easy", "Moderate", "Challenging"],
                    weights=[50, 35, 15]
                )[0],
                "highlights": [
                    f"Discover the best of {destination}",
                    "Expert local guide included",
                    "Unforgettable memories guaranteed",
                ],
                "cancellation": "Free cancellation up to 24h before",
                "availability": random.choice(["Daily", "Mon-Sat", "Weekends", "Daily except Tuesday"]),
                "languages": random.sample(["English", "Spanish", "French", "German", "Mandarin"], 2),
            })

    return activities
