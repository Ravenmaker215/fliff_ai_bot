# Fliff Betting Assistant AI

This repository contains a simple template for building a **local betting assistant** you can run on your own computer.  It is not a gambling bot and **it does not place bets for you**—instead, it helps you gather betting odds, calculate expected value (EV) based on your own probability estimates, and log your decisions so you can make more informed wagers.

The script uses a public odds API to fetch live betting lines and converts them into decimal odds.  You supply your estimate of the probability for each outcome; the script then calculates the expected value for each bet.  If the expected value is positive (meaning the bet is potentially “+EV”), it notifies you on the command line and writes the entry to a CSV log.

## Features

* Fetches current moneyline odds for NFL, NBA, MLB or NCAAB games via the [The Odds API](https://the-odds-api.com/) (you need to sign up for a free API key).
* Converts moneyline odds into decimal odds and computes **expected value (EV)** given your estimated probability of the outcome.
* Logs your evaluations to a timestamped CSV file for later analysis.
* Provides a simple command‑line interface where you can:
  * List available games for a sport and choose a matchup.
  * Enter your estimated probability for the home or away team to win.
  * See whether the bet is positive EV and decide whether to place it yourself.

## Installation

1. Clone this repository:

```bash
git clone https://github.com/<your-username>/fliff_ai_bot.git
cd fliff_ai_bot
```

2. Install the required Python packages (preferably in a virtual environment):

```bash
pip install -r requirements.txt
```

3. Obtain a free API key from The Odds API at [the-odds-api.com](https://the-odds-api.com/).  You get 500 free requests per month.  Copy your API key into the `.env` file at the root of the project:

```
ODDS_API_KEY=your_api_key_here
```

## Usage

Run the script from your terminal:

```bash
python3 main.py
```

Choose the sport (`nfl`, `nba`, `mlb` or `ncaab`), select a game by its index, then enter your probability estimate for the selected team to win.  The script will compute the decimal odds, calculate EV, and tell you whether the bet is positive or negative value based on your estimate.  All entries are logged to `logs/bet_logs_YYYY-MM-DD.csv`.

**Important:** This tool is for educational purposes only.  It does not place bets for you, and it does not guarantee profit.  Gambling involves risk, and you should only wager what you can afford to lose.

## Files

* `main.py` – the entry point of the application.  Contains command‑line interface and orchestrates API calls, EV computation and logging.
* `odds_api.py` – a helper module that communicates with The Odds API and returns available games and odds.
* `utils.py` – includes functions to convert moneyline odds to decimal odds and compute expected value.
* `requirements.txt` – a list of Python dependencies.
* `.env.example` – an example environment file.  Copy this file to `.env` and insert your API key.
* `logs/` – directory where bet logs will be saved.

## Extending

This template is intentionally simple.  You could extend it by:

* Adding models to estimate win probabilities using historical data (e.g., logistic regression, Elo ratings, or machine learning models).
* Integrating other sports or bet types (e.g., spreads, totals).
* Sending alerts via email, SMS or Telegram instead of just printing to the console.

Feel free to fork and adapt this project to your needs.  Contributions are welcome!

## License

This project is released under the MIT License.  See [LICENSE](LICENSE) for details.