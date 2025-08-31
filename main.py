"""
Command‑line interface for the Fliff Betting Assistant AI.

This script lets you query upcoming sports events via The Odds API, estimate
your own probabilities for the outcomes, and compute expected value (EV) of
a bet.  Positive EV means a potentially profitable wager based on your
probability estimate and the market odds.  All evaluations are logged
to a CSV file for later analysis.

Before running, create a `.env` file with your The Odds API key:

    ODDS_API_KEY=your_api_key_here

Then run the script with:

    python3 main.py

You will be prompted to select a sport, choose a game, and enter your
probability estimate.
"""

import os
import sys
from datetime import datetime
from typing import List

from dotenv import load_dotenv

from odds_api import OddsAPI, Event
from utils import moneyline_to_decimal, calculate_expected_value

import pandas as pd


def prompt_sport() -> str:
    supported = {"nfl", "nba", "mlb", "ncaab"}
    while True:
        sport = input("Enter sport (nfl, nba, mlb, ncaab): ").strip().lower()
        if sport in supported:
            return sport
        print(f"Unsupported sport '{sport}'.  Supported sports: {', '.join(sorted(supported))}.")


def display_events(events: List[Event]) -> None:
    print("\nUpcoming games:")
    for idx, event in enumerate(events):
        time_str = event.commence_time.strftime("%Y-%m-%d %H:%M UTC")
        home = event.home_team
        away = event.away_team
        ml_home = event.odds.home if event.odds.home is not None else "N/A"
        ml_away = event.odds.away if event.odds.away is not None else "N/A"
        print(f"[{idx}] {away} at {home} on {time_str} (ML: home {ml_home}, away {ml_away})")


def prompt_event_index(num_events: int) -> int:
    while True:
        try:
            idx = int(input(f"Select a game by index (0‑{num_events - 1}): "))
            if 0 <= idx < num_events:
                return idx
            print(f"Index must be between 0 and {num_events - 1}.")
        except ValueError:
            print("Please enter a valid integer index.")


def prompt_team_choice(event: Event) -> str:
    while True:
        choice = input(f"Which team do you want to evaluate? (home: {event.home_team}, away: {event.away_team}): ").strip().lower()
        if choice in {"home", "away"}:
            return choice
        print("Please type 'home' or 'away'.")


def prompt_probability() -> float:
    while True:
        try:
            prob = float(input("Enter your estimated probability of winning (0‑100%): "))
            if 0.0 <= prob <= 100.0:
                return prob / 100.0
            print("Probability must be between 0 and 100.")
        except ValueError:
            print("Please enter a numeric probability.")


def log_result(event: Event, team: str, probability: float, decimal_odds: float, ev: float) -> None:
    """Append the evaluation to a CSV log file."""
    # Ensure logs directory exists
    os.makedirs("logs", exist_ok=True)
    date_str = datetime.utcnow().strftime("%Y-%m-%d")
    filename = f"logs/bet_logs_{date_str}.csv"
    row = {
        "timestamp": datetime.utcnow().isoformat(),
        "event_id": event.id,
        "commence_time": event.commence_time.isoformat(),
        "home_team": event.home_team,
        "away_team": event.away_team,
        "side": team,
        "moneyline": event.odds.home if team == "home" else event.odds.away,
        "decimal_odds": decimal_odds,
        "estimated_prob": probability,
        "expected_value": ev,
    }
    df = pd.DataFrame([row])
    # Append to CSV without header if file exists
    write_header = not os.path.exists(filename)
    df.to_csv(filename, mode="a", header=write_header, index=False)


def main() -> None:
    load_dotenv()
    api_key = os.getenv("ODDS_API_KEY")
    if not api_key:
        print("Error: ODDS_API_KEY not found.  Please create a .env file with your API key.")
        sys.exit(1)
    api = OddsAPI(api_key)
    sport = prompt_sport()
    events = api.get_upcoming_events(sport)
    if not events:
        print("No upcoming events found or failed to fetch odds.")
        sys.exit(1)
    display_events(events)
    idx = prompt_event_index(len(events))
    event = events[idx]
    team_choice = prompt_team_choice(event)
    # Determine moneyline for chosen team
    moneyline = event.odds.home if team_choice == "home" else event.odds.away
    if moneyline is None:
        print("No moneyline available for the selected team.")
        sys.exit(1)
    decimal_odds = moneyline_to_decimal(moneyline)
    prob = prompt_probability()
    ev = calculate_expected_value(prob, decimal_odds)
    # Display result
    print("\n--- Evaluation ---")
    print(f"Match: {event.away_team} at {event.home_team}")
    print(f"Side: {team_choice} ({event.home_team if team_choice == 'home' else event.away_team})")
    print(f"Moneyline: {moneyline} (decimal {decimal_odds:.2f})")
    print(f"Your probability estimate: {prob * 100:.1f}%")
    print(f"Expected value per unit stake: {ev:.3f}")
    if ev > 0:
        print("This is a positive EV bet (according to your probability estimate).")
    else:
        print("This is a negative EV bet (according to your probability estimate).")
    # Log the result
    log_result(event, team_choice, prob, decimal_odds, ev)
    print(f"Evaluation logged to CSV file in the 'logs' directory.\n")


if __name__ == "__main__":
    main()