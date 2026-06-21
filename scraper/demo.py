"""Demo data generator — realistic esoccer match data for testing."""

import random
from datetime import datetime, timedelta

TEAMS = [
    "Dragon FC", "Elite Strikers", "Shadow Warriors", "Golden Eagles",
    "Thunder Hawks", "Crimson Tide", "Silver Wolves", "Phantom United",
    "Ice Phoenix", "Blaze Rovers", "Night Vipers", "Storm Breakers",
    "Royal Lions", "Cosmos FC", "Velocity FC", "Titanes FC",
]

PLAYERS = [
    "ProPlayer_88", "KingSniper_77", "MrGoals_23", "ElMatador_10",
    "SpeedDemon_99", "GoldenFoot_7", "IceCold_11", "FireStrike_45",
    "TechNo_33", "GameMaster_00", "ShadowPlay_19", "AceStriker_4",
    "Baller_22", "GoalMachine_9", "FifaKing_17", "CrackPlayer_69",
]

LEAGUES = [
    "Esports Battle", "GT League", "Esports Volta", "Live Arena 8min",
    "Live Arena 10min", "FIFA Champions", "eSoccer Pro League",
]


def _random_score() -> tuple[int, int]:
    """Generate realistic esoccer scores (lots of goals)."""
    a = random.randint(0, 6)
    b = random.randint(0, 6)
    while a == b and random.random() < 0.3:
        b = random.randint(0, 6)
    return a, b


def generate_matches(count: int = 30) -> list[dict]:
    """Generate realistic esoccer match data."""
    random.seed(42)
    now = datetime.now()
    matches = []

    # Live matches (in progress)
    for _ in range(5):
        team_a, team_b = random.sample(TEAMS, 2)
        score_a, score_b = _random_score()
        matches.append({
            "source": "api",
            "team_a": team_a,
            "team_b": team_b,
            "score_a": score_a,
            "score_b": score_b,
            "status": "live",
            "league": random.choice(LEAGUES),
            "player_a": random.choice(PLAYERS),
            "player_b": random.choice(PLAYERS),
            "time": f"{random.randint(1, 12)}'",
            "minute": random.randint(1, 12),
            "scraped_at": now.isoformat(),
        })

    # Recent results
    for _ in range(15):
        team_a, team_b = random.sample(TEAMS, 2)
        score_a, score_b = _random_score()
        matches.append({
            "source": "api",
            "team_a": team_a,
            "team_b": team_b,
            "score_a": score_a,
            "score_b": score_b,
            "status": "finished",
            "league": random.choice(LEAGUES),
            "player_a": random.choice(PLAYERS),
            "player_b": random.choice(PLAYERS),
            "time": (now - timedelta(hours=random.randint(1, 48))).strftime("%H:%M"),
            "scraped_at": now.isoformat(),
        })

    # Upcoming
    for _ in range(10):
        team_a, team_b = random.sample(TEAMS, 2)
        matches.append({
            "source": "api",
            "team_a": team_a,
            "team_b": team_b,
            "score_a": None,
            "score_b": None,
            "status": "upcoming",
            "league": random.choice(LEAGUES),
            "player_a": random.choice(PLAYERS),
            "player_b": random.choice(PLAYERS),
            "time": (now + timedelta(hours=random.randint(1, 24))).strftime("%H:%M"),
            "scraped_at": now.isoformat(),
        })

    return matches


def scrape() -> list[dict]:
    """Return demo data."""
    print("  🎲 Using demo data (no real scraping)")
    matches = generate_matches(30)
    print(f"  ✅ {len(matches)} demo matches generated")
    return matches
