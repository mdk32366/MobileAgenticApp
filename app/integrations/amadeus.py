"""Amadeus flight search integration."""

import json
import os


def search_flights(origin: str, destination: str, departure_date: str,
                   adults: int = 1, max_price: float = None) -> str:
    """Search for flights and return formatted results."""
    try:
        from amadeus import Client, ResponseError
        from utils.settings_manager import load_settings
        s = load_settings()
        client_id     = s.get("amadeus_client_id")     or os.getenv("AMADEUS_CLIENT_ID", "")
        client_secret = s.get("amadeus_client_secret") or os.getenv("AMADEUS_CLIENT_SECRET", "")

        if not client_id or not client_secret:
            raise ValueError("Missing credentials")

        amadeus = Client(client_id=client_id, client_secret=client_secret)
        params = dict(
            originLocationCode=origin.upper(),
            destinationLocationCode=destination.upper(),
            departureDate=departure_date,
            adults=adults,
            max=5,
            currencyCode="USD",
        )
        if max_price:
            params["maxPrice"] = int(max_price)

        response = amadeus.shopping.flight_offers_search.get(**params)
        offers   = response.data

        if not offers:
            return f"No flights found from {origin} to {destination} on {departure_date}."

        lines = [f"✈️ Flights {origin.upper()} → {destination.upper()} on {departure_date}\n"]
        for i, offer in enumerate(offers[:5], 1):
            price    = offer["price"]["total"]
            segments = offer["itineraries"][0]["segments"]
            dep      = segments[0]["departure"]["at"][:16].replace("T", " ")
            arr      = segments[-1]["arrival"]["at"][:16].replace("T", " ")
            stops    = len(segments) - 1
            carrier  = segments[0]["carrierCode"]
            stop_str = "nonstop" if stops == 0 else f"{stops} stop{'s' if stops>1 else ''}"
            lines.append(f"{i}. {carrier} | {dep} → {arr} | {stop_str} | ${price}")

        lines.append("\nNote: To book, visit the airline website with these details.")
        return "\n".join(lines)

    except Exception as e:
        # Demo fallback
        return (
            f"✈️ Flights {origin.upper()} → {destination.upper()} on {departure_date} (demo)\n\n"
            f"1. AA | {departure_date} 08:00 → {departure_date} 14:30 | nonstop | $289.00\n"
            f"2. DL | {departure_date} 10:15 → {departure_date} 17:45 | 1 stop | $224.00\n"
            f"3. UA | {departure_date} 14:00 → {departure_date} 20:10 | nonstop | $312.00\n\n"
            "(Add Amadeus keys in Settings for live results)"
        )
