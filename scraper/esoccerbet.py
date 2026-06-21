"""Scraper for esoccerbet.org — live matches, upcoming, stats."""

import re
import time
from datetime import datetime

import requests
from bs4 import BeautifulSoup

from .config import HEADERS

BASE_URL = "https://esoccerbet.org"


def fetch_page(url: str) -> str | None:
    """Fetch a page with retry logic."""
    for attempt in range(3):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            resp.raise_for_status()
            return resp.text
        except requests.RequestException as e:
            print(f"  ⚠️  Error fetching {url} (attempt {attempt + 1}): {e}")
            time.sleep(2)
    return None


def parse_matches(html: str) -> list[dict]:
    """Parse match data from the esoccerbet app page."""
    soup = BeautifulSoup(html, "lxml")
    matches = []

    # Try multiple selectors for match cards/rows
    containers = (
        soup.select("div.match-card, div.match, tr.match-row, div.game-item")
        or soup.select("div[class*=match], div[class*=game], div[class*=event]")
        or soup.select("table tbody tr")
    )

    for el in containers:
        text = el.get_text(" ", strip=True)

        # Find team names (2 uppercase-ish words separated by v/s vs)
        teams = re.findall(r"([A-Za-zÀ-ÿ0-9\s\.]+?)\s*(?:vs|v/s|VS|–|-)\s*([A-Za-zÀ-ÿ0-9\s\.]+)", text)
        if not teams:
            continue

        team_a, team_b = teams[0]

        # Try to extract score
        score = re.search(r"(\d+)\s*[-:]\s*(\d+)", text)
        score_a = int(score.group(1)) if score else None
        score_b = int(score.group(2)) if score else None

        # Try to extract time
        time_match = re.search(r"(\d{1,2}:\d{2})\s*(?:AM|PM)?", text, re.IGNORECASE)
        match_time = time_match.group(0) if time_match else None

        match_data = {
            "source": "esoccerbet",
            "team_a": team_a.strip(),
            "team_b": team_b.strip(),
            "score_a": score_a,
            "score_b": score_b,
            "status": "live" if score_a is not None else "upcoming",
            "time": match_time,
            "scraped_at": datetime.now().isoformat(),
        }
        matches.append(match_data)

    return matches


def scrape() -> list[dict]:
    """Main scrape function for esoccerbet.org."""
    print("  📡 Scraping esoccerbet.org...")

    html = fetch_page(f"{BASE_URL}/app/")
    if not html:
        print("  ❌ Failed to fetch esoccerbet.org")
        return []

    matches = parse_matches(html)
    print(f"  ✅ {len(matches)} matches found")
    return matches
