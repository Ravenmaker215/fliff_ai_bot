"""
Wrapper around The Odds API for retrieving sports betting lines.

The Odds API (https://the-odds-api.com/) provides live and historical odds for
various sports.  This module fetches upcoming events and returns moneyline
prices for head‑to‑head (h2h) markets.  You will need an API key, which can be
obtained for free at https://the-odds-api.com/.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import List, Dict, Optional
import os
import requests


@dataclass
class MoneylineOdds:
    home: Optional[int]
    away: Optional[int]


@dataclass
class Event:
    id: str
    commence_time: datetime
    home_team: str
    away_team: str
    odds: MoneylineOdds


class OddsAPI:
    """Simple client for The Odds API."""

    BASE_URL = "https://api.the-odds-api.com/v4/sports"

    def __init__(self, api_key: str) -> None:
        if not api_key:
            raise ValueError("API key must be provided")
        self.api_key = api_key

    def get_upcoming_events(self, sport: str) -> List[Event]:
        """Fetch upcoming events and their moneyline odds for a sport.

        Args:
            sport: A sport key supported by The Odds API, e.g. ``nfl``, ``nba``, ``mlb``, ``ncaab``.

        Returns:
            A list of `Event` objects.  If no events are available or the API call fails, an empty
            list is returned.
        """
        # Endpoint: /v4/sports/{sport}/odds
        url = f"{self.BASE_URL}/{sport}/odds"
        params = {
            "regions": "us",        # Only US sportsbooks
            "markets": "h2h",       # Moneyline (head‑to‑head) odds
            "oddsFormat": "american",
            "dateFormat": "iso",
            "apiKey": self.api_key,
        }
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
        except requests.RequestException as e:
            print(f"Error retrieving odds: {e}")
            return []

        try:
            data = response.json()
        except ValueError:
            print("Could not decode JSON response from The Odds API")
            return []

        events: List[Event] = []
        for entry in data:
            # Each entry corresponds to a game; we want the moneyline prices per sportsbook.
            # We'll choose the first bookmaker's odds as representative.
            key = entry.get("id")
            commence_time_str = entry.get("commence_time")
            try:
                commence_time = datetime.fromisoformat(commence_time_str.replace("Z", "+00:00"))
            except (TypeError, ValueError):
                commence_time = datetime.utcnow()
            home_team = entry.get("home_team")
            away_team = entry.get("away_team")
            ml_home: Optional[int] = None
            ml_away: Optional[int] = None

            bookmakers = entry.get("bookmakers", [])
            if bookmakers:
                # Use the first bookmaker's H2H market odds
                markets = bookmakers[0].get("markets", [])
                for market in markets:
                    if market.get("key") == "h2h":
                        outcomes = market.get("outcomes", [])
                        for outcome in outcomes:
                            if outcome.get("name") == home_team:
                                ml_home = int(outcome.get("price"))
                            elif outcome.get("name") == away_team:
                                ml_away = int(outcome.get("price"))
                        break
            event = Event(
                id=key,
                commence_time=commence_time,
                home_team=home_team,
                away_team=away_team,
                odds=MoneylineOdds(home=ml_home, away=ml_away),
            )
            events.append(event)
        return events