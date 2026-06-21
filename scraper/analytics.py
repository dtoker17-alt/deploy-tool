"""Analytics engine: stats, averages, head-to-head, predictions."""

from collections import defaultdict
from typing import Any


def compute_head_to_head(matches: list[dict]) -> list[dict]:
    """Compute head-to-head summaries for each team pair."""
    pairs = defaultdict(lambda: {
        "team_a": "", "team_b": "",
        "played": 0, "a_wins": 0, "b_wins": 0, "draws": 0,
        "goals_a": 0, "goals_b": 0,
    })

    for m in matches:
        if m["score_a"] is None or m["score_b"] is None:
            continue
        key = tuple(sorted([m["team_a"], m["team_b"]]))
        pair = pairs[key]
        pair["team_a"] = m["team_a"]
        pair["team_b"] = m["team_b"]
        pair["played"] += 1
        pair["goals_a"] += m["score_a"]
        pair["goals_b"] += m["score_b"]
        if m["score_a"] > m["score_b"]:
            pair["a_wins"] += 1
        elif m["score_b"] > m["score_a"]:
            pair["b_wins"] += 1
        else:
            pair["draws"] += 1

    result = []
    for pair in pairs.values():
        pair["avg_goals"] = round(
            (pair["goals_a"] + pair["goals_b"]) / max(pair["played"], 1), 2
        )
        pair["a_win_pct"] = round(pair["a_wins"] / max(pair["played"], 1) * 100, 1)
        pair["b_win_pct"] = round(pair["b_wins"] / max(pair["played"], 1) * 100, 1)
        pair["draw_pct"] = round(pair["draws"] / max(pair["played"], 1) * 100, 1)
        result.append(pair)

    return sorted(result, key=lambda x: -x["played"])


def compute_team_stats(matches: list[dict]) -> list[dict]:
    """Compute per-team aggregate stats."""
    teams = defaultdict(lambda: {
        "name": "",
        "played": 0, "wins": 0, "draws": 0, "losses": 0,
        "goals_for": 0, "goals_against": 0,
    })

    for m in matches:
        if m["score_a"] is None:
            continue
        a, b = teams[m["team_a"]], teams[m["team_b"]]
        for t, score_t, score_o in [(a, m["score_a"], m["score_b"]),
                                     (b, m["score_b"], m["score_a"])]:
            t["name"] = m["team_a"] if t is a else m["team_b"]
            t["played"] += 1
            t["goals_for"] += score_t
            t["goals_against"] += score_o
            if score_t > score_o:
                t["wins"] += 1
            elif score_o > score_t:
                t["losses"] += 1
            else:
                t["draws"] += 1

    result = []
    for t in teams.values():
        t["gd"] = t["goals_for"] - t["goals_against"]
        t["pts"] = t["wins"] * 3 + t["draws"]
        t["avg_for"] = round(t["goals_for"] / max(t["played"], 1), 2)
        t["avg_against"] = round(t["goals_against"] / max(t["played"], 1), 2)
        t["win_pct"] = round(t["wins"] / max(t["played"], 1) * 100, 1)
        result.append(t)

    return sorted(result, key=lambda x: -x["pts"])


def generate_predictions(team_stats: list[dict]) -> list[dict]:
    """Simple prediction based on form."""
    predictions = []
    for t in team_stats[:10]:
        pred = {
            "team": t["name"],
            "form_rating": round(t["win_pct"] * 0.6 + t["avg_for"] * 10, 1),
            "avg_goals_scored": t["avg_for"],
            "avg_goals_conceded": t["avg_against"],
        }
        if pred["form_rating"] > 50:
            pred["trend"] = "🔥 Hot"
        elif pred["form_rating"] > 30:
            pred["trend"] = "👍 Stable"
        else:
            pred["trend"] = "⚠️  Cold"
        predictions.append(pred)

    return sorted(predictions, key=lambda x: -x["form_rating"])


def run(matches: list[dict]) -> dict[str, Any]:
    """Run full analytics pipeline."""
    print("  📊 Computing analytics...")

    team_stats = compute_team_stats(matches)
    h2h = compute_head_to_head(matches)
    predictions = generate_predictions(team_stats)

    print(f"  ✅ {len(team_stats)} teams, {len(h2h)} H2H pairs, {len(predictions)} predictions")

    return {
        "total_matches": len(matches),
        "live_matches": sum(1 for m in matches if m.get("status") == "live"),
        "upcoming_matches": sum(1 for m in matches if m.get("status") == "upcoming"),
        "team_stats": team_stats,
        "head_to_head": h2h,
        "predictions": predictions,
        "generated_at": __import__("datetime").datetime.now().isoformat(),
    }
