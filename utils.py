"""
Utility functions for the Fliff Betting Assistant AI.

This module contains small helper functions to work with American moneyline odds
and to compute expected value (EV) of a wager.
"""

from typing import Union


def moneyline_to_decimal(moneyline: Union[int, float]) -> float:
    """Convert American moneyline odds to decimal odds.

    Moneyline odds are quoted as positive or negative values.  A positive number
    means the amount you would win on a $100 stake; a negative number indicates
    the amount you must stake to win $100.

    Args:
        moneyline: The American moneyline odds (e.g., +150 or -120).

    Returns:
        The equivalent decimal odds (e.g., 2.50 or 1.83).
    """
    ml = float(moneyline)
    if ml > 0:
        return (ml / 100.0) + 1.0
    else:
        # Negative moneyline: you must risk -ml to win 100
        return (100.0 / -ml) + 1.0


def calculate_expected_value(probability: float, decimal_odds: float) -> float:
    """Calculate the expected value of a bet.

    The expected value represents the amount you can expect to win (or lose) per unit stake,
    given the probability of the outcome and the payout.  It is defined as:

        EV = (P_win * (payout - stake)) - (P_lose * stake)

    where `payout` is `decimal_odds * stake` and stake is assumed to be 1 unit.

    For convenience, stake is assumed to be 1; therefore the EV can be simplified to:

        EV = P_win * (decimal_odds - 1) - P_lose

    Args:
        probability: Your estimated probability of winning (0 <= probability <= 1).
        decimal_odds: The decimal odds for the outcome.

    Returns:
        The expected value per unit stake.  Positive values indicate a potentially favorable bet.
    """
    if not 0.0 <= probability <= 1.0:
        raise ValueError("Probability must be between 0 and 1")
    payout_minus_stake = decimal_odds - 1.0
    p_lose = 1.0 - probability
    return probability * payout_minus_stake - p_lose