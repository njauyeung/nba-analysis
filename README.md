# Sports Betting Model

NBA & NCAAB Monte Carlo simulation model with player props, moneylines, and spreads analysis — powered by Streamlit.

---

## Cloud Deployment (Streamlit Community Cloud + MotherDuck)

All data lives in a MotherDuck database (`sports_betting`). `data_manager.py` connects to it whenever a
`MOTHERDUCK_TOKEN` is set; with no token it falls back to the local `data/` CSV folder.

1. **One-time data load** - from the folder that holds your `data/` CSVs:
   `export MOTHERDUCK_TOKEN="..."` then `python migrate_to_motherduck.py` (add `--data-dir "/path/to/data"` if needed).
   It prints CSV vs MotherDuck row counts for every table and never edits the CSVs.
2. **Deploy** - share.streamlit.io -> Create app -> repo `njauyeung/sports-analysis`, branch `main`, file `sports.py`.
3. **Secrets** - in the app's Settings -> Secrets, paste `.streamlit/secrets.toml.example` with the real values.
   Secrets are never committed (`.env` and `.streamlit/secrets.toml` are git-ignored).

---

## Setup (One-Time)

### 1. Install Python Dependencies

Open a terminal in this project folder and run:

```bash
pip install -r requirements.txt
```

### 2. Add Your API Keys

Open the `.env` file and replace each `your_key_here` with your actual [The Odds API](https://the-odds-api.com/) keys:

```
ODDS_API_KEY_1=abc123...
ODDS_API_KEY_2=def456...
```

You need at least one valid key. The remaining slots can be left as `your_key_here` — the app will skip empty keys.

---

## Launching the App

### Option A: Run the Python File Directly (Recommended)

```bash
python sports.py
```

This will automatically start the Streamlit server and open `http://localhost:8501` in your default browser.

You can also use the **Run** button (green play button) in VSCode — it works the same way.

### Option B: Run with Streamlit Command

```bash
streamlit run sports.py
```

Then open `http://localhost:8501` in your browser.

### Option C: Specify Full Python Path (if `python` isn't recognized)

```bash
"C:\Users\njauy\AppData\Local\Programs\Python\Python313\python.exe" sports.py
```

---

## Stopping the App

Press `Ctrl+C` in the terminal where the app is running.

---

## Project Structure

```
Sports Betting/
├── sports.py                 # Main app — run this file
├── _basic_functions.py       # API calls (ESPN, Odds API), utilities, visualizations
├── _model_functions.py       # Monte Carlo simulation engine
├── data_manager.py           # Local CSV data storage (replaces cloud database)
├── creds.py                  # API key loader (reads from .env)
├── headers.py                # Browser headers for web scraping
├── levers.py                 # Model tuning parameters
├── names_props_list.py       # Name mappings, column definitions, odds dictionaries
├── requirements.txt          # Python package dependencies
├── .env                      # API keys (do not share)
├── .streamlit/
│   └── config.toml           # Streamlit server configuration
├── data/                     # Local data storage (auto-created on first run)
│   ├── nba/                  # NBA season data files
│   ├── ncaab/                # NCAAB season data files
│   └── tracker/              # Betting tracker CSV
│       └── model_tracker.csv
├── Model Tracker/            # Legacy database export and generated tracker CSV
└── Legacy/                   # Historical data exports
```

---

## File Descriptions

### Python Files

| File | Description |
|------|-------------|
| `sports.py` | Main Streamlit application entry point. Auto-launches the Streamlit server when run with `python sports.py`. Contains the sidebar navigation (Stats, Backtest, Results, Teams, Players, Tests), all session state initialization, page layouts, and UI logic. Imports everything from the other modules and orchestrates the full app. |
| `_basic_functions.py` | Core utility and API functions. Handles all ESPN API calls (gamelogs, rosters, schedules, injuries, play-by-play, boxscores), Odds API calls (player props, moneylines, spreads), chart visualizations (line, bar, pie, stacked bar), statistical helpers (possessions, median stats, per-possession stats, league averages, decay curves), name/column replacement utilities, bet result updates, and Streamlit button callback functions. |
| `_model_functions.py` | Monte Carlo simulation engine. Contains `player_prop_calculation()` for simulating individual player props (points, rebounds, assists, etc.) with injury adjustments, minute/stat-per-minute simulations, fatigue effects, and blowout adjustments. Contains `redistribute_stats()` for reallocating injured player stats to teammates by position. Contains `scores_simulation()` for simulating full game scores and spreads using team offensive/defensive stats adjusted per possession. |
| `data_manager.py` | Data storage layer via the `DataManager` class. Uses MotherDuck when `MOTHERDUCK_TOKEN` is set, otherwise local CSVs in `data/`. Provides methods for reading, writing, appending, updating, and deleting table data stored as CSV files in the `data/` directory. Includes dedicated model tracker helpers for betting record management. Uses `@st.cache_resource` for a singleton instance. |
| `creds.py` | API key loader. Reads up to 15 Odds API keys from the `.env` file using `python-dotenv` and stores them in `odds_api_key_dict`. |
| `headers.py` | Browser header rotation list. Contains 30 different User-Agent/Accept header combinations used to rotate HTTP request headers when scraping ESPN API endpoints to avoid rate limiting. |
| `levers.py` | Model tuning parameters and configuration constants. Defines all adjustable levers: stat redistribution weights by position (G/F/C), possession calculation adjustments, PER-based decay rate (alpha/decay factor), Kelly Criterion settings (bankroll, partial kelly factor), last-3-game and injury weightings, fatigue effects by stat, and blowout minute adjustments by player minute ranges. |
| `names_props_list.py` | Name mappings, column definitions, and reference data. Contains league selection dictionaries, odds API market mappings, team/player name replacement dictionaries (accented names, Jr./Sr./III suffixes, abbreviations), NBA team lists by conference, gamelog column rename mappings, relevant stat column lists for calculations/display/fantasy, prop lists, and stat rename dictionaries. |

### Data Files — `data/nba/`

| File | Description |
|------|-------------|
| `nba_gamelog_{year}.csv` | Player-level gamelogs for the season — every player's box score stats per game (minutes, points, rebounds, assists, etc.). |
| `nba_boxscore_{year}.csv` | Team-level boxscores per game — aggregated team stats for each game played. |
| `nba_home_gamelogs_{year}.csv` | Team gamelogs filtered to home games only. |
| `nba_away_gamelogs_{year}.csv` | Team gamelogs filtered to away games only. |
| `nba_df_home_off_{year}.csv` | Home team offensive stats averages (per-possession adjusted). |
| `nba_df_home_def_{year}.csv` | Home team defensive stats averages (per-possession adjusted). |
| `nba_df_away_off_{year}.csv` | Away team offensive stats averages (per-possession adjusted). |
| `nba_df_away_def_{year}.csv` | Away team defensive stats averages (per-possession adjusted). |
| `nba_avg_home_off_{year}.csv` | League-wide average home offensive stats (used as baseline for simulations). |
| `nba_avg_home_def_{year}.csv` | League-wide average home defensive stats. |
| `nba_avg_away_off_{year}.csv` | League-wide average away offensive stats. |
| `nba_avg_away_def_{year}.csv` | League-wide average away defensive stats. |
| `nba_players_stats_{year}.csv` | Aggregated per-game player stats for the season. |
| `nba_players_roster_{year}.csv` | Team rosters with player IDs, positions, and headshots. |
| `nba_teams_table_{year}.csv` | Team standings table (wins, losses, records). |
| `nba_teams_schedules_{year}.csv` | Full season schedule with game dates, opponents, and home/away designations. |
| `nba_injuries_{year}.csv` | Current injury report with player names, statuses, and injury details. |

---

## Functions Reference

### `_basic_functions.py`

#### ESPN API & Data Functions
| Function | Description |
|----------|-------------|
| `get_basketball_data()` | Main ESPN API caller — fetches JSON data from ESPN endpoints for players, teams, schedules, injuries, and gamelogs. |
| `get_gamelogs()` | Pulls player-level gamelogs from ESPN for a given team and season, parsing box score stats per game. |
| `get_play_by_play()` | Fetches play-by-play data for a specific game from the ESPN API. |
| `get_team_roster()` | Retrieves team roster data including player IDs, names, positions, and headshot URLs. |
| `get_teams_schedule()` | Pulls the full season schedule for a team including game dates, opponents, and home/away. |
| `get_teams_ids()` | Returns a list of all team IDs for a given league from ESPN. |
| `get_injury_data()` | Fetches current injury report data from ESPN for all teams. |

#### Odds API Functions
| Function | Description |
|----------|-------------|
| `get_odds()` | Pulls live odds from The Odds API for a specific sport, market, and bookmaker. Rotates through available API keys. |
| `get_events_odds_api()` | Fetches event IDs and matchup info from The Odds API for a given sport. |
| `extract_player_odds()` | Parses raw odds API response into a structured DataFrame with player names, lines, and over/under prices. |

#### Statistical & Calculation Functions
| Function | Description |
|----------|-------------|
| `apply_decay()` | Applies logarithmic decay to stat/minute simulations when minutes exceed the player's median, scaled by PER. |
| `calc_possessions()` | Calculates team possessions using FGA, FTA, ORB, TOV with lever adjustments. |
| `calc_median_stats()` | Computes median values for minutes and stat-per-minute columns from a player's gamelog. |
| `calculate_new_ev_result()` | Calculates Expected Value (EV) for a bet given the model's implied probability and the bookmaker's odds. |
| `calculate_game_density_factor()` | Computes a fatigue factor based on how many games a team played in the past 7 days. |
| `calculate_off_def()` | Splits team gamelogs into offensive and defensive stat DataFrames. |
| `calculate_std_deviation()` | Calculates standard deviation for a specific stat column in a team DataFrame. |
| `calculate_all_std_deviations()` | Calculates standard deviations for all relevant stat columns at once. |
| `calculate_game_id()` | Generates a unique game ID from a DataFrame by combining date, teams, and game info. |
| `cutoff_time_game_date()` | Determines the cutoff time for game dates relative to the current time/timezone. |
| `foul_out_per()` | Calculates the historical foul-out probability for a player based on personal fouls per game. |
| `per_possession_stats()` | Converts raw box score stats to per-possession rates for pace-neutral comparisons. |
| `league_avg_stats_calc()` | Calculates league-wide average stats from all team data. |
| `map_league_avg_stats()` | Maps league average stats into home/away offensive/defensive categories. |
| `obtain_team_stats()` | Aggregates and averages team stats from gamelogs with per-possession calculations. |
| `minutes_played()` | Converts a time string (e.g., "34:21") to a decimal minutes float. |
| `calculate_cumulative_profit_loss()` | Computes running P&L from the model tracker for charting. |

#### Utility Functions
| Function | Description |
|----------|-------------|
| `replace_names()` | Replaces player/team names in a DataFrame using the replacement dictionaries. |
| `replace_list_dict_names()` | Replaces names in a list using a replacement dictionary. |
| `replace_col_names()` | Renames DataFrame columns using the rename dictionary. |
| `search_dataframe()` | Filters a DataFrame by searching for a value in a specific column. |
| `search_and_return()` | Searches a DataFrame and returns matching values from a target column. |
| `extract_delimiter_dataframe()` | Extracts rows from a DataFrame matching a delimiter value in a column. |
| `general_position()` | Maps detailed positions (PG, SG, SF, PF, C) to general categories (G, F, C). |
| `get_key_by_value()` | Reverse-lookup helper — returns a dictionary key given its value. |
| `get_nba_season_year()` | Determines the NBA season year from a given date (season spans Oct–Jun). |
| `get_ncaab_season_year()` | Determines the NCAAB season year from a given date. |
| `upload_file()` | Handles file upload to Streamlit. |
| `update_progress()` | Updates a Streamlit progress bar during long-running operations. |

#### Visualization Functions
| Function | Description |
|----------|-------------|
| `line_chart_visualization()` | Renders a Plotly line chart for time-series data (e.g., cumulative P&L). |
| `bar_chart_visualization()` | Renders a Plotly bar chart for categorical comparisons. |
| `pie_chart_visualization()` | Renders a Plotly pie chart for distribution breakdowns (e.g., win/loss splits). |
| `stacked_bar_chart_visualization()` | Renders a Plotly stacked bar chart for multi-category comparisons. |

#### Bet Tracking Functions
| Function | Description |
|----------|-------------|
| `update_bets_results()` | Checks pending bets in the model tracker against actual game results and updates win/loss outcomes. |
| `calculate_backtest_model_tracker_button()` | Callback for the backtest calculation button. |

#### Streamlit Button Callbacks
| Function | Description |
|----------|-------------|
| `reset_players_page_number()` | Resets the players page pagination to page 1. |
| `reset_teams_page_number()` | Resets the teams page pagination to page 1. |
| `teams_api_pull_button()` | Callback to trigger the teams API data pull. |
| `players_api_pull_button()` | Callback to trigger the players API data pull. |
| `append_db_tables_button()` | Callback to append new data to CSV storage. |
| `teams_db_pull_button()` | Callback to load teams data from CSV storage. |
| `players_db_pull_button()` | Callback to load players data from CSV storage. |
| `teams_update_api_db_bets_button()` | Callback to update teams odds and bets. |
| `players_update_api_db_bets_button()` | Callback to update players odds and bets. |
| `append_db_over_bets_button()` | Callback to append an over bet to the tracker. |
| `append_db_under_bets_button()` | Callback to append an under bet to the tracker. |
| `append_db_away_ml_bets_button()` | Callback to append an away moneyline bet to the tracker. |
| `append_db_home_ml_bets_button()` | Callback to append a home moneyline bet to the tracker. |
| `append_db_fav_cov_bets_button()` | Callback to append a favorite cover bet to the tracker. |
| `append_db_ud_cov_bets_button()` | Callback to append an underdog cover bet to the tracker. |
| `odds_api_pull_button()` | Callback to trigger an odds API pull. |
| `run_test_button()` | Callback to run unit tests. |

### `_model_functions.py`

| Function | Description |
|----------|-------------|
| `player_prop_calculation()` | Core Monte Carlo simulation for player props. Takes player gamelogs, injury data, team offensive/defensive stats, and league averages. Simulates minutes and stat-per-minute distributions using numpy random normal, applies last-3-game weighting, injury redistribution, fatigue effects, blowout adjustments, and PER-based decay. Outputs projected stat lines with over/under probabilities and EV calculations against bookmaker odds. |
| `redistribute_stats()` | Reallocates an injured player's expected stats to their healthy teammates based on position weights (G/F/C) from `levers.py`. Ensures the team's total production remains consistent when key players are out. |
| `scores_simulation()` | Monte Carlo simulation for full game outcomes. Simulates team scores using offensive and defensive per-possession stats with standard deviation noise. Produces projected final scores, spread probabilities, and moneyline EV calculations for both home and away teams. |

### `data_manager.py`

| Method | Description |
|--------|-------------|
| `DataManager.__init__()` | Initializes directory structure (`data/nba/`, `data/ncaab/`, `data/tracker/`) and migrates legacy tracker if needed. |
| `_get_league_dir()` | Determines the league subdirectory from a table name prefix (`nba_` or `mbb_`). |
| `_get_table_path()` | Returns the full CSV file path for a given table name. |
| `get_existing_tables()` | Returns a set of all existing table names (CSV filenames without extension). |
| `table_exists()` | Checks if a specific table CSV file exists. |
| `replace_table()` | Overwrites an entire table with a new DataFrame, with optional deduplication by key column. |
| `replace_multiple_tables()` | Batch replaces multiple tables at once from a dictionary. |
| `select_table()` | Reads a CSV table into a DataFrame with automatic numeric type conversion. |
| `get_tables()` | Reads multiple tables into a dictionary of DataFrames. |
| `append_table_rows()` | Appends new rows to a table, skipping duplicates based on a key column. |
| `delete_rows()` | Deletes a row by ID from a table. |
| `get_null_rows()` | Returns rows where a specific column is null/NaN. |
| `get_max_id()` | Returns the maximum ID value in a table. |
| `drop_table()` | Deletes a table CSV file entirely. |
| `update_rows()` | Updates specific columns for a row identified by ID. |
| `get_tracker()` | Returns the model tracker DataFrame. |
| `save_tracker()` | Saves the model tracker DataFrame to CSV. |
| `append_tracker_rows()` | Appends new betting records to the model tracker. |
| `get_tracker_max_id()` | Returns the highest ID in the model tracker. |
| `get_tracker_null_results()` | Returns tracker rows with pending (null) results. |
| `delete_tracker_row()` | Deletes a specific bet from the tracker by ID. |
| `update_tracker_row()` | Updates a specific bet's columns in the tracker by ID. |
| `upload_csv_to_table()` | Uploads a Streamlit file upload as a new CSV table. |
| `get_data_manager()` | Cached singleton factory — returns or creates the shared `DataManager` instance. |

---

## How It Works

1. **Pull Data** — The app fetches player/team gamelogs from the ESPN API and saves them as local CSV files in the `data/` folder. Subsequent runs read from these cached files.
2. **Pull Odds** — Live odds are pulled from The Odds API using your API keys.
3. **Simulate** — The Monte Carlo engine runs configurable simulations (default 1M) to project game outcomes and player props.
4. **Analyze** — Expected Value (EV) and Kelly Criterion calculations determine optimal bet sizing.
5. **Track** — Bets are saved to `data/tracker/model_tracker.csv` and results are updated automatically.

---

## App Sections

- **Stats** — View player stats and Fantasy H2H categories
- **Backtest** — Analyze model levers against historical bet performance
- **Results** — Dashboard with win/loss rates, P&L charts, and bet management
- **Teams** — Simulate game scores and spreads for selected matchups
- **Players** — Simulate player prop calculations with injury adjustments
- **Tests** — Unit tests for API endpoints and data integrity

---

## Legacy — Audit Trail Policy

Before editing any source file, a timestamped copy must be saved to the `Legacy/` folder using the naming convention:

```
Legacy/YYYY-MM-DD - <filename>
```

**Examples:**
```
Legacy/2026-04-09 - levers.py
Legacy/2026-04-09 - _model_functions.py
Legacy/2026-04-09 - sports.py
```

This applies to all production source files: `sports.py`, `_model_functions.py`, `_basic_functions.py`, `levers.py`, `data_manager.py`, `names_props_list.py`, and `README.md`.

**Copy command (run from project root before editing):**
```bash
cp levers.py "Legacy/$(date +%Y-%m-%d) - levers.py"
cp _model_functions.py "Legacy/$(date +%Y-%m-%d) - _model_functions.py"
cp sports.py "Legacy/$(date +%Y-%m-%d) - sports.py"
```

Model and code review documents follow the same convention:
```
Legacy/YYYY-MM-DD - Model Review.md
Legacy/YYYY-MM-DD - Code Review.md
Legacy/YYYY-MM-DD - bayesian_optimization.py
```

---

## Disclaimer

This app is not intended to be used to make decisions on the projected statistics of the players.
