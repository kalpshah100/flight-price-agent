import json
import requests
import urllib.parse
import base64

def handler(pd: "pipedream"):

    # ── YOUR VALUES ──────────────────────────
    SERPAPI_KEY      = "your_serpapi_key_here"
    TWILIO_SID       = "your_twilio_sid_here"
    TWILIO_TOKEN     = "your_twilio_token_here"
    CALLMEBOT_APIKEY = "your_callmebot_key_here"
    PHONE_NUMBER     = "your_phone_number_here"
    THRESHOLD    = 1900  # change to your real budget later e.g. 750

    # ── YOUR FLIGHT ──────────────────────────
    FROM_CITY   = "YYZ"
    TO_CITY     = "AMD"
    DEPART_DATE = "2027-01-01"
    RETURN_DATE = "2027-02-01"

    # ── SEARCH FLIGHTS ────────────────────────
    print("Searching flights via Google Flights...")

    response = requests.get(
    "https://serpapi.com/search",
    params={
        "engine":        "google_flights",
        "departure_id":  FROM_CITY,
        "arrival_id":    TO_CITY,
        "outbound_date": DEPART_DATE,
        "return_date":   RETURN_DATE,
        "currency":      "CAD",
        "hl":            "en",
        "api_key":       SERPAPI_KEY
    },
    timeout=30
)

    data = response.json()

    if "error" in data:
        print(f"SerpApi error: {data['error']}")
        return

    best_flights  = data.get("best_flights", [])
    other_flights = data.get("other_flights", [])
    all_flights   = best_flights + other_flights

    print(f"Total flights found: {len(all_flights)}")

    if not all_flights:
        print("No flights found — check your route and dates")
        return

    # Print sample so we can see the data
    print("Sample flight:", all_flights[0])

    # ── FIND CHEAPEST ─────────────────────────
    def get_price(f):
        try:
            return float(str(f.get("price", 999999)).replace("$","").replace(",",""))
        except:
            return 999999

    cheapest       = min(all_flights, key=get_price)
    cheapest_price = get_price(cheapest)
    print(f"Cheapest price: ${cheapest_price} CAD")

    
   # ── SEND WHATSAPP VIA CALLMEBOT (FREE) ───
    if cheapest_price < THRESHOLD:
        flights_list = cheapest.get("flights", [])
        airline  = flights_list[0].get("airline", "N/A") if flights_list else "N/A"
        duration = cheapest.get("total_duration", "N/A")
        stops    = len(flights_list) - 1 if flights_list else 0

        CALLMEBOT_APIKEY = "your_callmebot_key_here"  # paste your key here
        PHONE_NUMBER     = "your_phone_number_here"             # your number WITHOUT + sign

        # Get booking link from SerpApi result
      # Get booking link
        booking_token = cheapest.get("booking_token", "")
        
        if booking_token:
            # This opens the exact flight selected
            booking_link = f"https://www.google.com/flights?hl=en#flt={booking_token}"
        else:
            # Fallback — opens Google Flights with your route prefilled
            booking_link = (
                f"https://www.google.com/flights?hl=en#flt="
                f"{FROM_CITY}.{TO_CITY}.{DEPART_DATE};"
                f"{TO_CITY}.{FROM_CITY}.{RETURN_DATE}"
                f";c:CAD;e:1;sd:1;t:f"
            )
        # Get direct airline links from the flight legs
        airline_links = []
        for leg in flights_list:
            airline_name = leg.get("airline", "")
            flight_num   = leg.get("flight_number", "")
            if airline_name and flight_num:
                airline_links.append(f"{airline_name} {flight_num}")

        # Build best possible booking link
        if booking_token:
            booking_link = f"https://www.google.com/flights?hl=en#flt={booking_token}"
        else:
            booking_link = (
                f"https://www.google.com/flights?hl=en#flt="
                f"{FROM_CITY}.{TO_CITY}.{DEPART_DATE};"
                f"{TO_CITY}.{FROM_CITY}.{RETURN_DATE}"
                f";c:CAD;e:1;sd:1;t:f"
            )

        # Also add a Skyscanner link as backup — always works
        skyscanner_link = (
            f"https://www.skyscanner.com/transport/flights/"
            f"{FROM_CITY.lower()}/{TO_CITY.lower()}/"
            f"{DEPART_DATE.replace('-', '')[2:]}/"
            f"{RETURN_DATE.replace('-', '')[2:]}/"
            f"?adults=1&currency=CAD"
        )

        message = (
            f"✈️ Flight Deal Found!\n"
            f"{FROM_CITY} → {TO_CITY}\n"
            f"Price: ${cheapest_price} CAD\n"
            f"Airline: {airline}\n"
            f"Stops: {stops}\n"
            f"Depart: {DEPART_DATE}\n"
            f"Return: {RETURN_DATE}\n"
            f"\n🔗 Google Flights: {booking_link}\n"
            f"🔗 Skyscanner: {skyscanner_link}"
        )

        # URL encode the message
        encoded_message = urllib.parse.quote(message)

        response = requests.get(
            f"https://api.callmebot.com/whatsapp.php?phone={PHONE_NUMBER}&text={encoded_message}&apikey={CALLMEBOT_APIKEY}",
            timeout=30
        )

        if response.status_code == 200:
            print("✅ WhatsApp sent successfully via CallMeBot!")
        else:
            print(f"CallMeBot error: {response.status_code} — {response.text}")
    else:
        print(f"Price ${cheapest_price} above threshold — no alert sent")