# NBA CLI

A simple command-line interface (CLI) to access NBA team and player data using the [NBA API](https://github.com/swar/nba_api). View team rosters, stats, schedules, and player information directly from your terminal.

---

## Features

- List all NBA teams.
- View team rosters.
- View recent team stats.
- View team schedule and last games.
- Search for a player and get current team.
- View recent stats for a player.

---

## Installation

1. Clone the repository:

```bash
git clone https://github.com/orafaelmatos/nba-cli.git
cd nba-cli
```

2. Create a virtual environment and install dependencies:

```bash
python -m venv venv
source venv/bin/activate   # Linux/macOS
venv\Scripts\activate      # Windows
pip install -r requirements.txt
```

---

## Usage

Activate your virtual environment, then run commands like:

### List all teams

```bash
python nba_cli.py list-teams
```

### Show team roster

```bash
python nba_cli.py team-roster "Lakers"
```

### Show recent team stats

```bash
python nba_cli.py team-stats "Lakers"
```

### Show team schedule

```bash
python nba_cli.py team-schedule "Lakers" --last-games 5
```

### Search for a player

```bash
python nba_cli.py search-player "LeBron"
```

### Show player stats

```bash
python nba_cli.py player-stats "LeBron James" --season "2024-25" --last-games 5
```

---

## Notes

- Team and player names are case-insensitive.
- Stats are fetched using the NBA API, so ensure internet access.
- Use `--help` with any command to see available options:

```bash
python nba_cli.py team-stats --help
```
