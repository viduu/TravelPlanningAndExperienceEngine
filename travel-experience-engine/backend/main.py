from fastapi import FastAPI, HTTPException, Body
from fastapi.staticfiles import StaticFiles
import os
import uuid
from datetime import datetime
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from core.ai import generate_itinerary, refine_itinerary, chat_with_persona
from core.realtime import get_simulated_update, get_live_context
from core.travel_data import generate_flights, generate_hotels, generate_activities, generate_packages
from api.models.itinerary import (
    ItineraryRequest, RefineRequest, ChatRequest,
    FlightSearchRequest, HotelSearchRequest, ActivitySearchRequest, BookingRequest,
    PackageSearchRequest
)

app = FastAPI(title="Travel Experience Engine API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory booking store (replace with DB in production)
_bookings: list = []


# ── Health ────────────────────────────────────────────────
@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


# ── Itinerary ─────────────────────────────────────────────
@app.post("/api/generate-itinerary")
async def api_generate_itinerary(req: ItineraryRequest):
    live_context = get_live_context(req.destination)
    result = await generate_itinerary(req, live_context)
    if not result:
        raise HTTPException(status_code=500, detail="Failed to generate itinerary")
    return result

@app.post("/api/simulate-update")
async def api_simulate_update(itinerary: dict = Body(...)):
    return {"context": get_simulated_update(itinerary)}

@app.post("/api/refine-itinerary")
async def api_refine_itinerary(req: RefineRequest):
    result = await refine_itinerary(req.current_itinerary, req.update_context)
    if not result:
        raise HTTPException(status_code=500, detail="Failed to refine itinerary")
    return result


# ── Chat / Concierge ──────────────────────────────────────
@app.post("/api/chat")
async def api_chat(req: ChatRequest):
    destination = ""
    enriched_message = req.message

    if req.context:
        destination = req.context.get("destination", "")
        booking_list = req.context.get("bookings", [])
        ctx_parts = []
        if destination:
            ctx_parts.append(f"User is planning a trip to: {destination}")
        if booking_list:
            types = ", ".join(b.get("type", "") for b in booking_list)
            ctx_parts.append(f"User has {len(booking_list)} confirmed booking(s): {types}")
        if ctx_parts:
            enriched_message = f"[TRIP CONTEXT: {'; '.join(ctx_parts)}]\n\n{req.message}"

    response = await chat_with_persona(req.persona, enriched_message, req.history, destination=destination)
    return {"response": response}


# ── Flights ───────────────────────────────────────────────
@app.post("/api/search-flights")
async def search_flights(req: FlightSearchRequest):
    flights = generate_flights(req.origin, req.destination, req.date, req.passengers)
    return {"flights": flights, "count": len(flights)}

# ── Hotels ────────────────────────────────────────────────
@app.post("/api/search-hotels")
async def search_hotels(req: HotelSearchRequest):
    hotels = generate_hotels(req.destination, req.check_in, req.check_out, req.rooms)
    return {"hotels": hotels, "count": len(hotels)}

# ── Activities ────────────────────────────────────────────
@app.post("/api/search-activities")
async def search_activities(req: ActivitySearchRequest):
    activities = generate_activities(req.destination)
    return {"activities": activities, "count": len(activities)}

# ── Packages ──────────────────────────────────────────────
@app.post("/api/search-packages")
async def search_packages(req: PackageSearchRequest):
    packages = generate_packages(req.destination)
    return {"packages": packages, "count": len(packages)}

# ── Bookings ──────────────────────────────────────────────
@app.post("/api/book")
async def create_booking(req: BookingRequest):
    booking = {
        "booking_id": f"BK{uuid.uuid4().hex[:8].upper()}",
        "type": req.type,
        "item_id": req.item_id,
        "item_data": req.item_data,
        "traveler_name": req.traveler_name,
        "traveler_email": req.traveler_email,
        "total_price": req.total_price,
        "status": "Confirmed",
        "booked_at": datetime.utcnow().isoformat(),
    }
    _bookings.append(booking)
    return {"success": True, "booking": booking}

@app.get("/api/bookings")
async def get_bookings():
    return {"bookings": _bookings, "count": len(_bookings)}

@app.delete("/api/bookings/{booking_id}")
async def cancel_booking(booking_id: str):
    global _bookings
    before = len(_bookings)
    _bookings = [b for b in _bookings if b["booking_id"] != booking_id]
    if len(_bookings) == before:
        raise HTTPException(status_code=404, detail="Booking not found")
    return {"success": True, "message": f"Booking {booking_id} cancelled"}


# ── Static Frontend ───────────────────────────────────────
base_dir = os.path.dirname(__file__)
for path in [
    os.path.join(base_dir, "..", "frontend", "dist"),
    os.path.join(base_dir, "frontend", "dist")
]:
    if os.path.exists(path):
        app.mount("/", StaticFiles(directory=path, html=True), name="static")
        break
