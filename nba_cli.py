# nba_cli.py
import typer
from rich.console import Console
from teams_lookup import teams as teams_lookup
from rich.table import Table
from nba_api.stats.static import teams, players
from nba_api.stats.endpoints import commonteamroster, teamgamelog, commonplayerinfo, playergamelog, teamplayerdashboard

app = typer.Typer()
console = Console()


def get_team_id_by_name(team_name: str) -> int:
    """Resolve team name to NBA API team ID"""
    for name, tid in teams_lookup.items():
        if team_name.lower() in name.lower():
            return tid
    console.print(f"❌ Team '{team_name}' not found", style="red")
    raise typer.Exit()


@app.command()
def list_teams():
    """List all NBA teams"""
    all_teams = teams.get_teams()
    table = Table(title="NBA Teams")
    table.add_column("Team", style="cyan")
    table.add_column("Abbreviation", style="magenta")
    table.add_column("Team ID", style="green")

    for t in all_teams:
        table.add_row(t["full_name"], t["abbreviation"], str(t["id"]))

    console.print(table)


@app.command()
def team_roster(team_name: str):
    """Show roster for a specific team"""
    all_teams = teams.get_teams()
    team = next((t for t in all_teams if team_name.lower() in t["full_name"].lower()), None)
    if not team:
        console.print(f"❌ Team '{team_name}' not found", style="red")
        raise typer.Exit()

    roster = commonteamroster.CommonTeamRoster(team_id=team["id"]).get_data_frames()[0]
    table = Table(title=f"{team['full_name']} Roster")
    table.add_column("Player", style="cyan")
    table.add_column("Number", style="magenta")
    table.add_column("Position", style="green")
    table.add_column("Age", style="yellow")

    for _, row in roster.iterrows():
        table.add_row(row["PLAYER"], str(row["NUM"]), row["POSITION"], str(row["AGE"]))

    console.print(table)


@app.command()
def team_stats(team_name: str, season: str = "2024-25"):
    """Show recent stats for a team by name"""
    team_id = get_team_id_by_name(team_name)
    stats_df = teamgamelog.TeamGameLog(team_id=team_id, season=season).get_data_frames()[0]

    if stats_df.empty:
        table = Table(title=f"Recent Stats for {team_name} ({season})")
        table.add_column("GAME_DATE")
        table.add_column("MATCHUP")
        table.add_column("WL")
        table.add_column("PTS")
        table.add_column("REB")
        table.add_column("AST")
        table.add_row("No games yet", "-", "-", "-", "-", "-")
        console.print(table)
        return

    for _, row in stats_df.iterrows():
        table.add_row(
            row.get("GAME_DATE", ""),
            row.get("MATCHUP", ""),
            row.get("WL", ""),
            str(row.get("PTS", "")),
            str(row.get("REB", "")),
            str(row.get("AST", ""))
        )

    console.print(table)



@app.command()
def search_player(player_name: str):
    """Search for a player"""
    all_players = players.get_players()
    matched = [p for p in all_players if player_name.lower() in p["full_name"].lower()]

    if not matched:
        console.print(f"❌ No players found matching '{player_name}'", style="red")
        raise typer.Exit()

    table = Table(title=f"Search Results for '{player_name}'")
    table.add_column("Player", style="cyan")
    table.add_column("Team", style="green")
    table.add_column("Player ID", style="magenta")

    for p in matched:
        # Fetch current team
        player_info = commonplayerinfo.CommonPlayerInfo(player_id=p["id"]).get_data_frames()[0]
        team_id = player_info.at[0, "TEAM_ID"]
        team_name = next((name for name, tid in teams_lookup.items() if tid == team_id), "Free Agent")

        table.add_row(p["full_name"], team_name, str(p["id"]))

    console.print(table)

@app.command()
def player_stats(player_name: str, season: str = "2024-25", last_games: int = 5):
    """Show recent stats for a player"""
    all_players = players.get_players()
    player = next((p for p in all_players if player_name.lower() in p["full_name"].lower()), None)

    if not player:
        console.print(f"❌ Player '{player_name}' not found", style="red")
        raise typer.Exit()

    stats_df = playergamelog.PlayerGameLog(player_id=player["id"], season=season).get_data_frames()[0]
    if stats_df.empty:
        console.print(f"❌ No stats found for {player_name} in {season}", style="red")
        return

    table = Table(title=f"{player_name} Stats ({season})")
    table.add_column("Date", style="cyan")
    table.add_column("Opponent", style="magenta")
    table.add_column("PTS", style="yellow")
    table.add_column("REB", style="blue")
    table.add_column("AST", style="red")
    table.add_column("MIN", style="green")

    for _, row in stats_df.head(last_games).iterrows():
        table.add_row(
            row["GAME_DATE"],
            row["MATCHUP"],
            str(row["PTS"]),
            str(row["REB"]),
            str(row["AST"]),
            str(row["MIN"])
        )
    console.print(table)

@app.command()
def team_schedule(team_name: str, season: str = "2024-25", last_games: int = 5):
    """Show last or upcoming games for a team"""
    team_id = get_team_id_by_name(team_name)
    games_df = teamgamelog.TeamGameLog(team_id=team_id, season=season).get_data_frames()[0]

    if games_df.empty:
        console.print(f"❌ No games found for {team_name} in {season}", style="red")
        return

    table = Table(title=f"{team_name} Schedule ({season})")
    table.add_column("Date", style="cyan")
    table.add_column("Opponent", style="magenta")
    table.add_column("Result", style="green")
    table.add_column("PTS For", style="yellow")
    table.add_column("PTS Against", style="red")

    for _, row in games_df.head(last_games).iterrows():
        table.add_row(
            row["GAME_DATE"],
            row["MATCHUP"],
            row["WL"],
            str(row["PTS"]),
            str(row["PLUS_MINUS"]) if "PLUS_MINUS" in row else "-"
        )
    console.print(table)

    
if __name__ == "__main__":
    app()
