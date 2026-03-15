# ✈️ Flight Price Agent

An automated flight price tracking agent that monitors Google Flights 
and sends instant WhatsApp alerts when prices drop below your budget.

## How it works
1. Runs automatically every 6 hours via Pipedream
2. Searches Google Flights using SerpApi
3. Finds the cheapest flight for your route
4. Sends a WhatsApp message via CallMeBot if price is below threshold

## Tech Stack
- Python
- SerpApi (Google Flights data)
- CallMeBot (Free WhatsApp alerts)
- Pipedream (Automation scheduler)

## Setup
1. Get a free SerpApi key at serpapi.com
2. Activate CallMeBot on WhatsApp
3. Add your credentials to the config section
4. Deploy on Pipedream with a schedule trigger

## Config
Edit these values at the top of main.py:
- SERPAPI_KEY — your SerpApi key
- FROM_CITY — origin airport code e.g. YYZ
- TO_CITY — destination airport code e.g. AMD
- DEPART_DATE — departure date
- RETURN_DATE — return date
- THRESHOLD — alert if price drops below this amount in CAD